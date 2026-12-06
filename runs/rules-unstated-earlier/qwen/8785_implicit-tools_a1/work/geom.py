import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
CORES = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    CORES.append((c['type'], poly))

if __name__ == '__main__':
    print('outline area', OUT.area, 'plate', data['plate_area'])
    print('bounds', OUT.bounds)
    for t, p in CORES:
        print(t, round(p.area, 2), p.bounds, 'valid', p.is_valid)
    free = OUT.difference(unary_union([p for _, p in CORES]))
    print('free area', free.area)
