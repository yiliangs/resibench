import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, 'given', data['plate_area'])
print('bounds', outline.bounds)
print('perimeter', outline.length)
print('valid', outline.is_valid)

cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p.get('holes', []))
    else:
        poly = Polygon(p)
    cores.append(poly)
    print(c['type'], poly.area, poly.bounds)
core_union = unary_union(cores)
print('core total', core_union.area)

facade = 0.3
inner = outline.buffer(-facade, join_style=2)
print('facade band area', outline.area - inner.area)
print('inner minus cores', inner.difference(core_union).area)

# candidate region areas
regions = {
 'west(x0-8.2)': box(0, 8.9, 8.2, 21.64),
 'mid(x8.2-17.75,y10.05-21.64)': box(8.2, 10.05, 17.75, 21.64),
 'nw(x9.88-19.87,y21.64-29.06)': box(9.88, 21.64, 19.87, 29.06),
 'tower': Polygon([(10.34,28.73),(16.19,28.73),(16.19,33.57),(20.98,33.57),(20.98,29.06),(19.87,29.06),(19.87,28.73),(10.34,28.73)]),
 'south(x16.23-28.9,y0-14.46)': box(16.23, 0, 28.9, 14.46),
 'east(x22.55-36.99,y14.06-26.15)': box(22.55, 14.06, 36.99, 26.15),
}
for k, r in regions.items():
    print(k, r.intersection(outline).area)
