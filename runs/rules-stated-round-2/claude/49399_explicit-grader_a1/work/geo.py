import json, math
from shapely.geometry import Polygon
d=json.loads(open('in.json').read())
o=d['outline']
import numpy as np
# main angle
ang=[]
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy)
    ang.append((L,math.degrees(math.atan2(dy,dx))%90))
print(sorted(ang,reverse=True)[:15])
