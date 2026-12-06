import json,math
d=json.load(open('tools/input.json'))
pts=d['outline']
# weighted angle
s=0;w=0
for i in range(len(pts)):
    a=pts[i];b=pts[(i+1)%len(pts)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    if 44<ang<49: s+=ang*L;w+=L
A=s/w
print('angle',A)
