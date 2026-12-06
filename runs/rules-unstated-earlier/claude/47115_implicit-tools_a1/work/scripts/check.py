import json, sys, math
sys.path.insert(0,'/home/agent/work/scripts')
from inp import D
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
OUT=Polygon(D['outline']); fac=L['facade']
INNER=OUT.buffer(-fac,join_style=2)
CORES=[(c['type'],Polygon(c['polygon'])) for c in D['cores']]
bands=[]; zero=[]
for w in L['walls']:
    ls=LineString(w['path']); t=w['thickness']
    if t>0: bands.append(ls.buffer(t/2,cap_style=2,join_style=2))
    else: zero.append(ls)
WB=unary_union(bands)
ZB=unary_union([z.buffer(0.001,cap_style=2) for z in zero])
sp=INNER.difference(WB).difference(ZB).difference(unary_union([c for _,c in CORES]))
comps=[c for c in (sp.geoms if sp.geom_type=='MultiPolygon' else [sp])]
def comp_at(p):
    P=Point(p)
    for k,c in enumerate(comps):
        if c.contains(P): return ('S',k)
    for k,(t,c) in enumerate(CORES):
        if c.buffer(0.01).contains(P): return ('C',k)
    return None
lab={}
errs=[]
for l in L['labels']:
    P=Point(l['at'])
    if WB.contains(P) or not INNER.contains(P): errs.append(('label in wall',l))
    c=comp_at(l['at'])
    if c is None or c[0]!='S': errs.append(('label miss',l)); continue
    if c[1] in lab: errs.append(('double label',l,lab[c[1]]))
    lab[c[1]]=l
for k,c in enumerate(comps):
    if k not in lab and c.area>0.01: errs.append(('unlabeled',round(c.area,3),c.representative_point().coords[0]))
# graph
import collections
G=collections.defaultdict(set)
def node(c):
    if c is None: return None
    if c[0]=='C': return ('core',c[1])
    return ('sp',c[1])
for d in L['doors']:
    P=Point(d['at'])
    # find wall containing
    best=None
    for w in L['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        if ls.distance(P)<=w['thickness']/2+1e-6:
            best=w;break
    if best is None: errs.append(('door not in wall',d)); continue
    ls=LineString(best['path']); s=ls.project(P)
    a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx; off=best['thickness']/2+0.06
    sides=[]
    for sg in (1,-1):
        ids=set()
        for f in (-d['width']/2+0.02,0,d['width']/2-0.02):
            q=(P.x+dx*f+sg*nx*off,P.y+dy*f+sg*ny*off)
            ids.add(node(comp_at(q)))
        sides.append(ids)
    if any(len(s)!=1 or None in s for s in sides): errs.append(('door sides bad',d,sides)); continue
    A=list(sides[0])[0]; B=list(sides[1])[0]
    G[A].add(B); G[B].add(A)
    d['_ab']=(A,B)
for z in zero:
    for f in (0.3,0.5,0.7):
        p=z.interpolate(f,normalized=True); a=z.interpolate(max(0,z.project(p)-0.01)); b=z.interpolate(min(z.length,z.project(p)+0.01))
        dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        A=node(comp_at((p.x+nx*0.02,p.y+ny*0.02))); B=node(comp_at((p.x-nx*0.02,p.y-ny*0.02)))
        if A and B and A!=B: G[A].add(B); G[B].add(A)
def info(nd):
    if nd[0]=='core': return ('core',CORES[nd[1]][0])
    l=lab.get(nd[1]); return (l['type'],l.get('unit')) if l else ('?',None)
# reachability from staircases
start=[('core',k) for k,(t,_) in enumerate(CORES) if t=='staircase']
seen=set(start); st=list(start)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y); st.append(y)
for k,l in lab.items():
    if ('sp',k) not in seen: errs.append(('unreachable',l))
for k,(t,_) in enumerate(CORES):
    if t=='elevator' and ('core',k) not in seen: errs.append(('elevator unreachable',k))
# entrances & unit crossing
for d in L['doors']:
    if '_ab' not in d: continue
    A,B=d['_ab']; ia,ib=info(A),info(B)
    ua=ia[1] if ia[0]!='core' else None; ub=ib[1] if ib[0]!='core' else None
    crossing = ua!=ub
    if crossing and d['kind']!='entrance' and not (ia[0]=='core' or ib[0]=='core'): errs.append(('crossing room door',d,ia,ib))
    if d['kind']=='entrance':
        pub=[i for i in (ia,ib) if i[0]=='core' or (i[0]=='corridor' and i[1] is None)]
        if len(pub)!=1: errs.append(('entrance not to public',d,ia,ib))
    if crossing and ua is not None and ub is not None: errs.append(('unit-unit door',d))
# areas
tgt={p['unit_index']:p for p in D['programme']}
ua=collections.defaultdict(float); types=collections.defaultdict(list)
for k,l in lab.items():
    if 'unit' in l: ua[l['unit']]+=comps[k].area; types[l['unit']].append((l['type'],round(comps[k].area,1),k))
band=OUT.difference(INNER)
for u in sorted(tgt):
    ts=[t for t,_,_ in types[u]]
    nb=ts.count('bedroom'); nl=ts.count('living')
    r=tgt[u]['rooms']
    ok = nl==1 and nb==r-1.5 and 'kitchen' in ts and 'bathroom' in ts
    win=[ (t,a) for t,a,k in types[u] if t in('living','bedroom') and comps[k].distance(band)>0.01]
    print(u, r, round(ua[u],1), tgt[u]['net_area'], '%+.1f%%'%(100*(ua[u]-tgt[u]['net_area'])/tgt[u]['net_area']), 'OK' if ok else 'ROOMS BAD', 'NOWINDOW '+str(win) if win else '')
    # each unit has entrance
    ent=[d for d in L['doors'] if d.get('_ab') and d['kind']=='entrance' and any(info(x)[1]==u and info(x)[0]!='core' for x in d['_ab'])]
    if len(ent)<1: errs.append(('no entrance',u))
    # all rooms of unit connected without leaving unit
    ks=[('sp',k) for t,a,k in types[u]]
    s0={ks[0]}; st=[ks[0]]
    while st:
        x=st.pop()
        for y in G[x]:
            if y in ks and y not in s0: s0.add(y); st.append(y)
    if len(s0)!=len(ks): errs.append(('unit internally disconnected',u))
pubA=sum(comps[k].area for k,l in lab.items() if 'unit' not in l)
print('public',round(pubA,1),'units total',round(sum(ua.values()),1))
for e in errs: print('ERR',e)
print('errors',len(errs))
