import json,math,re
import numpy as np
from shapely.geometry import Polygon
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}',txt)
D=json.loads(m.group(0))
O=D['outline']
# angles of edges weighted by length
import collections
h=collections.Counter()
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    if L>1: print(round(L,2), round(math.degrees(math.atan2(dy,dx))%90,2), a,b)
A=math.radians(37.5)
c,s=math.cos(A),math.sin(A)
def toL(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
def toW(p): return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
OL=[toL(p) for p in O]
xs=[p[0] for p in OL]; ys=[p[1] for p in OL]
print('bbox',min(xs),max(xs),min(ys),max(ys))
for p in OL: print('%.2f %.2f'%p)
for co in D['cores']:
    print(co['type'],[('%.2f'%toL(p)[0],'%.2f'%toL(p)[1]) for p in co['polygon']])
