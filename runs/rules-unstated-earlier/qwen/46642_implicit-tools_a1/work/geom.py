import json
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union, polygonize

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]
CORE_SOLID = unary_union(CORES)

if __name__ == '__main__':
    print('outline area', OUT.area)
    print('perimeter', OUT.length)
    for c in CORES:
        print('core', c.bounds, c.area)
    zones = {
        'west wing': box(0, 8.8, 9.88, 21.64),
        'north arm': box(9.88, 21.64, 20.98, 34.7),
        'central west': box(9.88, 10.05, 17.75, 21.64),
        'south block': box(16.23, 0, 28.9, 14.46),
        'central mid': box(17.75, 10.05, 28.9, 14.46),
        'east of stair': box(22.55, 14.06, 28.9, 25.06),
        'east wing': box(28.9, 14.06, 36.99, 26.15),
        'north of east wing strip': box(22.55, 20.76, 29.38, 25.06),
    }
    for k, z in zones.items():
        print(k, round(OUT.intersection(z).area, 2))
    # probe points
    for pt in [(20.5, 22), (21, 24), (20.5, 26), (20.5, 28), (18, 21), (23, 21), (25, 24.5), (12, 12), (18, 12), (28, 5)]:
        print(pt, OUT.contains(Point(pt)))
