import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUT = DATA['outline']
P = Polygon(OUT)

# local frame: origin at (3.47,0), u along long edge to (20.46,3.92)
O = (3.47, 0.0)
dx, dy = 20.46 - 3.47, 3.92 - 0.0
L = math.hypot(dx, dy)
u = (dx / L, dy / L)
v = (-u[1], u[0])

def to_local(p):
    x, y = p[0] - O[0], p[1] - O[1]
    return (x * u[0] + y * u[1], x * v[0] + y * v[1])

def to_global(p):
    s, t = p
    return (O[0] + s * u[0] + t * v[0], O[1] + s * u[1] + t * v[1])

Pl = Polygon([to_local(p) for p in OUT])
print('plate area', P.area, 'local bbox', Pl.bounds)
for c in DATA['cores']:
    poly = c['polygon']
    ext = poly['exterior'] if isinstance(poly, dict) else poly
    cl = Polygon([to_local(p) for p in ext])
    print(c['type'], 'local bbox', [round(z, 3) for z in cl.bounds], 'area', round(cl.area, 2))
