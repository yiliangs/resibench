import json, math
from shapely.geometry import Polygon
from shapely import affinity
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
out=D['outline']
import math
# edge angles
for i in range(len(out)):
    a=out[i];b=out[(i+1)%len(out)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    if L>1: print(i,a,b,round(L,2),round(math.degrees(math.atan2(dy,dx))%180,2))
