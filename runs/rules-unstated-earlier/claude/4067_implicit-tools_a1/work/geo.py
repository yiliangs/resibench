import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(2.14,4.15)
c,s=math.cos(ang),math.sin(ang)
def tol(p): x,y=p; return (x*c+y*s, -x*s+y*c)
def tog(p): x,y=p; return (x*c-y*s, x*s+y*c)
O=[tol(p) for p in d['outline']]
cores=[(k['type'],[tol(p) for p in k['polygon']]) for k in d['cores']]
