import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import *
L=json.load(open('layout.json'))
O=Polygon(D['outline']); inner=O.buffer(-0.3,join_style=2)
cores=[Polygon(c['polygon']) for c in D['cores']]
ws=[LineString(w['path']).buffer(max(w['thickness'],0.01)/2,cap_style=2,join_style=2) for w in L['walls']]
free=inner.difference(unary_union(ws+cores))
for p in free.geoms:
    if p.contains(Point(L['labels'][0]['at'])):
        q=Polygon([R(c) for c in p.exterior.coords]); print([tuple(round(v,2) for v in c) for c in q.exterior.coords])
