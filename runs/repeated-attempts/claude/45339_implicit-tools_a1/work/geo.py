import json,math
from shapely.geometry import Polygon
d=json.load(open('in.json'))
th=math.radians(21.5)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toW(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
