import sys; sys.path.insert(0,'/home/agent/work/tools')
from data import D
import math
from shapely.geometry import Polygon
O=D['outline']
# angle
a=math.atan2(7.45,9.67)
c,s=math.cos(a),math.sin(a)
def toL(p):
    x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(a))
for p in O: print(p, toL(p))
for co in D['cores']:
    print(co['type'],[toL(p) for p in co['polygon']])
