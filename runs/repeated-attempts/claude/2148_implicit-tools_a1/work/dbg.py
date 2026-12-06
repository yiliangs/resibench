import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from rot import D,R
L=json.load(open('layout.json'))
O=Polygon(D['outline']); F=L['facade']; inner=O.buffer(-F,join_style=2)
cores=[Polygon(k['polygon']) for k in D['cores']]
CU=unary_union(cores)
WU=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.01)/2,cap_style=2,join_style=2) for w in L['walls']])
free=inner.difference(WU).difference(CU)
for c in free.geoms:
    for l in L['labels']:
        if 'unit' not in l and c.contains(Point(l['at'])):
            print(l['at'],[tuple(round(x,2) for x in R(p)) for p in c.exterior.coords])
