import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

INPUT = json.loads(open('/home/agent/work/input.json').read())

THETA = math.radians(9.0)
C, S = math.cos(THETA), math.sin(THETA)

def fwd(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

def inv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def poly_from(spec):
    if isinstance(spec, dict):
        return Polygon(spec['exterior'], spec.get('holes', []))
    return Polygon(spec)

OUTLINE = poly_from(INPUT['outline'])
CORES = [(c['type'], poly_from(c['polygon'])) for c in INPUT['cores']]

def rshape(g):
    return affinity.rotate(g, 9.0, origin=(0, 0))

ROUT = rshape(OUTLINE)
RCORES = [(t, rshape(p)) for t, p in CORES]

if __name__ == '__main__':
    print('plate area', OUTLINE.area, INPUT['plate_area'])
    print('rotated outline bounds', ROUT.bounds)
    print('rotated outline:')
    for x, y in ROUT.exterior.coords:
        print(f'  ({x:.2f}, {y:.2f})')
    for t, p in RCORES:
        print(t, 'bounds', [round(v, 2) for v in p.bounds], 'area', round(p.area, 2))
        if t == 'staircase':
            print('  ext:', [(round(x,2), round(y,2)) for x,y in p.exterior.coords])
    print('core total area', round(sum(p.area for _, p in RCORES), 2))
    facade = ROUT.difference(ROUT.buffer(-0.3))
    print('facade band 0.3 area', round(facade.area, 2))
    inner = ROUT.buffer(-0.3)
    free = inner.difference(unary_union([p for _, p in RCORES]))
    print('free area (inner minus cores)', round(free.area, 2))
    # zone areas split at stair bands
    for name, y0, y1 in [('south', -5, 10.6), ('stair1band', 10.6, 14.4), ('middle', 14.4, 36.4), ('stair2band', 36.4, 39.4), ('north', 39.4, 60)]:
        z = free.intersection(box(-10, y0, 40, y1))
        print(name, round(z.area, 2))
