from data import D
import math
from shapely.geometry import Polygon
ang=math.atan2(0-10.67,58.49-0)
print(math.degrees(ang))
c,s=math.cos(-ang),math.sin(-ang)
def R(p): return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
print([R(p) for p in D['outline']])
for k in D['cores']:
    print(k['type'],[R(p) for p in k['polygon']])
