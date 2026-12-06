import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
lay=json.load(open('layout.json'))
O=Polygon(d['outline'])
band=O.difference(O.buffer(-lay['facade'],join_style=2))
cores=[]
for c in d['cores']:
    pg=c['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
cores=[Polygon(c.exterior) for c in cores]
ws=[]
for w in lay['walls']:
    t=max(w['thickness'],0.002)
    ws.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
solid=unary_union([band]+ws+cores)
free=O.difference(solid)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
polys=[p for p in polys if p.area>0.0001]
used=set(); units={}
for lb in lay['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); a=polys[i].area
    u=lb.get('unit','pub')
    units.setdefault(u,[]).append((lb['type'],round(a,1)))
for i,p in enumerate(polys):
    if i not in used: print('UNLABELED',round(p.area,2),p.representative_point())
for u,v in units.items(): print(u, round(sum(a for t,a in v if t!='balcony'),1), v)
for dr in lay['doors']:
    pt=Point(dr['at'])
    ins=[i for i,w in enumerate(ws) if w.buffer(0.01).contains(pt)]
    if not ins: print('DOOR NOT IN WALL',dr)

import math
lab={}
for lb in lay['labels']:
    for i,p in enumerate(polys):
        if p.contains(Point(lb['at'])): lab[i]=(lb['type'],lb.get('unit','pub'))
def room_at(pt):
    for i,p in enumerate(polys):
        if p.contains(Point(pt)): return i
    return None
edges=[]
for dr in lay['doors']:
    x,y=dr['at']; best=None
    for w in lay['walls']:
        P=w['path']
        for a,b in zip(P,P[1:]):
            ls=LineString([a,b]); dd=ls.distance(Point(x,y))
            if dd<0.02 and (best is None or dd<best[0]): best=(dd,a,b,w['thickness'])
    _,a,b,t=best; L_=math.dist(a,b); ux,uy=(b[0]-a[0])/L_,(b[1]-a[1])/L_; nx,ny=-uy,ux
    off=t/2+0.08; sides=[]
    for sgn in (1,-1):
        rs=set()
        for k in (-dr['width']/2,0,dr['width']/2):
            rs.add(room_at((x+ux*k+sgn*nx*off,y+uy*k+sgn*ny*off)))
        sides.append(rs)
    ok=all(len(s)==1 and None not in s for s in sides)
    r1,r2=list(sides[0])[0],list(sides[1])[0]
    print('door',dr['kind'],lab.get(r1),lab.get(r2),'' if ok else 'BAD SPAN',sides)
    edges.append((r1,r2))
# connectivity: open zero walls -> merged already? zero walls are 0.002 thick so split; treat adjacency via zero walls
zero=[LineString(w['path']).buffer(0.01) for w in lay['walls'] if w['thickness']==0]
for i in lab:
    for j in lab:
        if i<j and lab[i][1]==lab[j][1] and polys[i].buffer(0.01).intersection(polys[j].buffer(0.01)).area>0.005:
            edges.append((i,j))
import collections
g=collections.defaultdict(set)
for a,b in edges: g[a].add(b); g[b].add(a)
start=[i for i in lab if lab[i][1]=='pub'][0]
seen={start}; st=[start]
while st:
    n=st.pop()
    for m in g[n]:
        if m not in seen: seen.add(m); st.append(m)
print('unreachable',[lab[i] for i in lab if i not in seen])
cs=[Polygon(c['polygon']['exterior'] if isinstance(c['polygon'],dict) else c['polygon']) for c in d['cores']]
for i,(t,u) in lab.items():
    for k,c in enumerate(cs):
        dd=polys[i].distance(c)
        if u!='pub' and dd<0.05: print('UNIT TOUCHES CORE',t,u,k,dd)
        if u=='pub': print('pub-core',k,round(polys[i].intersection(c.buffer(0.02)).area,3))
    # min width approx
    w=0
    for r in [0.6,0.5,0.4,0.3]:
        if polys[i].buffer(-r).is_empty: w=2*r
    if w: print('narrow',t,u,'<',w)
    print(t,u,'facade' if polys[i].distance(O.exterior)<0.35 else 'INTERIOR')
