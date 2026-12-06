import json,math
from shapely.geometry import Polygon
P=json.load(open('in.json'))
o=P['outline']
n=len(o)
from collections import defaultdict
h=defaultdict(float)
for i in range(n):
    a=o[i];b=o[(i+1)%n]
    L=math.hypot(b[0]-a[0],b[1]-a[1]); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    h[round(ang)]+=L
print(sorted(h.items(),key=lambda x:-x[1])[:8])
