import json,math
d=json.load(open('input.json'))
o=d['outline']
s=0;w=0
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    L=math.dist(a,b); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    if 44<ang<50: s+=ang*L;w+=L
th=s/w; print('theta',th)
T=math.radians(th)
def fw(p): # world->local
    x,y=p; return (round(x*math.cos(T)+y*math.sin(T),2), round(-x*math.sin(T)+y*math.cos(T),2))
print([fw(p) for p in o])
for c in d['cores']:
    print(c['type'],[fw(p) for p in c['polygon']])
