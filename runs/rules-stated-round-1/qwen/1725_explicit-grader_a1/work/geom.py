import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union, polygonize
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

outline = poly(DATA['outline'])
cores = [poly(c['polygon']) for c in DATA['cores']]

# main direction: weighted by edge length, mod 90
from collections import defaultdict
angs = []
xs, ys = outline.exterior.xy
for i in range(len(xs)-1):
    dx, dy = xs[i+1]-xs[i], ys[i+1]-ys[i]
    L = math.hypot(dx, dy)
    a = math.degrees(math.atan2(dy, dx)) % 90.0
    angs.append((a, L))
# cluster around -5.4 mod 90 = 84.6
tot = sum(L for a, L in angs if 80 < a < 89)
wsum = sum(a*L for a, L in angs if 80 < a < 89)
theta = math.radians(wsum/tot - 90.0)
C, S = math.cos(theta), math.sin(theta)

def to_uv(p):
    return (C*p[0] + S*p[1], -S*p[0] + C*p[1])
def to_xy(p):
    return (C*p[0] - S*p[1], S*p[0] + C*p[1])

def poly_uv(g):
    if g.geom_type == 'Polygon':
        return Polygon([to_uv(p) for p in g.exterior.coords],
                       [[to_uv(p) for p in r.coords] for r in g.interiors])
    return g

O = poly_uv(outline)
CU = [poly_uv(c) for c in cores]

if __name__ == '__main__':
    print('theta deg', math.degrees(theta))
    print('outline uv bounds', O.bounds)
    print('OUTLINE UV:')
    for p in O.exterior.coords:
        print('  (%.2f, %.2f)' % p)
    for i, c in enumerate(CU):
        print('core', i, DATA['cores'][i]['type'], 'bounds', tuple(round(v,2) for v in c.bounds), 'area', round(c.area,2))
