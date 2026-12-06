import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import outline, cores
L=json.load(open('layout.json'))
O=Polygon(outline)
band=O.difference(O.buffer(-L['facade'],join_style=2))
ws=[]
for w in L['walls']:
    t=w['thickness']
    if t>0: ws.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
    else: ws.append(LineString(w['path']).buffer(0.001,cap_style=2,join_style=2))
cs=[Polygon(c['polygon']) for c in cores]
free=O.difference(unary_union([band]+ws+cs))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for lb in L['labels']:
    p=Point(lb['at'])
    hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i)
    a=polys[i].area
    print(lb.get('unit'),lb['type'],round(a,2))
    tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
for i,g in enumerate(polys):
    if i not in used and g.area>0.01: print('UNLABELED',round(g.area,3),g.representative_point())
print({k:round(v,1) for k,v in tot.items()})
# wall overlapping cores
for c in cs:
    print('core overlap', round(unary_union(ws).intersection(c).area,3))
