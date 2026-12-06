from base import *
print(OL.area, IN.area)
for co in cores: print(co.area)
print([ (round(x,2),round(y,2)) for x,y in IN.exterior.coords])
def A(u0,u1,v0=-9,v1=9): return round(IN.intersection(box(u0,v0,u1,v1)).area,1)
print(A(0,13.74),A(13.74,16.14),A(16.14,23.9),A(23.9,31.28),A(31.28,33.71),A(33.71,45))
