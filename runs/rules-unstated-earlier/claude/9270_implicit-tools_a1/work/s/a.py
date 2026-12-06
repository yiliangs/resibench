import sys; sys.path.insert(0,'s')
from inp import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
P=Polygon([rot(p) for p in D['outline']])
C=unary_union([Polygon([rot(p) for p in c['polygon']]) for c in D['cores']])
for f in (0.3,0.4,0.45):
    I=P.buffer(-f,join_style=2)
    print(f,I.area,I.difference(C).area, P.length)
