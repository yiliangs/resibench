import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
outline = data['outline']
core = data['cores'][0]['polygon']

# basis from long edge (0,8.28)->(17.18,21.62)
p0 = np.array([0.0, 8.28]); p1 = np.array([17.18, 21.62])
u = (p1 - p0); u /= np.linalg.norm(u)
v = np.array([-u[1], u[0]])
origin = np.array([6.42, 0.0])  # corner

def to_uv(p):
    d = np.array(p) - origin
    return [round(float(d @ u), 3), round(float(d @ v), 3)]

def to_xy(p):
    q = origin + p[0]*u + p[1]*v
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

print('u =', u, 'v =', v)
print('outline uv:')
for p in outline:
    print(to_uv(p), p)
print('core uv:')
for p in core:
    print(to_uv(p), p)
poly = Polygon(outline)
print('plate area', poly.area, 'perimeter', poly.length)
cp = Polygon(core)
print('core area', cp.area, 'core perim', cp.length)
