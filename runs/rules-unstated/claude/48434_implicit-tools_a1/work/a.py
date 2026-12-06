from inp import D
import math
from shapely.geometry import Polygon
o=D['outline']; P=Polygon(o); print(P.area)
n=len(o)
for i in range(n):
    a=o[i];b=o[(i+1)%n]; dx=b[0]-a[0];dy=b[1]-a[1]; L=math.hypot(dx,dy)
    if L>1: print(i,a,b,round(L,2),round(math.degrees(math.atan2(dy,dx)),1))
