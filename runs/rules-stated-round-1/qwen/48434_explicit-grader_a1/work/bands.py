from geom import OUT, CORE_UNION, CORES
from shapely.geometry import box
minx,miny,maxx,maxy = OUT.bounds
def area_between(vlo, vhi, subtract_cores=True):
    r = OUT.intersection(box(minx-1, vlo, maxx+1, vhi))
    if subtract_cores:
        r = r.difference(CORE_UNION)
    return r.area
# cumulative from top
import numpy as np
print('total', OUT.area)
for v in [21.2,20.1,17.6,13.5,10.9,10.81,8.2,6.0,2.7,1.9,-0.16,-2.56,-6.9,-9.1,-9.5,-11.73,-13.5,-18.25,-20.9,-21.93]:
    print(f'area above v={v}: {area_between(v, maxy+1):.1f}')
print('--- candidate unit regions ---')
print('unit0 v>10.9:', area_between(10.9, maxy+1))
print('unit1 -1.5<v<10.9:', area_between(-1.5, 10.9))
print('unit2 -9.1<v<-1.5:', area_between(-9.1, -1.5))
print('unit3 v<-9.1:', area_between(miny-1, -9.1))
