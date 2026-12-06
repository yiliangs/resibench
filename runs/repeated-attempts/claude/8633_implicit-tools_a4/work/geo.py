import json,math,re
txt=open('prompt.md').read()
m=re.search(r'```json\n(.*?)\n```',txt,re.S)
D=json.loads(m.group(1))
ang=math.atan2(10.67,58.49)  # rotate ccw by this
c,s=math.cos(ang),math.sin(ang)
def R(p): x,y=p; return (c*x-s*y, s*x+c*y)
def Ri(p): x,y=p; return (c*x+s*y, -s*x+c*y)
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
OUT=Polygon([R(p) for p in D['outline']])
CORES=[(co['type'],Polygon([R(p) for p in co['polygon']])) for co in D['cores']]
