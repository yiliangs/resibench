from inp import D
import math,numpy as np
from shapely.geometry import Polygon
th=math.atan2(-2.08,12.96)
c,s=math.cos(th),math.sin(th)
def tf(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(th))
print([tf(p) for p in D['outline']])
for co in D['cores']: print(co['type'],[tf(p) for p in co['polygon']])
def tf3(p): x,y=p; return (round(x*c+y*s,3), round(-x*s+y*c,3))
for co in D['cores']:
    P=Polygon([tf3(p) for p in co['polygon']]); print(co['type'],[round(b,3) for b in P.bounds])
P=Polygon([tf3(p) for p in D['outline']]); print(P.area, P.bounds)
