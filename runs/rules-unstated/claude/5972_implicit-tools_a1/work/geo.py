import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.radians(7.88)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toG(p): x,y=p; return (x*c-y*s, x*s+y*c)
