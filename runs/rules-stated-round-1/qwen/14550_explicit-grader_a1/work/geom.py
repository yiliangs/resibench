import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(DATA['outline'])
THETA = math.atan2(0.44, 10.04)  # ~2.507 deg, main direction of long edges
C, S = math.cos(THETA), math.sin(THETA)

def to_local(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_world(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

def poly_local(coords):
    return Polygon([to_local(p) for p in coords])

OUT_L = poly_local(DATA['outline'])
CORES_L = [poly_local(c['polygon']) for c in DATA['cores']]

if __name__ == '__main__':
    print('theta deg', math.degrees(THETA))
    print('outline local bounds', OUT_L.bounds)
    print('outline local verts:')
    for p in OUT_L.exterior.coords:
        print('  %.3f %.3f' % p)
    for i, c in enumerate(CORES_L):
        print('core', i, DATA['cores'][i]['type'], 'area %.2f' % c.area, 'bounds', tuple(round(b,3) for b in c.bounds))
        for p in c.exterior.coords:
            print('  %.3f %.3f' % p)
    print('plate area', OUT_L.area)
    # edge directions histogram
    from collections import defaultdict
    tot = OUT_L.length
    dirs = defaultdict(float)
    cs = list(OUT_L.exterior.coords)
    for a, b in zip(cs[:-1], cs[1:]):
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        dirs[round(ang,1)] += L
    for k in sorted(dirs):
        if dirs[k] > 1: print('dir %.1f len %.2f (%.1f%%)' % (k, dirs[k], 100*dirs[k]/tot))
