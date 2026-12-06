from inp import D
import math
from shapely.geometry import Polygon
from shapely import affinity
O=Polygon(D['outline'])
a=math.degrees(math.atan2(29.37-14.85,32.1-0.39))
print(a)
R=affinity.rotate(O,-a,origin=(0,0))
print(R.bounds, O.area)
import numpy as np
for x,y in np.round(np.array(R.exterior.coords),2): print(x,y)
for c in D['cores']:
    p=c['polygon']; P=affinity.rotate(Polygon(p),-a,origin=(0,0)); print(c['type'],np.round(P.bounds,2))
