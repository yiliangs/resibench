import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = np.array(data['outline'])
core = np.array(data['cores'][0]['polygon'])

# local frame from core edge
e = core[1] - core[0]
u = e / np.linalg.norm(e)
v = np.array([-u[1], u[0]])
origin = np.array([0.0, 5.88])

def to_local(p):
    d = np.asarray(p) - origin
    return np.stack([d @ u, d @ v], axis=-1)

def to_global(p):
    p = np.asarray(p)
    return origin + p[..., 0:1] * u + p[..., 1:2] * v

lo = to_local(outline)
lc = to_local(core)
print('u,v =', u, v)
print('outline local:')
for p in lo:
    print(f'  ({p[0]:.3f}, {p[1]:.3f})')
print('core local:')
for p in lc:
    print(f'  ({p[0]:.3f}, {p[1]:.3f})')
poly = Polygon(lo)
print('area', poly.area, 'bounds', poly.bounds)
