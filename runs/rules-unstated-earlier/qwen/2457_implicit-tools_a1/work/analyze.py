import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = np.array(data['outline'])
# building axis from edge (14.15,0)->(19.5,2.44)
d = np.array([19.5-14.15, 2.44-0.0])
theta = math.atan2(d[1], d[0])
c, s = math.cos(theta), math.sin(theta)
R = np.array([[c, s], [-s, c]])  # rotate by -theta
def tf(p):
    return np.array(p) @ R.T
def itf(p):
    return np.array(p) @ R

print('theta deg', math.degrees(theta))
o = tf(outline)
print('outline uv bounds', o.min(0), o.max(0))
print('outline uv:')
for p in o:
    print([round(v,3) for v in p])
print('plate area', Polygon(o).area)
for i, core in enumerate(data['cores']):
    poly = core['polygon']
    if isinstance(poly, dict):
        ext = tf(poly['exterior'])
        holes = [tf(h) for h in poly['holes']]
        P = Polygon(ext, holes)
        print(i, core['type'], 'area', round(P.area,2), 'bounds', [round(v,2) for v in P.bounds])
        print('  ext:', [[round(v,2) for v in p] for p in ext])
        for h in holes:
            print('  hole:', [[round(v,2) for v in p] for p in h])
    else:
        ext = tf(poly)
        P = Polygon(ext)
        print(i, core['type'], 'area', round(P.area,2), 'bounds', [round(v,2) for v in P.bounds])
        print('  ext:', [[round(v,2) for v in p] for p in ext])
