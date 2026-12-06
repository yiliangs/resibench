import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from frame import DATA, OUT, CORES, to_local, to_world, W, LOUT, LCORES

FAC = 0.30
INTER = OUT.buffer(-FAC, join_style=2)
print('interior area', INTER.area)
li = Polygon([to_local(p) for p in INTER.exterior.coords])
print('interior local bounds', [round(v,3) for v in li.bounds])
# west and east extents at various v
for v in [0.5,1.0,2.0,4.0,6.0,7.0,8.0,10.0,12.0,13.0,13.5]:
    ln = LineString([(-6,v),(40,v)])
    seg = ln.intersection(li)
    try:
        b = seg.bounds
        print('v=',v,'u from',round(b[0],3),'to',round(b[2],3))
    except Exception as e:
        print('v=',v,'err',e)
for u in [-3.0,0,5,10,15,20,25,30,32.0]:
    ln = LineString([(u,-2),(u,16)])
    seg = ln.intersection(li)
    b = seg.bounds
    print('u=',u,'v from',round(b[1],3),'to',round(b[3],3))
