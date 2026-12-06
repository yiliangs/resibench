import sys; sys.path.insert(0,'s')
from lib import *
o=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
res,unl,ws,cores,inner=emulate(o)
spaces=[(i,lb,p) for i,(lb,p) in enumerate(res) if p is not None]
def which(pt):
    P=Point(pt)
    for i,lb,p in spaces:
        if p.buffer(1e-6).contains(P): return i
    return None
def name(i):
    if i is None: return 'NONE'
    if i=='PUB': return 'PUB'
    lb=spaces[[s[0] for s in spaces].index(i)][1]
    return f"u{lb.get('unit')}:{lb['type']}@{lb['at']}"
edges=[]; ok=True
for d in o['doors']:
    c=np.array(d['at']); best=None
    for w in o['walls']:
        pts=np.array(w['path'])
        for a,b in zip(pts[:-1],pts[1:]):
            ab=b-a; L_=np.linalg.norm(ab); u_=ab/L_
            t_=np.clip(np.dot(c-a,u_),0,L_); dist=np.linalg.norm(a+t_*u_-c)
            if best is None or dist<best[0]: best=(dist,u_,w['thickness'])
    dist,u_,t=best
    if dist>t/2+0.01: print('DOOR OFF WALL',d,dist); ok=False
    n=np.array([-u_[1],u_[0]])
    sides=[]
    for sg in (1,-1):
        ss=set()
        for al in (-d['width']/2+0.02,0,d['width']/2-0.02):
            ss.add(which(c+u_*al+n*sg*(t/2+0.06)))
        sides.append(ss)
    if any(len(s)!=1 or None in s for s in sides):
        print('DOOR BAD',d,[[name(x) for x in s] for s in sides]); ok=False; continue
    s1,s2=sides[0].pop(),sides[1].pop()
    edges.append((s1,s2,d['kind']))
# zero walls -> open connections: spaces sharing boundary along 0-thick wall
for w in o['walls']:
    if w['thickness']==0:
        ln=LineString(w['path'])
        for k in np.linspace(0.1,0.9,5):
            p=np.array(ln.interpolate(k,normalized=True).coords[0])
            seg=np.array(w['path'][1])-np.array(w['path'][0]); u_=seg/np.linalg.norm(seg); n=np.array([-u_[1],u_[0]])
            a,b=which(p+n*0.05),which(p-n*0.05)
            if a is not None and b is not None and a!=b: edges.append((a,b,'open'))
# graph
import collections
G=collections.defaultdict(set)
for a,b,k in edges: G[a].add(b); G[b].add(a)
pub=[i for i,lb,p in spaces if lb.get('unit') is None]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y); st.append(y)
for i,lb,p in spaces:
    if i not in seen: print('UNREACHABLE',name(i)); ok=False
# entrance edges connect pub and unit
for a,b,k in edges:
    la=spaces[[s[0] for s in spaces].index(a)][1]; lb_=spaces[[s[0] for s in spaces].index(b)][1]
    if k=='entrance' and not ((la.get('unit') is None) ^ (lb_.get('unit') is None)): print('ENTRANCE not pub-unit',name(a),name(b)); ok=False
    if k!='entrance' and la.get('unit')!=lb_.get('unit'): print('ROOM DOOR across units',name(a),name(b)); ok=False
# facade contact
ol=Polygon(D['outline'])
for i,lb,p in spaces:
    fl=p.intersection(inner.exterior.buffer(0.02)).length/2
    if lb['type'] in ('living','bedroom','kitchen','balcony'):
        if fl<1.0: print('NO/LOW FACADE',name(i),round(fl,2))
    # core touch
    for c in cores:
        if p.distance(c)<0.05 and lb.get('unit') is not None: print('UNIT TOUCHES CORE',name(i)); ok=False
    # min width check via negative buffer
    if lb['type'] in ('bedroom','living') and p.buffer(-1.2).is_empty: print('NARROW',name(i))
for c,(t,cp) in zip(cores,corepolys()):
    touch=[name(i) for i,lb,p in spaces if p.distance(c)<0.05]
    print(t,'touches',touch)
# unit-unit touching without wall
for a in range(len(spaces)):
    for b in range(a+1,len(spaces)):
        ia,la,pa=spaces[a]; ib,lb2,pb=spaces[b]
        if la.get('unit')!=lb2.get('unit') and pa.distance(pb)<0.2: print('THIN SEP',name(ia),name(ib),round(pa.distance(pb),3))
print('OK' if ok else 'PROBLEMS')
