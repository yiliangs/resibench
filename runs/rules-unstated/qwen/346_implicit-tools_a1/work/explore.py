import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(data['outline'])
print('area', outline.area)

# dominant long-edge direction
u = np.array([16.36-9.65, 7.09-2.89]); u /= np.linalg.norm(u)
v = np.array([-u[1], u[0]])
print('u', u, 'v', v, 'angle', math.degrees(math.atan2(u[1], u[0])))

# origin: intersection of left edge (through (5.35,1.92),(0.09,10.5)) and bottom edge (through (9.65,2.89) dir u)
p1 = np.array([5.35, 1.92]); d1 = np.array([0.09-5.35, 10.5-1.92]); d1 /= np.linalg.norm(d1)
p2 = np.array([9.65, 2.89])
# p1 + a d1 = p2 + b u
A = np.array([d1, -u]).T
a, b = np.linalg.solve(A, p2 - p1)
O = p1 + a * d1
print('origin', O)

def to_local(pts):
    pts = np.asarray(pts) - O
    return np.stack([pts @ u, pts @ v], axis=1)

def to_world(pts):
    pts = np.asarray(pts)
    return pts[:, 0:1] * u + pts[:, 1:2] * v + O

loc = to_local(data['outline'])
print('outline local:')
for p in loc:
    print(f'  ({p[0]:.2f}, {p[1]:.2f})')
print('bounds', loc.min(axis=0), loc.max(axis=0))

core = data['cores'][0]['polygon']
print('core exterior local:', [tuple(np.round(p, 2)) for p in to_local(core['exterior'])])
print('core hole local:', [tuple(np.round(p, 2)) for p in to_local(core['holes'][0])])

for f in (0.3, 0.35, 0.4):
    inner = outline.buffer(-f, join_style=2)
    print('facade', f, 'inner area', round(inner.area, 2), 'band', round(outline.area - inner.area, 2))
cp = Polygon(core['exterior'], core['holes'])
print('core area', cp.area)
