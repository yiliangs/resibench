import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('layout.json'))
O=Polygon(d['outline']); inner=O.buffer(-o['facade'],join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
wl=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in o['walls'] if w['thickness']>0])
free=inner.difference(cores).difference(wl)
z=[LineString(w['path']) for w in o['walls'] if w['thickness']==0]
ps=[p for p in polygonize(unary_union([free.boundary]+z)) if free.contains(p.representative_point()) and p.area>1e-4]
A={}
for p in ps:
    ls=[l for l in o['labels'] if p.contains(Point(l['at']))]
    if len(ls)!=1: print('bad',len(ls),p.area); continue
    A[ls[0].get('unit','pub')]=A.get(ls[0].get('unit','pub'),0)+p.area
print({k:round(v,1) for k,v in A.items()}, len(ps), len(o['labels']))
for dd in o['doors']:
    if not wl.contains(Point(dd['at'])): print('door not in wall',dd)
for p in ps:
    if not any(p.contains(Point(l['at'])) for l in o['labels']): print(p.centroid, p.bounds)
