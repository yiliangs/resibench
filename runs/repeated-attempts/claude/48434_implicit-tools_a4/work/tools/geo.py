import json,math,re
txt=open('prompt.md').read()
m=re.search(r'```json\n(.*?)\n```',txt,re.S)
D=json.loads(m.group(1))
from shapely.geometry import Polygon
O=Polygon(D['outline'])
print(O.area)
# edge angles
pts=D['outline']
import collections
h=collections.Counter()
for i in range(len(pts)):
    a=pts[i];b=pts[(i+1)%len(pts)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    h[round(ang)]+=L
print(h.most_common(5))
