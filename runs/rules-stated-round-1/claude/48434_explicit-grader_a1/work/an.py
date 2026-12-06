import json,math
from shapely.geometry import Polygon
d=json.load(open('input.json'))
o=d['outline']
import collections
h=collections.Counter()
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    L=math.dist(a,b); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    h[round(ang)]+=L
print(sorted(h.items(),key=lambda x:-x[1])[:8])
