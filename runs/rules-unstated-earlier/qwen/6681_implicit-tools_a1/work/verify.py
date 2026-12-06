import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize

inp = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(inp['outline'])
CORES = [Polygon(c['polygon']) for c in inp['cores']]
F = lay['facade']
INNER = OUT.buffer(-F, join_style=2)
BAND = OUT.difference(INNER)

bands=[]; zero=[]; wlines=[]
for w in lay['walls']:
    ls = LineString(w['path']); wlines.append((ls,w['thickness']))
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
obs = unary_union(bands+CORES)
free = INNER.difference(obs)
faces=[p for p in polygonize(unary_union([free.boundary]+zero)) if free.contains(p.representative_point())]
def face_at(pt):
    q=Point(pt)
    for i,f in enumerate(faces):
        if f.contains(q): return i
    return None
lab={}
for l in lay['labels']:
    i=face_at(l['at'])
    assert i is not None, ('label in wall',l)
    assert i not in lab, ('dup',l)
    lab[i]=(l['type'], l.get('unit'))
name=lambda i: f"{lab[i][0]}#{lab[i][1]}" if i in lab else f"unlabelled{i}"

# ---- adjacency graph ----
adj={i:set() for i in range(len(faces))}
def connect(a,b,why):
    if a is not None and b is not None and a!=b:
        adj[a].add(b); adj[b].add(a)
# open plan (zero thickness) links
for ls in zero:
    n=max(2,int(ls.length/0.15))
    for k in range(n+1):
        p=ls.interpolate(k/n, normalized=True)
        t=ls.interpolate(min(1.0,(k/n)+0.01)); t2=ls.interpolate(max(0.0,(k/n)-0.01))
        d=np.array([t.x-t2.x,t.y-t2.y]); d=d/np.linalg.norm(d); nrm=np.array([-d[1],d[0]])
        a=face_at((p.x+0.02*nrm[0],p.y+0.02*nrm[1])); b=face_at((p.x-0.02*nrm[0],p.y-0.02*nrm[1]))
        connect(a,b,'open')
# doors
doorinfo=[]
for dr in lay['doors']:
    p=Point(dr['at'])
    cand=[(ls,t) for ls,t in wlines if t>0 and ls.distance(p)<0.06]
    if not cand:
        print('DOOR NOT ON WALL', dr); continue
    ls,t=min(cand,key=lambda z:z[0].distance(p))
    s=ls.project(p); pc=ls.interpolate(s)
    t1=ls.interpolate(min(ls.length,s+0.05)); t0=ls.interpolate(max(0,s-0.05))
    d=np.array([t1.x-t0.x,t1.y-t0.y]); d=d/np.linalg.norm(d); nrm=np.array([-d[1],d[0]])
    half=dr['width']/2
    ends=[ls.interpolate(max(0,s-half)), ls.interpolate(min(ls.length,s+half))]
    ok_ends = (s-half) >= -0.02 and (s+half) <= ls.length+0.02
    A=set(); B=set()
    for k in range(9):
        q=ls.interpolate(max(0,min(ls.length,s-half+ (2*half)*k/8)))
        a=face_at((q.x+(t/2+0.03)*nrm[0], q.y+(t/2+0.03)*nrm[1]))
        b=face_at((q.x-(t/2+0.03)*nrm[0], q.y-(t/2+0.03)*nrm[1]))
        A.add(a); B.add(b)
    A.discard(None); B.discard(None)
    doorinfo.append((dr,sorted(A),sorted(B),ok_ends,round(ls.length-s,2),round(s,2)))
    for a in A:
        for b in B: connect(a,b,'door')
    if len(A)!=1 or len(B)!=1:
        print('DOOR AMBIGUOUS', dr['at'], [name(i) for i in A], [name(i) for i in B])
    if not ok_ends: print('DOOR OVERHANGS WALL', dr)

print('--- doors ---')
for dr,A,B,ok,_,_ in doorinfo:
    print(f"  {dr['kind']:8s} w={dr['width']} {[name(i) for i in A]} <-> {[name(i) for i in B]}")

# ---- reachability ----
pub=[i for i in lab if lab[i]==('corridor',None)]
ent=[(dr,A,B) for dr,A,B,ok,_,_ in doorinfo if dr['kind']=='entrance']
print('--- entrance doors ---')
for dr,A,B in ent:
    print('  ',[name(i) for i in A],'<->',[name(i) for i in B])
# every labelled room must reach public corridor through its own unit only
for i,(typ,unit) in lab.items():
    if unit is None: continue
    seen={i}; stack=[i]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in seen: continue
            if y in lab and lab[y][1] is not None and lab[y][1]!=unit: continue
            seen.add(y); stack.append(y)
    reach_pub = any(y in pub for y in seen)
    if not reach_pub: print('NOT REACHABLE', name(i))
print('public corridor faces', [name(i) for i in pub])
for i in pub:
    d=faces[i].distance(CORES[0])
    print('  corridor touches staircase:', d<1e-6, 'dist', round(d,4))
    print('  corridor touches lift:', faces[i].distance(CORES[1])<1e-6)

# ---- unit / core contact ----
for i,(typ,unit) in lab.items():
    if unit is None: continue
    for c in CORES:
        inter=faces[i].boundary.intersection(c.boundary)
        if inter.length>1e-6: print('UNIT TOUCHES CORE', name(i), round(inter.length,3))
# ---- window access ----
def facade_len(f):
    b=f.boundary; n=max(20,int(b.length/0.05)); tot=0.0
    for k in range(n):
        p=b.interpolate((k+0.5)/n, normalized=True)
        if OUT.boundary.distance(p) <= F+0.02: tot+=b.length/n
    return tot
for i,(typ,unit) in lab.items():
    if typ in ('bedroom','living','kitchen','dining'):
        L=facade_len(faces[i])
        if L<0.8: print('NO WINDOW', name(i), round(L,2))
# ---- room sizes ----
print('--- rooms ---')
for i,(typ,unit) in sorted(lab.items(), key=lambda z:(str(z[1][1]),z[1][0])):
    f=faces[i]
    # min width via largest inscribed circle proxy: erosion
    r=0.0
    while f.buffer(-r-0.05).area>0: r+=0.05
    print(f'  {name(i):18s} area {f.area:6.2f}  max_inscribed_r {r:.2f}  facade {facade_len(f):5.2f}')
print('total labelled', round(sum(faces[i].area for i in lab),2), 'unused', round(free.area-sum(faces[i].area for i in lab),3))
