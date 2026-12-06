import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.atan2(5.51,31.5-4.93)
c,s=math.cos(th),math.sin(th)
O=(4.93,0.0)
def toL(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(c*x+s*y,2),round(-s*x+c*y,2))
def toG(p): x,y=p; return (round(c*x-s*y+O[0],2),round(s*x+c*y+O[1],2))
