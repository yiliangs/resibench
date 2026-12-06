import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
print('outline area', out.area, 'declared', data['plate_area'])
print('bounds', out.bounds)

cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    cores.append((c['type'], poly))
    print(c['type'], round(poly.area,2), poly.bounds, 'valid', poly.is_valid)

cu = unary_union([p for _,p in cores])
print('core union area', cu.area)
free = out.difference(cu)
print('free area', free.area)
print('free parts', free.geom_type)
if free.geom_type=='MultiPolygon':
    for g in free.geoms:
        print('  part', round(g.area,2), g.bounds)
