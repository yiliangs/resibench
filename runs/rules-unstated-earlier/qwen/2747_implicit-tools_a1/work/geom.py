import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from shapely import affinity
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))

# Long axis direction from the straighter east edge
p1 = np.array([29.09, 6.84]); p2 = np.array([12.25, 38.01])
d = p2 - p1; d = d / np.linalg.norm(d)      # along bar, towards top-left
n = np.array([d[1], -d[0]])                  # across, towards east facade
# origin: west edge through (16.98, 0)
O = np.array([16.98, 0.0])
def to_ab(p):
    v = np.array(p) - O
    return np.array([v @ d, v @ n])
def to_xy(a, b):
    v = a * d + b * n + O
    return [float(v[0]), float(v[1])]

outline = Polygon(DATA['outline'])
cores = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        g = Polygon(poly['exterior'], poly.get('holes', []))
    else:
        g = Polygon(poly)
    cores.append((c['type'], g))

if __name__ == '__main__':
    print('axis d', d, 'n', n)
    print('outline area', outline.area)
    # outline bbox in ab
    ab = np.array([to_ab(p) for p in DATA['outline']])
    print('outline a range', ab[:,0].min(), ab[:,0].max())
    print('outline b range', ab[:,1].min(), ab[:,1].max())
    for t, g in cores:
        cab = np.array([to_ab(p) for p in g.exterior.coords])
        print(f'{t:10s} area={g.area:6.2f} a=[{cab[:,0].min():6.2f},{cab[:,0].max():6.2f}] b=[{cab[:,1].min():6.2f},{cab[:,1].max():6.2f}]')
