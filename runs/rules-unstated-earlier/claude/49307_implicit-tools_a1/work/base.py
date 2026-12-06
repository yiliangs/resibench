import json,math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
d=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
th=math.radians(-42.5); c,s=math.cos(th),math.sin(th)
U0,V0=-19.1,20.84
def toL(p): return (p[0]*c+p[1]*s-U0, -p[0]*s+p[1]*c-V0)
def toG(q):
    u,v=q[0]+U0,q[1]+V0
    return (round(u*c-v*s,2), round(u*s+v*c,2))
OL=Polygon([toL(p) for p in O])
cores=[Polygon([toL(p) for p in co['polygon']['exterior']]) for co in d['cores']]
