from inp import D
import math, numpy as np
from shapely.geometry import Polygon
from shapely import affinity
a=24.603030003560377
for c in D['cores']:
    P=affinity.rotate(Polygon(c['polygon']),-a,origin=(0,0)); print(c['type'],np.round(np.array(P.exterior.coords),2).tolist(), round(P.area,2))
