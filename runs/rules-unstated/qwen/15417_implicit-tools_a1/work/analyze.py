import json
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate', outline.area)
fac = 0.3
inner = outline.buffer(-fac, join_style=2)
print('inner (after facade)', inner.area)
cores = [Polygon(c['polygon']) for c in data['cores']]
for c, cp in zip(data['cores'], cores):
    print(c['type'], cp.bounds, round(cp.area, 2))
core_u = unary_union(cores)
print('cores total', core_u.area)
free = inner.difference(core_u)
print('free interior', free.area)

# zone slices
for y0, y1 in [(0, 17.5), (17.5, 37.45), (37.45, 58)]:
    z = free.intersection(box(-1, y0, 20, y1))
    print(f'zone y{y0}-{y1}: free interior {z.area:.1f}')

# facade band area
band = outline.difference(inner)
print('facade band', band.area)
print('perimeter', outline.length)
