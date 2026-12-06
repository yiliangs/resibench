import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import transform as shtransform

data = json.load(open('/home/agent/work/input.json'))
slope = 0.174
a = math.atan(slope)
ca, sa = math.cos(a), math.sin(a)
# rotate by +a so strip direction (1,-slope) -> horizontal; shift v so bottom ~0
V0 = 10.2
U0 = 1.8
def fwd(x, y):
    return (ca*x - sa*y + U0, sa*x + ca*y - V0)
def inv(u, v):
    u -= U0; v += V0
    return (ca*u + sa*v, -sa*u + ca*v)

outline = Polygon(data['outline'])
print('plate area', outline.area)
ouv = shtransform(lambda x, y: fwd(x, y), outline)
print('outline uv bounds', ouv.bounds)
print('outline uv vertices:')
print([[round(p[0],2), round(p[1],2)] for p in ouv.exterior.coords])
for i, c in enumerate(data['cores']):
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p['holes'])
    else:
        poly = Polygon(p)
    uv = shtransform(lambda x, y: fwd(x, y), poly)
    print(i, c['type'], 'bounds', [round(b,3) for b in uv.bounds], 'area', round(uv.area,2))
    print('   verts', [[round(q[0],2), round(q[1],2)] for q in uv.exterior.coords])
