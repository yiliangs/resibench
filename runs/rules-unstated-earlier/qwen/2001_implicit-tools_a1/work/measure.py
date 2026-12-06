from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import OUT, CORES, to_st, to_xy, interior

def st_poly(P):
    return Polygon([to_st(x,y) for x,y in P.exterior.coords])

I = st_poly(interior(0.2))
cores_st = [st_poly(c) for c in CORES]
coreU = unary_union(cores_st)
free = I.difference(coreU)
print("interior st area", round(I.area,2), "free", round(free.area,2))

def area(s0,s1,t0,t1, subtract_cores=True):
    b = box(s0,t0,s1,t1)
    g = I.intersection(b)
    if subtract_cores:
        g = g.difference(coreU)
    return round(g.area,2)

print("south t<12.9 full:", area(1,16,1,12.9))
print("south t<12.0 full:", area(1,16,1,12.0))
print("south t<11.5 full:", area(1,16,1,11.5))
print("mid 12.9-18.7 full:", area(1,16,12.9,18.7))
print("north t>18.7 full:", area(1,16,18.7,29))
print("north t>18.2 full:", area(1,16,18.2,29))
print("west strip s<6.81 t12.9-26.7:", area(1,6.81,12.9,29))
print("west strip s<6.0 t12.9-26.7:", area(1,6.0,12.9,29))
print("east strip s>6.81 t12.9-26.7:", area(6.81,16,12.9,29))
print("east strip s>6.0 t12.9-26.7:", area(6.0,16,12.9,29))
print("NW s<6.81 t18.7-26.7:", area(1,6.81,18.7,29))
print("NE s>6.81 t18.7-26.7:", area(6.81,16,18.7,29))
print("mid-west s<6.81 12.9-18.7:", area(1,6.81,12.9,18.7))
print("mid-east s>6.81 12.9-18.7:", area(6.81,16,12.9,18.7))
# bulges approx
print("west bulge1 s<1.85 t12.9-16.7:", area(-2,1.85,12.9,16.7,False))
print("west bulge2 s<1.88 t21.7-25.4:", area(-2,1.88,21.7,25.4,False))
print("east bulge1 s>13.9 t11-13.6:", area(13.9,17,11,13.6,False))
print("east bulge2 s>13.9 t16-19.8:", area(13.9,17,16,19.8,False))
