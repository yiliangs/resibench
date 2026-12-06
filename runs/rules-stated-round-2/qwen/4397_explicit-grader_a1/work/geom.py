import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))

# rotation angle: long edges have dx/dy ~ 0.162
THETA = math.atan2(1.54, 9.49)  # ~9.21 deg
C, S = math.cos(THETA), math.sin(THETA)

def rot(p):
    x, y = p
    return (x * C - y * S, x * S + y * C)

def unrot(p):
    x, y = p
    return (x * C + y * S, -x * S + y * C)

def poly_of(d):
    if isinstance(d, dict):
        return Polygon(d['exterior'], d.get('holes', []))
    return Polygon(d)

outline = Polygon(DATA['outline'])
outline_r = Polygon([rot(p) for p in DATA['outline']])
cores_r = [poly_of(c['polygon']) for c in DATA['cores']]
cores_r = [Polygon([rot(p) for p in c.exterior.coords],
                   [[rot(p) for p in h.coords] for h in c.interiors]) for c in cores_r]

if __name__ == '__main__':
    print('theta deg', math.degrees(THETA))
    print('outline rotated bounds', outline_r.bounds, 'area', outline_r.area)
    xs = [p[0] for p in outline_r.exterior.coords]
    ys = [p[1] for p in outline_r.exterior.coords]
    print('rotated outline vertices:')
    for p in outline_r.exterior.coords:
        print('  %.2f %.2f' % p)
    print('cores rotated:')
    for t, c in zip([c['type'] for c in DATA['cores']], cores_r):
        print(' ', t, ['%.2f' % v for v in c.bounds], 'area %.2f' % c.area)
    print('total core area', sum(c.area for c in cores_r))
