from loc import *
from shapely.geometry import box
L=Polygon([tol(p) for p in d['outline']])
I=L.buffer(-0.2,join_style=2)
cores=[Polygon([tol(p) for p in c['polygon']]) for c in d['cores']]
from shapely.ops import unary_union
C=unary_union(cores)
print('inner',I.area,'minus cores',I.difference(C).area, 'perim',L.length)
print('landingN',box(22.7,7.1,27.5,10.85).difference(C).area)
print('corrS',box(20.7,-11.69,22.17,-9.08).area+box(20.7,-9.08,29.55,-7.7).difference(C).area)
