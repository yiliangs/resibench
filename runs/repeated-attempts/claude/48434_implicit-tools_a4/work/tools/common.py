import json,math,re
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
txt=open('/home/agent/work/prompt.md').read()
D=json.loads(re.search(r'```json\n(.*?)\n```',txt,re.S).group(1))
A=46.667837457907076
c=math.cos(math.radians(A));s=math.sin(math.radians(A))
OX,OY=17.58,-21.94
def L(p):
    u=p[0]*c+p[1]*s; v=-p[0]*s+p[1]*c
    return (u-OX, v-OY)
def G(p):
    u=p[0]+OX; v=p[1]+OY
    return (round(u*c-v*s,2), round(u*s+v*c,2))
OUT=Polygon([L(p) for p in D['outline']])
CORES=[(co['type'],Polygon([L(p) for p in co['polygon']])) for co in D['cores']]
