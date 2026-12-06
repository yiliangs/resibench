import json,math
from shapely.geometry import Polygon
D=json.load(open('/home/agent/work/s/in.json'))
th=math.radians(58.9)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (x*c+y*s, -x*s+y*c)
def toW(p): u,v=p; return (u*c-v*s, u*s+v*c)
O=Polygon(D['outline'])
OL=Polygon([toL(p) for p in D['outline']])
