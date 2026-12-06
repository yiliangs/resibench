import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)

# dominant long direction from edge (9.44,8.5)->(15.26,0)
dx, dy = 15.26-9.44, 0-8.5
L = math.hypot(dx, dy)
d = (dx/L, dy/L)   # along bar, towards SE
e = (-d[1], d[0])  # across bar, towards NE
print('d', d, 'e', e)

def uv(p):
    return (round(e[0]*p[0]+e[1]*p[1], 3), round(d[0]*p[0]+d[1]*p[1], 3))

print('outline uv:')
for p in data['outline']:
    print(p, uv(p))

def core_poly(c):
    pg = c['polygon']
    if isinstance(pg, dict):
        return Polygon(pg['exterior'], pg['holes'])
    return Polygon(pg)

cores = [core_poly(c) for c in data['cores']]
for c, pg in zip(data['cores'], cores):
    print(c['type'], 'area', pg.area)
    ext = c['polygon']['exterior'] if isinstance(c['polygon'], dict) else c['polygon']
    print('  ext uv:', [uv(p) for p in ext])

print('core union area', unary_union(cores).area)
print('plate minus cores', outline.area - unary_union(cores).area)

# facade band 0.3 inside
inner = outline.buffer(-0.3, join_style=2)
print('inner area (facade 0.3)', inner.area)
print('inner minus cores', inner.difference(unary_union(cores)).area)
