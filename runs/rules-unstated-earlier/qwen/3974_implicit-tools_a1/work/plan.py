import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

OUTLINE = [[4.69, 6.87], [4.28, 10.41], [5.12, 10.51], [4.98, 11.75], [4.25, 11.67], [1.31, 11.33], [1.29, 11.47], [0.45, 11.37], [0.4, 11.8], [0.0, 15.22], [0.87, 15.32], [0.87, 15.33], [0.83, 15.68], [0.84, 15.68], [0.78, 16.28], [0.24, 21.01], [0.25, 21.01], [0.21, 21.31], [3.87, 21.74], [3.88, 21.64], [4.84, 21.75], [5.56, 21.84], [6.81, 21.98], [12.08, 22.6], [12.1, 22.43], [12.11, 22.43], [13.17, 13.31], [13.38, 11.54], [17.01, 11.96], [17.01, 11.94], [17.02, 11.95], [18.22, 1.66], [18.2, 1.66], [18.24, 1.39], [6.32, 0.0], [6.28, 0.35], [6.3, 0.35], [5.53, 6.97]]
CORES = [
 {"type":"staircase","polygon":[[8.05,10.91],[7.91,12.15],[7.77,13.41],[12.73,13.99],[13.02,11.5],[12.99,11.49]]},
 {"type":"shaft","polygon":[[5.95,21.62],[6.02,20.99],[5.84,20.97],[5.77,21.59]]},
 {"type":"shaft","polygon":[[12.3,2.62],[12.4,2.63],[12.58,1.09],[12.48,1.08]]},
]
TH = math.radians(6.65)
O = (6.32, 0.0)
CU, SU = math.cos(TH), math.sin(TH)

def to_uv(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*CU + dy*SU, -dx*SU + dy*CU)

def to_xy(p):
    u, v = p
    return (round(O[0] + u*CU - v*SU, 2), round(O[1] + u*SU + v*CU, 2))

poly_uv = Polygon([to_uv(p) for p in OUTLINE])
print("plate area", poly_uv.area)
for c in CORES:
    print(c["type"], [tuple(round(x,2) for x in to_uv(p)) for p in c["polygon"]], "area", Polygon([to_uv(p) for p in c["polygon"]]).area)

# usable = outline minus facade band minus cores
facade = 0.3
inner = poly_uv.buffer(-facade, join_style=2)
core_union = unary_union([Polygon([to_uv(p) for p in c["polygon"]]) for c in CORES])
usable = inner.difference(core_union)
print("inner area", inner.area, "usable (minus cores)", usable.area)

# region tests
def area_of(u0,v0,u1,v1):
    return usable.intersection(box(u0,v0,u1,v1)).area

print("lower mass u0-12 v0-10.64:", area_of(-1,0,12,10.64))
print("wing u-5..8.35 v10.64..22:", area_of(-5,10.64,8.35,22.1))
print("wing minus stair:", area_of(-5,10.64,8.35,22.1))
print("lower west strip u<1.3:", area_of(-1,0,1.3,10.64))
print("lower u1.3-12 v0-9.44:", area_of(1.3,0,12,9.44))
print("lower u1.3-12 v9.44-10.64:", area_of(1.3,9.44,12,10.64))
print("corridor strip u2.98-7.99 v9.44-10.64:", area_of(2.98,9.44,7.99,10.64))
