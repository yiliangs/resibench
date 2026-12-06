import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data = json.load(open('/home/agent/work/input.json'))
O = Polygon(data['outline'])
for t in (0.2,0.25,0.3,0.35):
    inner = O.buffer(-t, join_style=2)
    print('facade',t,'band area', round(O.area-inner.area,2))
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
print('cores area', cores.area)
hull = O.convex_hull
print('hull area', hull.area, 'diff', hull.area-O.area)
d = hull.difference(O)
if d.geom_type=='MultiPolygon':
    for g in d.geoms:
        if g.area>0.3: print('  recess area',round(g.area,2),'bounds',[round(x,2) for x in g.bounds])
else:
    print('  recess', d.area)
