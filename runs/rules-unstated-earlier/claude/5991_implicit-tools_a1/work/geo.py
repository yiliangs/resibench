import json, math
from shapely.geometry import Polygon
d=json.load(open('in.json'))
out=d['outline']
# angle of edge
import numpy as np
P=np.array(out)
ang=[]
for i in range(len(P)):
    a=P[i];b=P[(i+1)%len(P)]
    v=b-a; L=np.hypot(*v)
    if L>1: ang.append((L,math.degrees(math.atan2(v[1],v[0]))%90))
print(ang)
