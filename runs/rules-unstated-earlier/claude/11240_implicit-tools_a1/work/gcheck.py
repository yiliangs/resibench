import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import O,C1,C2
d=json.load(open('layout.json'))
inner=Polygon(O).buffer(-d['facade'],join_style=2)
solid=[LineString(w['path']).buffer(max(w['thickness']/2,0.002),cap_style=2,join_style=2) for w in d['walls']]
free=inner.difference(unary_union(solid+[Polygon(C1),Polygon(C2)]))
polys=list(free.geoms)
tot={}
used=set()
for l in d['labels']:
    h=[i for i,p in enumerate(polys) if p.contains(Point(l['at']))]
    assert len(h)==1,l
    used.add(h[0]); tot[l.get('unit')]=tot.get(l.get('unit'),0)+polys[h[0]].area
print({k:round(v,1) for k,v in tot.items()})
print('unlabelled',[round(p.area,3) for i,p in enumerate(polys) if i not in used])
for l in d['labels']:
    if l.get('unit') is None: continue
    p=[p for p in polys if p.contains(Point(l['at']))][0]
    for c in (C1,C2):
        if p.distance(Polygon(c))<0.05: print('touch core',l)
print('ok')
