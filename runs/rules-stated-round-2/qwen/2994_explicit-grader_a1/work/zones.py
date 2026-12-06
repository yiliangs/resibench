import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/input.json').read())
th = math.radians(25.0)
u = (math.cos(th), math.sin(th)); v = (-math.sin(th), math.cos(th))
def loc(p): return (p[0]*u[0]+p[1]*u[1], p[0]*v[0]+p[1]*v[1])
def glob(p): return (p[0]*u[0]-p[1]*v[1], p[0]*u[1]+p[1]*v[1])

O = Polygon([loc(p) for p in data['outline']])
cores = [Polygon([loc(p) for p in c['polygon']]) for c in data['cores']]
stair = cores[1]
print('stair bounds', stair.bounds, 'area', stair.area)
print('outline bounds', O.bounds)
for f in (0.2,0.3,0.4,0.45):
    inner = O.buffer(-f, join_style=2)
    avail = inner.difference(unary_union(cores))
    west = avail.intersection(box(-10,-10,15.04,20))
    east = avail.intersection(box(17.62,-10,50,20))
    print(f'facade {f}: inner {inner.area:.1f} avail {avail.area:.1f} west {west.area:.1f} east {east.area:.1f}')
# slivers around stair
inner = O.buffer(-0.3, join_style=2)
print('gap top stair:', 8.2-0.3-7.77, 'gap bottom:', -0.77-(-1.21+0.3))
for i,c in enumerate(cores):
    print(i, data['cores'][i]['type'], [tuple(round(v,2) for v in pt) for pt in c.bounds and [c.bounds[:2],c.bounds[2:]]], 'area', round(c.area,2))
