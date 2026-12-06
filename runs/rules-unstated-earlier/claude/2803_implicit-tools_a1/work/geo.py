import json, math, re
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}', txt)
D=json.loads(m.group(0))
A=math.radians(9.5)
c,s=math.cos(A),math.sin(A)
def tol(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tog(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
O=Polygon([tol(p) for p in D['outline']])
C=[Polygon([tol(p) for p in k['polygon']]).buffer(0) for k in D['cores']]
CU=unary_union(C)
CC=CU.buffer(0.1,join_style=2).buffer(-0.1,join_style=2)
