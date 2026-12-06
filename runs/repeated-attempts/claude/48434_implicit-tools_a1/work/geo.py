import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
import numpy as np
# edge angles
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    L=math.hypot(b[0]-a[0],b[1]-a[1])
    if L>1.5: print(i,a,b,round(L,2),round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),1))
