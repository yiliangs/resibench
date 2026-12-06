import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.load(open('/home/agent/work/in.json'))
TH=10.25
c,s=math.cos(math.radians(TH)),math.sin(math.radians(TH))
def toL(p): x,y=p; return (c*x-s*y, s*x+c*y)
def toG(p): x,y=p; return (c*x+s*y, -s*x+c*y)
OUT=Polygon([toL(p) for p in d['outline']])
CORES=[(k['type'],Polygon([toL(p) for p in k['polygon']])) for k in d['cores']]
OX,OY=1.9,-10.36
def L(p): u,v=toL(p); return (u+OX,v+OY)
def G(p): x,y=p; return toG((x-OX,y-OY))
OUTL=Polygon([L(p) for p in d['outline']])
CORESL=[(k['type'],Polygon([L(p) for p in k['polygon']])) for k in d['cores']]
