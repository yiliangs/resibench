import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(DATA['outline'])
cores = []
for c in DATA['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))

# rotation: bottom edge slope from (1.0,0.17) to (23.34,1.1)
x0, y0 = 1.0, 0.17
theta = math.atan2(1.1 - 0.17, 23.34 - 1.0)
ct, st = math.cos(theta), math.sin(theta)

def to_uv(pt):
    dx, dy = pt[0] - x0, pt[1] - y0
    return (dx * ct + dy * st, -dx * st + dy * ct)

def to_xy(pt):
    u, v = pt
    return (x0 + u * ct - v * st, y0 + u * st + v * ct)

if __name__ == '__main__':
    print('theta deg', math.degrees(theta))
    ou = Polygon([to_uv(p) for p in DATA['outline']])
    print('outline uv bounds', [round(b,3) for b in ou.bounds])
    for t, poly in cores:
        pu = Polygon([to_uv(p) for p in poly.exterior.coords])
        print(t, 'uv bounds', [round(b,3) for b in pu.bounds], 'area', round(pu.area,2))
    print('plate area', outline.area)
    # print transformed outline vertices
    for p in DATA['outline']:
        u,v = to_uv(p)
        print(f'({u:.2f},{v:.2f})', end=' ')
    print()
