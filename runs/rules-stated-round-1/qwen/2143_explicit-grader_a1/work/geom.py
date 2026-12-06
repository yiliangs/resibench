import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

INPUT = json.loads(open('/home/agent/work/input.json').read())

# rotation: across-direction n from end edge (0.01,26.03)->(10.69,34.83)
ox, oy = 0.01, 26.03
nx, ny = 10.69-0.01, 34.83-26.03
L = math.hypot(nx, ny); nx, ny = nx/L, ny/L
dx, dy = ny, -nx   # along slab, down-right

def to_uv(p):
    x, y = p[0]-ox, p[1]-oy
    return (x*dx + y*dy, x*nx + y*ny)

def to_xy(p):
    u, v = p
    return (ox + u*dx + v*nx, oy + u*dy + v*ny)

outline_uv = [to_uv(p) for p in INPUT['outline']]
cores_uv = []
for c in INPUT['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [to_uv(p) for p in poly['exterior']]
        holes = [[to_uv(p) for p in h] for h in poly.get('holes', [])]
    else:
        ext = [to_uv(p) for p in poly]; holes = []
    cores_uv.append((c['type'], Polygon(ext, holes)))

if __name__ == '__main__':
    us = [p[0] for p in outline_uv]; vs = [p[1] for p in outline_uv]
    print('outline u range', min(us), max(us), 'v range', min(vs), max(vs))
    print('angle deg', math.degrees(math.atan2(dy, dx)))
    for i, (t, p) in enumerate(cores_uv):
        b = p.bounds
        print(i, t, 'u[%.3f,%.3f] v[%.3f,%.3f] area %.2f' % (b[0], b[2], b[1], b[3], p.area))
    # left facade profile: print outline vertices sorted by u with v<1
    pts = sorted(set((round(u,2), round(v,2)) for u,v in outline_uv))
    print('left-side vertices (v<1):')
    for u,v in pts:
        if v < 1: print('  u=%.2f v=%.2f' % (u,v))
    print('right-side vertices (v>12):')
    for u,v in pts:
        if v > 12: print('  u=%.2f v=%.2f' % (u,v))
