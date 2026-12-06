import json, math
from shapely.geometry import Polygon
data = json.loads(open('/home/agent/work/dev/input.json').read())
a = math.radians(-17.5)
c,s = math.cos(a), math.sin(a)
def to_st(p):
    x,y=p
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
def to_xy(p):
    u,v=p
    return (round(u*c-v*s,2), round(u*s+v*c,2))
print("outline in rotated frame (s along -17.5deg, t along 72.5deg):")
for p in data['outline']:
    print(p, to_st(p))
print("cores:")
for core in data['cores']:
    print(core['type'], [to_st(p) for p in core['polygon']])
