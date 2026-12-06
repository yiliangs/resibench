import json, math
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))

# long-edge direction from outline edge [23.76,39.76]->[29.04,32.26]
dx, dy = 29.04-23.76, 32.26-39.76
L = math.hypot(dx, dy)
u = (dx/L, dy/L)          # along building, toward bottom-right
n = (-u[1], u[0])         # across, toward NE
print('u', u, 'n', n)

def fwd(p):
    return (u[0]*p[0]+u[1]*p[1], n[0]*p[0]+n[1]*p[1])
def inv(p):
    return (u[0]*p[0]+n[0]*p[1], u[1]*p[0]+n[1]*p[1])

out = Polygon([fwd(p) for p in data['outline']])
print('outline area', out.area, 'bounds (s,t)', out.bounds)
print('outline rotated vertices:')
for p in out.exterior.coords:
    print('  %.2f %.2f' % p)

for i, c in enumerate(data['cores']):
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [fwd(p) for p in poly['exterior']]
        holes = [[fwd(p) for p in h] for h in poly.get('holes', [])]
        g = Polygon(ext, holes)
    else:
        g = Polygon([fwd(p) for p in poly])
    print(i, c['type'], 'area %.2f' % g.area, 'bounds', tuple(round(v,2) for v in g.bounds))
