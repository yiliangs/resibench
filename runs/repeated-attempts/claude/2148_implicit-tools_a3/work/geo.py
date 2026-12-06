import json, math
from shapely.geometry import Polygon
d=json.load(open('input.json'))
A=math.atan2(8.72,10.4)
c,s=math.cos(A),math.sin(A)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toW(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
