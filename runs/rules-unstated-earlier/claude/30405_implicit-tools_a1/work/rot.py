import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
import numpy as np
# estimate angle from long edges
angs=[];ws=[]
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx=b[0]-a[0];dy=b[1]-a[1];L=math.hypot(dx,dy)
    t=math.degrees(math.atan2(dy,dx))%90
    angs.append(t);ws.append(L)
print(sorted(zip(ws,angs))[-15:])
