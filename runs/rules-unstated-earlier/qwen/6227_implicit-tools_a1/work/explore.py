import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# long edge direction from (13.05,55.47) -> (41.85,7.59)
import numpy as np
p0 = np.array([13.05,55.47]); p1 = np.array([41.85,7.59])
d = (p1-p0)/np.linalg.norm(p1-p0)
n = np.array([-d[1], d[0]])
print('d', d, 'n', n)
# origin: NW corner
org = np.array([0.41,48.13])
def rot(p):
    v = np.array(p)-org
    return [round(float(v@d),3), round(float(v@n),3)]
def inv(q):
    v = org + q[0]*d + q[1]*n
    return [round(float(v[0]),2), round(float(v[1]),2)]

print('outline rotated:')
print([rot(p) for p in data['outline']])
for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']
    else:
        ext = poly
    P = Polygon(ext)
    print(c['type'], 'area', round(P.area,2), 'rot bbox', [round(x,2) for x in P.bounds], )
    print('  rot pts:', [rot(p) for p in ext])
# rotated bounds of outline
ro = [rot(p) for p in data['outline']]
xs=[p[0] for p in ro]; ys=[p[1] for p in ro]
print('rot outline bounds', min(xs), max(xs), min(ys), max(ys))
