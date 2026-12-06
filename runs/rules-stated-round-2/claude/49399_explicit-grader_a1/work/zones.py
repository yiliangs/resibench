from base import *
from shapely.geometry import box
F=0.4
inner=OUT.buffer(-F, join_style=2)
cores=unary_union(CORES)
print(inner.exterior.coords[:])
Z={'A':box(0,0,5.71,18),'C':box(5.91,0,10.1,7.31),'B':box(5.91,11.7,10.1,18),'D':box(10.3,10.2,19.86,18),
   'E':box(10.3,0,19.86,8.2),'G':box(20.06,0,24.58,5.9),'Hs':box(24.78,0,30.5,6.94),'Hn':box(24.37,7.14,30.5,18),'F':box(20.06,11.67,24.17,18),
   'corr':box(10.1,8.4,20.06,10.0),'lobW':box(5.91,7.51,8.67,10.14),'lobE':box(20.06,6.1,24.17,8.94)}
for k,b in Z.items():
    g=inner.intersection(b).difference(cores)
    print(k, round(g.area,2))
