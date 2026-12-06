from data import d
import math
o=d['outline']
s=0;w=0
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    if 58<ang<63: s+=ang*L;w+=L
A=s/w-90  # long axis angle
th=math.radians(-A)
c,sn=math.cos(th),math.sin(th)
def fwd(p): return (p[0]*c-p[1]*sn, p[0]*sn+p[1]*c)
def back(p): return (p[0]*c+p[1]*sn, -p[0]*sn+p[1]*c)
