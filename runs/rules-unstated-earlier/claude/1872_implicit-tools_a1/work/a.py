from inp import D
import math
from shapely.geometry import Polygon
O=D['outline']
ang=math.atan2(-31.64,28.11)
c,s=math.cos(ang),math.sin(ang)
def loc(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(ang))
print([loc(p) for p in O])
for k in D['cores']:
  print(k['type'],[loc(p) for p in k['polygon']])
