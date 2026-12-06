import json,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
exec(open('gen.py').read().split('# local layout')[0])
d=json.load(open('layout.json'))
out=Polygon(O); core=Polygon(C)
inner=out.buffer(-d['facade'],join_style=2)
ws=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in d['walls'] if w['thickness']>0]
lines=[LineString(w['path']) for w in d['walls']]
free=inner.difference(unary_union(ws+[core]))
# split by zero lines
import shapely
zl=[LineString(w['path']) for w in d['walls'] if w['thickness']==0]
pieces=[free]
if zl:
    from shapely.ops import split
    for z in zl:
        np_=[]
        for p in pieces:
            r=split(p,z)
            np_+= [x for x in r.geoms]
        pieces=np_
polys=[]
for p in pieces:
    if p.geom_type=='MultiPolygon': polys+=list(p.geoms)
    else: polys.append(p)
tot={}
used=0
for l in d['labels']:
    pt=Point(l['at']); hit=[p for p in polys if p.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    p=hit[0]; used+=p.area
    k=l.get('unit','pub'); tot[k]=tot.get(k,0)+p.area
    mrr=p.minimum_rotated_rectangle
    print(f"{k} {l['type']:10s} {p.area:6.2f}")
print({k:round(v,1) for k,v in tot.items()})
unl=[p.area for p in polys if not any(p.contains(Point(l['at'])) for l in d['labels'])]
print('unlabelled',[round(x,2) for x in unl if x>0.01])
print('coverage',(out.area-sum(unl))/out.area)
