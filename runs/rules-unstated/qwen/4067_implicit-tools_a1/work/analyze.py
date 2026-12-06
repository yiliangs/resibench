import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
outline = np.array(data['outline'])
poly = Polygon(outline)
print('area', poly.area)

# principal direction from bottom end to top end
u = np.array([5.5-21.45, 35.3-2.74]); u /= np.linalg.norm(u)
v = np.array([u[1], -u[0]])  # rotate -90: v points to the right of u
origin = np.array([16.14, 0.0])
R = np.stack([u, v])  # rows
def to_local(p):
    p = np.atleast_2d(p)
    return (p - origin) @ R.T
def to_global(q):
    q = np.atleast_2d(q)
    return q @ R + origin

L = to_local(outline)
print('local outline (s,t):')
for p, q in zip(outline, L):
    print(f'  {p[0]:6.2f},{p[1]:6.2f}  ->  {q[0]:7.3f},{q[1]:7.3f}')
print('s range', L[:,0].min(), L[:,0].max())
print('t range', L[:,1].min(), L[:,1].max())
for c in data['cores']:
    print(c['type'], to_local(c['polygon']).round(3).tolist())
