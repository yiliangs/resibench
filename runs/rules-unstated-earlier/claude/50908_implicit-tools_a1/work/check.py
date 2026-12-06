import json
from geo import *
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
d=json.load(open('layout.json'))
f=d['facade']
band=P.difference(P.buffer(-f,join_style=2))
solids=[band,Polygon(st),Polygon(el)]
lines=[]
for w in d['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: lines.append(ls)
S=unary_union(solids)
free=P.difference(S)
# split by zero lines
from shapely.ops import split
for ln in lines:
    free=unary_union(split(free,ln.buffer(0.001,cap_style=2)) ) if False else free.difference(ln.buffer(0.002,cap_style=2))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for l in d['labels']:
    pt=Point(l['at']); hit=[i for i,p in enumerate(parts) if p.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    ar=parts[i].area; u=l.get('unit','pub')
    tot[u]=tot.get(u,0)+ar
    print(u,l['type'],round(ar,1))
print({k:round(v,1) for k,v in tot.items()})
for i,p in enumerate(parts):
    if i not in used and p.area>0.05: print('UNLABELED',round(p.area,2),p.representative_point())
for dr in d['doors']:
    pt=Point(dr['at']); n=[i for i,p in enumerate(parts) if p.distance(pt)<0.3]
    print('door',dr['kind'],[ (next((l['type'],l.get('unit')) for l in d['labels'] if parts[i].contains(Point(l['at']))) if i in used else 'X') for i in n])
