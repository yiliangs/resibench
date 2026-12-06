import json, math
from shapely.geometry import Polygon
d=json.load(open('/dev/stdin'))
O=d['outline']
# edge angles
import collections
L=collections.Counter()
for i in range(len(O)):
    a=O[i];b=O[(i+1)%len(O)]
    dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
    if l>1: 
        ang=math.degrees(math.atan2(dy,dx))%90
        print(round(ang,2),round(l,2))
