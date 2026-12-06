import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))

# rotation: building long axis direction
ang = math.atan2(12.13, 4.2)
C, S = math.cos(ang), math.sin(ang)
def to_uv(p):
    x, y = p
    return (C*x + S*y, -S*x + C*y)
def to_xy(p):
    u, v = p
    return (C*u - S*v, S*u + C*v)

out = Polygon([to_uv(p) for p in DATA['outline']])
print('plate area', out.area, 'perimeter', out.length)
print('bounds uv', out.bounds)
simp = out.simplify(0.25)
print('simplified outline uv:')
for p in simp.exterior.coords:
    print('  (%.2f, %.2f)' % p)
print('simplified area', simp.area)
for c in DATA['cores']:
    poly = Polygon([to_uv(p) for p in c['polygon']])
    print(c['type'], 'area %.2f' % poly.area, 'bounds', tuple(round(b,2) for b in poly.bounds))
    print('   coords:', [(round(a,2),round(b,2)) for a,b in poly.exterior.coords])
