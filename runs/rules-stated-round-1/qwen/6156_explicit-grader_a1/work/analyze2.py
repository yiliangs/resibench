import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

inp = json.loads(open('input.json').read())
theta = 6.9
c = math.cos(math.radians(-theta)); s = math.sin(math.radians(-theta))
def rot(p): return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)
def inv(p):
    cc = math.cos(math.radians(theta)); ss = math.sin(math.radians(theta))
    return (p[0]*cc - p[1]*ss, p[0]*ss + p[1]*cc)
ro = [rot(p) for p in inp['outline']]
P = Polygon(ro)
print("area", P.area)
cores = [Polygon([rot(p) for p in core['polygon']]) for core in inp['cores']]
for t,cp in zip([c['type'] for c in inp['cores']], cores):
    print(t, cp.bounds, cp.area)
interior = P.buffer(-0.3, join_style=2)
print("interior area", interior.area)
free = interior.difference(unary_union(cores))
print("free area", free.area)
# region slices
def slice_area(y0,y1,x0=None,x1=None):
    b = box(x0 if x0 is not None else -100, y0, x1 if x1 is not None else 100, y1)
    return free.intersection(b).area
print("top y32.9-40:", slice_area(32.9,40.1))
print("west of stair1 y30.05-32.9 x<9.6:", slice_area(30.05,32.9,None,9.6))
print("strip y29.84-30.05:", slice_area(29.84,30.05))
print("bottom y<10.95:", slice_area(-1,10.95))
print("bottom y<9.0:", slice_area(-1,9.0))
print("bottom y<9.6:", slice_area(-1,9.6))
print("middle y13.6-30.05:", slice_area(13.6,30.05))
print("middle y13.6-22:", slice_area(13.6,22))
print("middle y22-30.05:", slice_area(22,30.05))
print("middle y13.6-22.8:", slice_area(13.6,22.8))
print("middle y22.8-30.05:", slice_area(22.8,30.05))
# east corridor strip
print("corr x18.3-19.6 y20.9-30.05:", free.intersection(box(18.3,20.9,19.6,30.05)).area)
print("corr x19.6-20.9 y13.6-20.9:", free.intersection(box(19.6,13.6,20.9,20.9)).area)
# print west boundary x at various y
import numpy as np
for y in [0,2,5,8,10,11,13,14,16,18,20,21,23,24,26,28,29,30,31,33,35,38,40]:
    line = free.intersection(box(-100,y-0.01,100,y+0.01))
    if not line.is_empty:
        print("y",y,"x",round(line.bounds[0],2),round(line.bounds[2],2))
