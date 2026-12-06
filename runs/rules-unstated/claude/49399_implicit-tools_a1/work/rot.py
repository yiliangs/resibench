from inp import d
import math
from shapely.geometry import Polygon
import shapely.affinity as A
P=Polygon(d['outline'])
# find angle of edges
import collections
c=collections.Counter()
o=d['outline']
for i in range(len(o)):
    a=o[i];b=o[(i+1)%len(o)]
    L=math.hypot(b[0]-a[0],b[1]-a[1])
    ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    c[round(ang,0)]+=L
print(c.most_common(5))
