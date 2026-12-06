import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, data['plate_area'])

c, s = 0.94923, -0.31449   # width dir b
# u = c*x + s*y ; v = -s*x + c*y
def to_local(p):
    x, y = p
    return (c*x + s*y + 1.21, -s*x + c*y - 3.645)
def to_world(p):
    u, v = p[0]-1.21, p[1]+3.645
    return (c*u - s*v, s*u + c*v)

ol = Polygon([to_local(p) for p in data['outline']])
print('local bounds', ol.bounds)
for i, core in enumerate(data['cores']):
    poly = core['polygon']
    if isinstance(poly, dict):
        ext = [to_local(p) for p in poly['exterior']]
        holes = [[to_local(p) for p in h] for h in poly['holes']]
        cp = Polygon(ext, holes)
    else:
        cp = Polygon([to_local(p) for p in poly])
    print(i, core['type'], 'area %.2f' % cp.area, 'bounds', tuple(round(v,2) for v in cp.bounds))
    print('   ', [(round(a,2), round(b,2)) for a,b in cp.exterior.coords])
