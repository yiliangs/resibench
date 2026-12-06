import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
out = Polygon(inp['outline'])
print('outline area', out.area, inp['plate_area'])
print('bounds', out.bounds)

# rotated frame aligned with bottom edge
import numpy as np
p0 = np.array([0.0, 2.04]); p1 = np.array([16.68, 0.16])
u = (p1-p0)/np.linalg.norm(p1-p0)
v = np.array([-u[1], u[0]])
print('u', u, 'v', v, 'angle deg', math.degrees(math.atan2(u[1],u[0])))
def to_uv(pt):
    d = np.array(pt)-p0
    return (float(d@u), float(d@v))
def to_xy(pt):
    q = p0 + pt[0]*u + pt[1]*v
    return (float(q[0]), float(q[1]))
print('--- outline in uv ---')
for pt in inp['outline']:
    a=to_uv(pt); print([round(a[0],2), round(a[1],2)])
for c in inp['cores']:
    print('--- core', c['type'], 'area', Polygon(c['polygon']).area)
    for pt in c['polygon']:
        a=to_uv(pt); print([round(a[0],2), round(a[1],2)])
inner = out.buffer(-0.3, join_style=2)
print('interior area (facade .3)', inner.area)
cores = unary_union([Polygon(c['polygon']) for c in inp['cores']])
print('cores area', cores.area, 'bounds', cores.bounds)
print('free area', inner.difference(cores).area)
