import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)
cores = [Polygon(c['polygon']) for c in data['cores']]
for c in cores:
    print('core', c.bounds, c.area)

facade = 0.3
# facade band: outline minus eroded outline (approx by buffer)
inner = outline.buffer(-facade, join_style=2)
band = outline.difference(inner)
print('facade band area', band.area)
usable = inner.difference(unary_union(cores))
print('usable (inside facade, minus cores)', usable.area)

# zone areas for candidate horizontal splits
def zone_area(y0, y1):
    z = usable.intersection(box(-1, y0, 20, y1))
    return z.area

for (a,b) in [(0,16.8),(16.8,38.9),(38.9,58)]:
    print('zone', a, b, round(zone_area(a,b),2))
