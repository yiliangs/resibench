from rot import *
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
O=Polygon([toL(p) for p in D['outline']])
I=O.buffer(-0.3,join_style=2)
C=unary_union([Polygon([toL(p) for p in core_ext(c['polygon'])]) for c in D['cores']])
F=I.difference(C)
print(O.area,I.area,F.area)
def A(u0,u1,v0=-9,v1=99): return round(F.intersection(box(u0,v0,u1,v1)).area,1)
for a,b in [(-2,10),(10,14.6),(14.6,20),(20,25),(25,31.4),(31.4,39),(39,44),(44,51)]:
  print(a,b,A(a,b), A(a,b,-9,14), A(a,b,14,99))
