import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
import numpy as np
# find dominant angle
angs=[]
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    angs.append((L,math.degrees(math.atan2(dy,dx))%90))
angs.sort(reverse=True)
print(angs[:15])
th=math.radians(-42.5)
c,s=math.cos(th),math.sin(th)
def toL(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
def toG(q): return (q[0]*c-q[1]*s, q[0]*s+q[1]*c)
L=[toL(p) for p in O]
for p,q in zip(O,L): print(p, '%.2f %.2f'%q)
for co in d['cores']:
    e=co['polygon']['exterior']
    print(co['type'],[('%.2f'%toL(p)[0],'%.2f'%toL(p)[1]) for p in e])
    print(' hole',[('%.2f'%toL(p)[0],'%.2f'%toL(p)[1]) for p in co['polygon']['holes'][0]])
print(Polygon(L).area)
