import math
from inp import D
th=math.atan2(-2.08,12.96)  # angle of short edge
c,s=math.cos(th),math.sin(th)
O=(0.96,2.08)
def to_local(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(x*c+y*s,3), round(-x*s+y*c,3))
def to_world(p):
    u,v=p
    return (round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2))
