import json,math,re
txt=open('prompt.md').read()
D=json.loads(re.search(r'```json\n(.*?)\n```',txt,re.S).group(1))
pts=D['outline']
s=0;w=0
for i in range(len(pts)):
    a=pts[i];b=pts[(i+1)%len(pts)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    if 45<ang<49: s+=ang*L;w+=L
A=s/w
print('angle',A)
c=math.cos(math.radians(A));sn=math.sin(math.radians(A))
def to_local(p): return (p[0]*c+p[1]*sn, -p[0]*sn+p[1]*c)
loc=[to_local(p) for p in pts]
for p,q in zip(pts,loc): print(p,'->',[round(q[0],2),round(q[1],2)])
for co in D['cores']:
    print(co['type'],[[round(v,2) for v in to_local(p)] for p in co['polygon']])
