import json,re,math
from shapely.geometry import Polygon
txt=open('prompt.md').read()
m=re.search(r'```json\n(.*?)\n```',txt,re.S)
d=json.loads(m.group(1))
O=Polygon(d['outline'])
print(O.area, O.is_valid)
pts=d['outline']
n=len(pts)
for i in range(n):
    a=pts[i];b=pts[(i+1)%n]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    if L>1: print(i,a,b,round(L,2),round(math.degrees(math.atan2(dy,dx))%180,1))
for c in d['cores']: print(c['type'],Polygon(c['polygon']).area)
