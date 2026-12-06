import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = Polygon(INPUT['outline'])
CORES = []
for c in INPUT['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        CORES.append((c['type'], Polygon(p['exterior'], p['holes'])))
    else:
        CORES.append((c['type'], Polygon(p)))

# shear design frame: world = A @ design + t
# horizontal edges slope b=dy/dx, vertical edges lean a=dx/dy
b = (1.87-0.18)/(25.46-1.67)
a = (0.0-1.22)/(19.16-2.0)
A = np.array([[1.0, a],[b, 1.0]])
Ainv = np.linalg.inv(A)

def to_world(pts):
    pts = np.atleast_2d(np.array(pts, dtype=float))
    w = pts @ A.T
    return [list(np.round(p, 2)) for p in w]

def to_design(pts):
    pts = np.atleast_2d(np.array(pts, dtype=float))
    d = pts @ Ainv.T
    return d

if __name__ == '__main__':
    d = to_design(INPUT['outline'])
    print('design outline bbox', d.min(0), d.max(0))
    for v in d:
        print([round(x,2) for x in v])
    print('cores in design:')
    for t, p in CORES:
        dd = to_design(list(p.exterior.coords))
        print(t, [list(np.round(v,2)) for v in dd])
    print('plate area', OUTLINE.area)
