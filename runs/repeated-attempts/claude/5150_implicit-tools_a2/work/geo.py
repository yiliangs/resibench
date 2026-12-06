import json, math
from shapely.geometry import Polygon
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
out=d['outline']
P=Polygon(out)
# dominant angle
import collections
for i in range(len(out)):
    a=out[i];b=out[(i+1)%len(out)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    ang=math.degrees(math.atan2(dy,dx))%90
    print(i,a,round(L,2),round(ang,2))
