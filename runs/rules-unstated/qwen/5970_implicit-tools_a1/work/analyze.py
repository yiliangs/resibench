import json, math
from shapely.geometry import Polygon, MultiPolygon, box
from shapely.ops import unary_union

INP = json.load(open('/home/agent/work/input.json'))
outline = Polygon(INP['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)

# frame: axis along right facade segments, slope dx/dy = -0.1403
import numpy as np
d = np.array([-0.1403, 1.0]); d /= np.linalg.norm(d)
u = np.array([d[1], -d[0]])  # across, pointing east-ish
def st(p):
    p = np.array(p)
    return (float(p @ d), float(p @ u))  # (s along axis, t across)
def xy(s, t):
    p = s*d + t*u
    return (float(p[0]), float(p[1]))

print('axis d', d, 'u', u)
pts = [st(p) for p in INP['outline']]
ss = [p[0] for p in pts]; tt = [p[1] for p in pts]
print('s range', min(ss), max(ss), 't range', min(tt), max(tt))
print('--- outline vertices (s,t) ---')
for p, q in zip(INP['outline'], pts):
    print(f'{p[0]:6.2f},{p[1]:6.2f}  ->  s={q[0]:7.3f} t={q[1]:7.3f}')
print('--- cores (s,t) ---')
for c in INP['cores']:
    poly = c['polygon']
    print(c['type'], [tuple(round(v,3) for v in st(p)) for p in poly])
