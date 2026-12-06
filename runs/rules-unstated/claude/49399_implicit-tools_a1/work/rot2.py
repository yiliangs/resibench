from inp import d
import math
o=d['outline']
num=0;den=0
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    L=math.hypot(b[0]-a[0],b[1]-a[1])
    ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    if 35<ang<37: num+=ang*L;den+=L
th=num/den;print(th)
t=math.radians(th)
def R(p): x,y=p; return (round(x*math.cos(t)+y*math.sin(t),2), round(-x*math.sin(t)+y*math.cos(t),2))
print([R(p) for p in o])
for c in d['cores']: print(c['type'],[R(p) for p in c['polygon']])
