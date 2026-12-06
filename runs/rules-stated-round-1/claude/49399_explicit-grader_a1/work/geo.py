import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
import numpy as np
# main direction
L={}
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    L[round(ang)]=L.get(round(ang),0)+l
print(sorted(L.items(),key=lambda x:-x[1])[:6])
s=0;w=0
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    if abs(ang-36)<2: s+=ang*l;w+=l
th=s/w;print('theta',th)
t=math.radians(th);c,sn=math.cos(t),math.sin(t)
def rot(p): return (round(p[0]*c+p[1]*sn,2), round(-p[0]*sn+p[1]*c,2))
print('outline',[rot(p) for p in O])
for k in d['cores']: print(k['type'],[rot(p) for p in k['polygon']])
X0,Y0=7.85,-7.09
def loc(p):
    r=(p[0]*c+p[1]*sn,-p[0]*sn+p[1]*c); return (round(r[0]-X0,2),round(r[1]-Y0,2))
def glob(q):
    x=q[0]+X0;y=q[1]+Y0; return [round(x*c-y*sn,2), round(x*sn+y*c,2)]
if __name__=='__main__':
    print('outline',[loc(p) for p in O])
    for k in d['cores']: print(k['type'],[loc(p) for p in k['polygon']])
