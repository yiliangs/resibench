import json, math
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
out = Polygon(d['outline'])
th = math.radians(6.9)
c, s = math.cos(th), math.sin(th)
def rot(p):
    x, y = p
    return (x * c + y * s, -x * s + y * c)
R = Polygon([rot(p) for p in d['outline']])
print('perimeter', round(R.length, 2))
for f in [0.2, 0.25, 0.3, 0.35]:
    inner = out.buffer(-f)
    print('facade', f, 'band area', round(out.area - inner.area, 2), 'inner area', round(inner.area, 2))
cores = unary_union([Polygon(k['polygon']) for k in d['cores']])
print('cores area', round(cores.area, 2))
print('inner minus cores', round(out.buffer(-0.3).difference(cores).area, 2))

def slice_area(v0, v1):
    return R.intersection(box(-10, v0, 40, v1)).area

vs = [-1.32, 0.51, 1.55, 10.33, 10.4, 12.74, 12.86, 15.55, 19.81, 20.14, 23.33, 28.52, 29.63, 29.68, 32.05, 32.19, 34.86, 39.45]
for a, b in zip(vs, vs[1:]):
    print(f'v {a:6.2f}..{b:6.2f}  area {slice_area(a,b):7.2f}')
print('total below 10.4', round(slice_area(-2, 10.4), 2))
print('total 10.4..20.14', round(slice_area(10.4, 20.14), 2))
print('total 20.14..29.68', round(slice_area(20.14, 29.68), 2))
print('total above 32.05', round(slice_area(32.05, 40), 2))
print('total above 20.14', round(slice_area(20.14, 40), 2))
print('total below 20.14', round(slice_area(-2, 20.14), 2))
