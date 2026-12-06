import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
PHI = math.radians(43.35)
C, S = math.cos(PHI), math.sin(PHI)
OX, OY = 21.15, 17.59

def to_d(p):
    x, y = p
    return (x*C - y*S + OX, x*S + y*C - OY)

def to_xy(p):
    X, Y = p
    u, v = X - OX, Y + OY
    return (u*C + v*S, -u*S + v*C)

outline = Polygon([to_d(p) for p in data['outline']])
cores = [Polygon([to_d(p) for p in c['polygon']]) for c in data['cores']]
core_u = unary_union(cores)
facade = outline.difference(outline.buffer(-0.3))
inner = outline.buffer(-0.3).difference(core_u)
print('inner usable area', round(inner.area,2))

def area(poly):
    return round(inner.intersection(poly).area, 2)

# stair1 cluster X 10.34..12.98 ; stair2 cluster X 30.26..32.88
print('west of X=9.0, Y>5.3:', area(box(-1,5.3,9.0,16)))
print('west of X=10.34, Y<5.3:', area(box(-1,-1,10.34,5.3)))
print('X 9..10.34, Y>10.6:', area(box(9.0,10.6,10.34,16)))
print('X 10.34..13, Y<5.3:', area(box(10.34,-1,13.0,5.3)))
for xs in [21.5, 22.0, 22.25, 22.5]:
    print('mid-west X 13..%.2f Y>5.3:'%xs, area(box(13.0,5.3,xs,16)),
          ' mid-east X %.2f..30.26 Y>3.25:'%xs, area(box(xs,3.25,30.26,16)),
          ' mid-east Y<3.25:', area(box(xs,-1,30.26,3.25)))
print('east X>34.2 Y>3.25:', area(box(34.2,3.25,44,16)))
print('east X 32.88..34.2 Y<3.25:', area(box(32.88,-1,34.2,3.25)))
print('east X>34.2 Y<3.25:', area(box(34.2,-1,44,3.25)))
print('landing1 zone:', area(box(9.0,5.3,13.0,8.55)) + area(box(9.0,8.55,10.34,10.6)))
print('landing2 zone:', area(box(30.26,3.25,34.2,7.03)) + area(box(32.88,7.03,34.2,10.6)))
# south facade profile samples
for X in [0.5,1.5,2.5,4,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,36,38,40,42]:
    col = outline.intersection(box(X-0.01,-1,X+0.01,16))
    print('X=%s Yspan'%X, [round(b,2) for b in col.bounds])
