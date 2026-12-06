import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])

# dominant direction: long edge from (0.07,27.87)->(19.34,36.21) area
# find best fit: use edge (1.39,28.73)->(15.01,34.38)
p1 = np.array([1.39,28.73]); p2 = np.array([15.01,34.38])
u = (p2-p1)/np.linalg.norm(p2-p1)
v = np.array([-u[1],u[0]])
print('u',u,'angle',math.degrees(math.atan2(u[1],u[0])))
# origin: corner near (0,28.04)
O = np.array([0.0,28.04])
R = np.array([u,v])  # rows
def to_local(pts):
    pts = np.asarray(pts)
    return (pts - O) @ R.T
def to_world(pts):
    pts = np.asarray(pts)
    return pts @ R + O

lo = to_local(DATA['outline'])
print('local outline:')
for p in lo: print([round(float(x),2) for x in p])
print('local bbox', lo.min(axis=0), lo.max(axis=0))
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    lc = to_local(poly)
    print(c['type'], [[round(float(x),2) for x in p] for p in lc])
