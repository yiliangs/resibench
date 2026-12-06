import json,math
from shapely.geometry import Polygon
from shapely import affinity
d=json.load(open('inp.json'))
th=math.radians(9.8)
c,s=math.cos(th),math.sin(th)
def R(p): return (c*p[0]-s*p[1], s*p[0]+c*p[1])
def Ri(p): return (c*p[0]+s*p[1], -s*p[0]+c*p[1])
OL=Polygon([R(p) for p in d['outline']])
CORES=[(k['type'],Polygon([R(p) for p in k['polygon']])) for k in d['cores']]
