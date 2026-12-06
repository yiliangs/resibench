import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split, polygonize
from shapely import affinity

INP = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUT = INP['outline']
CORES = INP['cores']
PLATE = Polygon(OUT)

A = (4.68, 0.0)
ang = math.atan2(5.87 - 0.0, 19.95 - 4.68)
ca, sa = math.cos(ang), math.sin(ang)

def to_st(p):
    x, y = p[0] - A[0], p[1] - A[1]
    return (round(x * ca + y * sa, 3), round(-x * sa + y * ca, 3))

def to_xy(p):
    s, t = p
    return (round(A[0] + s * ca - t * sa, 2), round(A[1] + s * sa + t * ca, 2))

if __name__ == '__main__':
    print('angle deg', round(math.degrees(ang), 3), 'plate area', round(PLATE.area, 2))
    print('outline in (s,t):')
    for p in OUT:
        print('  ', p, to_st(p))
    for c in CORES:
        print('core', c['type'], [to_st(p) for p in c['polygon']], 'area', round(Polygon(c['polygon']).area, 2))
