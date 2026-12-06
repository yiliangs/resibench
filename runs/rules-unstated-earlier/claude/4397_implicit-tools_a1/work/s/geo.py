import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.load(open('/home/agent/work/s/in.json'))
th=math.atan2(7.991100767509551+0.0015847, 52.14890475414189-2.6402558365170474)
c,s=math.cos(th),math.sin(th)
O=(-0.0015847139653081543, 2.6402558365170474)
def toL(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (x*c-y*s, x*s+y*c)
def toG(p):
    x,y=p
    return (x*c+y*s+O[0], -x*s+y*c+O[1])
def cpoly(cp):
    if isinstance(cp,dict): return cp['exterior'],cp['holes']
    return cp,[]
