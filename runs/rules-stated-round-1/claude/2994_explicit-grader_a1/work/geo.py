import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
n=len(O)
for i in range(n):
    a=O[i];b=O[(i+1)%n]
    L=math.hypot(b[0]-a[0],b[1]-a[1]); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%180
    print(i,a,round(L,2),round(ang,1))
