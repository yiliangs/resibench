import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('plate area', outline.area)

# local frame: u across, v along building
ang = math.radians(10.0)
u = (math.cos(ang), math.sin(ang))
v = (-math.sin(ang), math.cos(ang))
def loc(p):
    return (p[0]*u[0]+p[1]*u[1], p[0]*v[0]+p[1]*v[1])
def glob(p):
    return (p[0]*u[0]+p[1]*v[0], p[0]*u[1]+p[1]*v[1])

lo = [loc(p) for p in inp['outline']]
xs = [p[0] for p in lo]; ys = [p[1] for p in lo]
print('local bbox s:', min(xs), max(xs), ' t:', min(ys), max(ys))
print('outline local:')
for p in lo:
    print('  %.2f %.2f' % p)
for c in inp['cores']:
    poly = c['polygon']
    lc = [loc(p) for p in poly]
    print(c['type'], ['%.2f,%.2f' % p for p in lc])
