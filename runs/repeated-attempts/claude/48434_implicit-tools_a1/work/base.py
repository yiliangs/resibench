import json,math
from shapely.geometry import Polygon, box
d=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
th=math.radians(43.3)
c,s=math.cos(th),math.sin(th)
MX,MY=-21.130002436270974,17.579060871896903
def L(p):
    return (c*p[0]-s*p[1]-MX, s*p[0]+c*p[1]-MY)
def G(q):
    x,y=q[0]+MX,q[1]+MY
    return (c*x+s*y, -s*x+c*y)
OUT=Polygon([L(p) for p in d['outline']])
CORES=[(co['type'],Polygon([L(p) for p in co['polygon']])) for co in d['cores']]
