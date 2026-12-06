import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

# rotated frame: long axis of the slab
TH = math.atan(0.71)
C, S = math.cos(TH), math.sin(TH)

def uv(x, y):
    return (C*x + S*y, -S*x + C*y)

def xy(u, v):
    return (C*u - S*v, S*u + C*v)

def poly_uv(poly):
    return [uv(x, y) for x, y in poly.exterior.coords]

if __name__ == '__main__':
    print('plate area', OUTLINE.area)
    print('outline uv:')
    for x, y in DATA['outline']:
        u, v = uv(x, y)
        print(f'  ({x:6.2f},{y:6.2f}) -> ({u:6.2f},{v:6.2f})')
    for c, cp in zip(DATA['cores'], CORES):
        print(c['type'], 'area', round(cp.area, 2))
        print('  uv:', [(round(a,2), round(b,2)) for a, b in poly_uv(cp)])
    print('cores total', sum(c.area for c in CORES))
    print('perimeter', OUTLINE.length)
