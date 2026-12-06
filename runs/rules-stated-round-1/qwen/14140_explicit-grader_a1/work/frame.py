import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
TH = 56.72
th = math.radians(TH)
d = np.array([math.cos(th), math.sin(th)])   # along band (u)
nvec = np.array([math.sin(th), -math.cos(th)])  # across band (v), into plate

def to_uv(p):
    p = np.array(p, dtype=float)
    return np.array([p @ d, p @ nvec])

def to_xy(p):
    p = np.array(p, dtype=float)
    return p[0]*d + p[1]*nvec

out_uv = Polygon([to_uv(p) for p in D['outline']])
print('rectified outline bounds', out_uv.bounds, 'area', out_uv.area)
print('rectified outline vertices:')
for p in list(out_uv.exterior.coords):
    print(f'  ({p[0]:7.3f}, {p[1]:7.3f})')
print()
for i, c in enumerate(D['cores']):
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [to_uv(p) for p in poly['exterior']]
        q = Polygon(ext, [[to_uv(p) for p in h] for h in poly.get('holes', [])])
    else:
        q = Polygon([to_uv(p) for p in poly])
    print(i, c['type'], 'bounds', tuple(round(x,3) for x in q.bounds), 'area', round(q.area,3))
