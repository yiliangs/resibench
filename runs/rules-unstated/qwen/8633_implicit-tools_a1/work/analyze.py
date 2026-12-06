import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# rotation: fit bottom long edge direction
import numpy as np
pts = data['outline']
# bottom edge points roughly y < 0.2*x + 11 ; use two far points
p0 = np.array([58.49, 0.0]); p1 = np.array([0.0, 10.67])
d = p1 - p0; d = d/np.linalg.norm(d)
# u axis along band to the right = -d
ang = math.atan2(0.17946264809436757, 0.9837647879137356)
c, s = math.cos(ang), math.sin(ang)
print('angle deg', math.degrees(ang), 'c,s', c, s)
def uv(p):
    x, y = p
    return (x*c - y*s, x*s + y*c)
def xy(p):
    u, v = p
    return (u*c + v*s, -u*s + v*c)

for name, poly in [('outline', pts)]:
    us = [uv(p) for p in poly]
    print(name, 'u range', min(p[0] for p in us), max(p[0] for p in us),
          'v range', min(p[1] for p in us), max(p[1] for p in us))

for i, core in enumerate(data['cores']):
    poly = core['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    us = [uv(p) for p in poly]
    print(i, core['type'], 'u[%.2f, %.2f] v[%.2f, %.2f]' % (
        min(p[0] for p in us), max(p[0] for p in us),
        min(p[1] for p in us), max(p[1] for p in us)))

# top edge v values along u
print('--- outline vertices in uv ---')
for p in pts:
    u, v = uv(p)
    print('%.2f %.2f' % (u, v))
