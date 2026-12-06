import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
th = math.atan2(-2.48, 7.87)
c, s = math.cos(th), math.sin(th)
def uv(p):
    x, y = p; return (c*x + s*y, -s*x + c*y)
def xy(p):
    u, v = p; return (c*u - s*v, s*u + c*v)

# work in uv: transform outline and cores
out_uv = Polygon([uv(p) for p in data['outline']])
cores_uv = []
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        p = Polygon([uv(q) for q in poly['exterior']], [[uv(q) for q in h] for h in poly.get('holes', [])])
    else:
        p = Polygon([uv(q) for q in poly])
    cores_uv.append(p)
cores_u = unary_union(cores_uv)

facade = 0.3
inner = out_uv.buffer(-facade, join_style=2)
print('inner area', inner.area)

def region(u0, v0, u1, v1):
    return box(u0, v0, u1, v1).intersection(inner).difference(cores_u)

# gross unit regions (approx, before internal walls)
unit1 = region(-4, 5, 6.9, 21).union(region(6.9, 13.82, 8.66, 21))
hall = box(7.04, 10.7, 14.18, 12.22).union(box(14.18, 12.22, 15.5, 13.8))
hall = hall.intersection(inner).difference(cores_u)
unit0 = box(7.04, 5, 18.3, 10.7).union(box(14.18, 10.7, 18.3, 12.22))
unit0 = unit0.intersection(inner).difference(cores_u)
unit2 = box(11.5, 13.8, 24, 21).union(box(15.5, 12.22, 24, 13.8)).union(box(18.3, 5, 24, 12.22))
unit2 = unit2.intersection(inner).difference(cores_u)
for name, r in [('unit1', unit1), ('hall', hall), ('unit0', unit0), ('unit2', unit2)]:
    print(name, round(r.area, 2))
print('sum', round(unit1.area+hall.area+unit0.area+unit2.area+cores_u.intersection(out_uv).area, 2))
