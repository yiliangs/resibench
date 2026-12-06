from inp import *
import math
# axis along length
ang=math.atan2(20.66-6.64,9.21-0.0)
c,s=math.cos(ang),math.sin(ang)
O=(0.0,6.64)
def toL(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toG(p):
    u,v=p
    return (O[0]+u*c-v*s, O[1]+u*s+v*c)
print(math.degrees(ang))
for p in outline: print(toL(p))
for k in cores: print(k['type'],[toL(p) for p in k['polygon']])
