import json,math,re
from shapely.geometry import Polygon
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}',txt)
d=json.loads(m.group(0))
json.dump(d,open('tools/input.json','w'))
P=Polygon(d['outline'])
print(P.area)
# find dominant angle
import collections
pts=d['outline']
best=collections.Counter()
for i in range(len(pts)):
    a=pts[i];b=pts[(i+1)%len(pts)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    ang=round(math.degrees(math.atan2(dy,dx))%90,0)
    best[ang]+=L
print(best.most_common(5))
