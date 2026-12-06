import json,math
P=json.load(open('in.json'))
o=P['outline']
n=len(o); s=0;w=0
for i in range(n):
    a=o[i];b=o[(i+1)%n]
    L=math.hypot(b[0]-a[0],b[1]-a[1]); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    if abs(ang-81)<2: s+=ang*L; w+=L
A=s/w; print('ang',A)
t=math.radians(90-A)  # rotate CCW by t
c,sn=math.cos(t),math.sin(t)
def L(p): return (round(c*p[0]-sn*p[1],2), round(sn*p[0]+c*p[1],2))
print('outline'); 
for p in o: print(L(p))
for k in P['cores']:
    pg=k['polygon']
    ex=pg['exterior'] if isinstance(pg,dict) else pg
    print(k['type'],[L(p) for p in ex])
