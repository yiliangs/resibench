import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate', outline.area)
th = math.atan2(-2.48, 7.87)
c, s = math.cos(th), math.sin(th)
def uv(p):
    x, y = p
    return (c*x + s*y, -s*x + c*y)
def xy(p):
    u, v = p
    return (c*u - s*v, s*u + c*v)
print('angle deg', math.degrees(th))
for p in data['outline']:
    print(p, [round(t,2) for t in uv(p)])
cores = []
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        p = Polygon(poly['exterior'], poly.get('holes', []))
    else:
        p = Polygon(poly)
    cores.append(p)
    print(core['type'], round(p.area,2), 'uv bounds', [round(t,2) for t in unary_union([Point(uv(q)) for q in p.exterior.coords]).bounds])
print('core total', sum(p.area for p in cores))
print('perimeter', outline.length)
