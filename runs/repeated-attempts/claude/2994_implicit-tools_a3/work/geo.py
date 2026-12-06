import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.radians(25.0)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toW(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
O=Polygon(d['outline'])
