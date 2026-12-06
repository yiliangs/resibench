import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

INPUT = json.load(open('/home/agent/work/input.json'))

# rotated frame: undo the ~-6 deg tilt of the core grid
TAN = 0.105
ALPHA = math.atan(TAN)
CA, SA = math.cos(ALPHA), math.sin(ALPHA)

def to_uv(p):
    x, y = p
    return (CA*x - SA*y, SA*x + CA*y)

def to_xy(p):
    u, v = p
    return (CA*u + SA*v, -SA*u + CA*v)

def poly_uv(coords):
    return Polygon([to_uv(p) for p in coords])

OUTLINE = poly_uv(INPUT['outline'])
CORES = []
for c in INPUT['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon([to_uv(q) for q in p['exterior']],
                       [[to_uv(q) for q in h] for h in p.get('holes', [])])
    else:
        poly = poly_uv(p)
    CORES.append((c['type'], poly))

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

if __name__ == '__main__':
    print('outline area', OUTLINE.area)
    print('outline uv bounds', OUTLINE.bounds)
    for t, c in CORES:
        print(t, [round(v,2) for v in c.bounds], 'area', round(c.area,2))
    # free plate
    free = OUTLINE
    for t, c in CORES:
        free = free.difference(c)
    print('free area', round(free.area,2))
    # zone slices
    for v0, v1 in [(0,11.2),(11.2,12.6),(12.6,16.0),(16.0,17.2),(17.2,30)]:
        z = free.intersection(box(-5, v0, 20, v1))
        print(f'v {v0}-{v1}: {z.area:.2f}')
    for u0, u1 in [(-2,5.7),(5.7,6.9),(6.9,8.6),(8.6,14.5),(14.5,17)]:
        z = free.intersection(box(u0, -2, u1, 30))
        print(f'u {u0}-{u1}: {z.area:.2f}')
