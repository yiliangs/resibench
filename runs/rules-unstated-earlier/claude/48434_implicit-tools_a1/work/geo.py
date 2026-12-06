import json,math,re
txt=open('prompt.md').read()
m=re.search(r'```json\n(.*?)\n```',txt,re.S)
D=json.loads(m.group(1))
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
TH=math.radians(46.667837457907076)
def R(p):  # world->local
    t=-TH; return (p[0]*math.cos(t)-p[1]*math.sin(t), p[0]*math.sin(t)+p[1]*math.cos(t))
def RI(p): # local->world
    t=TH; return (p[0]*math.cos(t)-p[1]*math.sin(t), p[0]*math.sin(t)+p[1]*math.cos(t))
OUT=Polygon([R(p) for p in D['outline']])
CORES=[Polygon([R(p) for p in c['polygon']]) for c in D['cores']]
