import json, math
from shapely.geometry import Polygon

ANG = math.radians(36.0)
C, S = math.cos(ANG), math.sin(ANG)

def to_uv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_xy(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

data = json.loads(open('input.json').read())
ol = [to_uv(p) for p in data['outline']]
print('outline uv:')
for p in ol:
    print(round(p[0],2), round(p[1],2))
poly = Polygon(ol)
print('bounds', [round(b,2) for b in poly.bounds])
for c in data['cores']:
    cp = [to_uv(p) for p in c['polygon']]
    print(c['type'], [(round(a,2), round(b,2)) for a,b in cp], 'area', round(Polygon(cp).area,2))
