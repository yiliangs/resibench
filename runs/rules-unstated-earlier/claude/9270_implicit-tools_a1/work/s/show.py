import sys; sys.path.insert(0,'s')
from inp import *
from shapely.geometry import Polygon
print([rot(p) for p in D['outline']])
for c in D['cores']:
    print(c['type'],[rot(p) for p in c['polygon']])
P=Polygon([rot(p) for p in D['outline']]); print(P.bounds,P.area)
