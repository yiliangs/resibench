import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))

# rotation aligning the band axis (bottom edge direction) with +u
p0, p1 = (0.0, 14.21), (46.08, 0.0)
dx, dy = p1[0]-p0[0], p1[1]-p0[1]
L = math.hypot(dx, dy)
C, S = dx/L, dy/L   # u = C*x + S*y ; v = -S*x + C*y

def to_uv(p):
    x, y = p
    return (C*x + S*y, -S*x + C*y)

def to_xy(p):
    u, v = p
    return (C*u - S*v, S*u + C*v)

outline_uv = Polygon([to_uv(p) for p in DATA['outline']])
cores_uv = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [to_uv(p) for p in poly['exterior']]
        holes = [[to_uv(p) for p in h] for h in poly['holes']]
        cores_uv.append((c['type'], Polygon(ext, holes)))
    else:
        cores_uv.append((c['type'], Polygon([to_uv(p) for p in poly])))

if __name__ == '__main__':
    print('outline uv bounds', outline_uv.bounds, 'area', outline_uv.area)
    for t, g in cores_uv:
        print(t, [round(v,3) for v in g.bounds], 'area', round(g.area,2))
    # bottom / top edge v levels
    for p in DATA['outline']:
        u, v = to_uv(p)
        print([round(u,2), round(v,2)], p)
