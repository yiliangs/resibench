import json, math
import numpy as np
from shapely.geometry import Polygon
d=json.load(open('/home/agent/work/tools/input.json'))
A=math.atan2(3.62,6.69)
c,s=math.cos(A),math.sin(A)
O=(16.98,0.0)
def to_local(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(c*x+s*y,3), round(-s*x+c*y,3))
def to_world(p):
    u,v=p
    return (round(c*u-s*v+O[0],2), round(s*u+c*v+O[1],2))
def poly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
