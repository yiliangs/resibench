import json, math
from shapely.geometry import Polygon
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ox,oy=3.31,0.0
th=math.atan2(1.44,15.49-3.31)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p[0]-ox,p[1]-oy; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toG(p): u,v=p; return (round(ox+u*c-v*s,2), round(oy+u*s+v*c,2))
