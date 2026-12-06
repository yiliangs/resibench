import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
ANG = math.atan2(-11.25, 26.92)          # long axis of the bar
C, S = math.cos(ANG), math.sin(ANG)

def to_world(p):
    x, y = p
    return (x * C - y * S, x * S + y * C)

def to_local(p):
    x, y = p
    return (x * C + y * S, -x * S + y * C)

def loc(geom):
    return affinity.rotate(geom, -math.degrees(ANG), origin=(0, 0))

OUT_L = loc(OUT)
CORES_L = []
for c in DATA['cores']:
    p = c['polygon']
    poly = Polygon(p) if not isinstance(p, dict) else Polygon(p['exterior'], p['holes'])
    CORES_L.append((c['type'], loc(poly)))

if __name__ == '__main__':
    print('local outline bounds', [round(v, 2) for v in OUT_L.bounds])
    print('perimeter', round(OUT.length, 2))
    for f in (0.3, 0.4, 0.45, 0.5):
        inner = OUT_L.buffer(-f, join_style=2)
        free = inner.difference(unary_union([p for _, p in CORES_L]))
        print('facade', f, 'inner', round(inner.area, 2), 'free', round(free.area, 2))
    print()
    for t, p in CORES_L:
        print(t, round(p.area, 2), [round(v, 2) for v in p.bounds])
