import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)

# long-axis direction from edge (8.25,6.75)->(6.16,11.14)
import numpy as np
d = np.array([6.16-8.25, 11.14-6.75]); d = d/np.linalg.norm(d)
e_v = d                      # along length (up-left)
e_u = np.array([d[1], -d[0]])  # across width
print('e_v', e_v, 'e_u', e_u)

def to_uv(p):
    p = np.array(p)
    return [float(p@e_u), float(p@e_v)]

def to_xy(q):
    q = np.array(q)
    return [float(q[0]*e_u[0]+q[1]*e_v[0]), float(q[0]*e_u[1]+q[1]*e_v[1])]

uv_outline = [to_uv(p) for p in data['outline']]
print('outline uv:')
for p in uv_outline: print([round(v,3) for v in p])

for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [to_uv(p) for p in poly['exterior']]
        holes = [[to_uv(p) for p in h] for h in poly['holes']]
        P = Polygon(ext, holes)
        print(c['type'], 'ext', [[round(v,3) for v in p] for p in ext])
        for h in holes: print('  hole', [[round(v,3) for v in p] for p in h])
    else:
        ext = [to_uv(p) for p in poly]
        P = Polygon(ext)
        print(c['type'], [[round(v,3) for v in p] for p in ext])
    print('  area', P.area)
