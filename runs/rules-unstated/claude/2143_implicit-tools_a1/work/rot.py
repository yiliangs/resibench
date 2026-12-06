from inp import D
import math
from shapely.geometry import Polygon
a=math.atan2(8.84,10.73)
c,s=math.cos(a),math.sin(a)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(a))
O=[toL(p) for p in D['outline']]
print(O)
for k in D['cores']:
    poly=k['polygon']
    print(k['type'],[toL(p) for p in poly])
