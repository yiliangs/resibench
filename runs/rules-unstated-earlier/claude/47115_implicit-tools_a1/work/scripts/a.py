import sys; sys.path.insert(0,'/home/agent/work/scripts')
from inp import *
from shapely.geometry import Polygon
P=Polygon([rot(p) for p in D['outline']])
I=P.buffer(-0.3,join_style=2)
print(P.area, I.area, P.length)
ca=sum(Polygon([rot(p) for p in c['polygon']]).area for c in D['cores']); print('cores',ca)
from shapely.geometry import box
for x0,x1 in [(-6,0.7),(0.7,7.6),(7.6,17.6),(17.6,22.4),(22.4,33.7),(33.7,38.6),(38.6,50),(50,55),(55,62)]:
    print(x0,x1, round(I.intersection(box(x0,0,x1,50)).area,1))
