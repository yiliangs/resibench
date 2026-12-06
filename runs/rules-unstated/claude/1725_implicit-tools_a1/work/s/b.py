from rot import *
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
import sys
FAC=0.4
O=Polygon([toL(p) for p in D['outline']])
FAC=0.4
I=O.buffer(-FAC,join_style=2)
C=unary_union([Polygon([toL(p) for p in core_ext(c['polygon'])]) for c in D['cores']])
F=I.difference(C)
x1,x2,x3=map(float,sys.argv[1:4])
R={'W':box(-5,0,9.95,30),'S':box(9.95,0,x1,18.79),
 'NE':unary_union([box(14.55,18.79,x1,30),box(x1,0,x2,30)]),
 'SE':unary_union([box(x2,0,31.4,30),box(31.4,0,x3,13.9)]),
 'L':box(31.4,13.9,39.1,30),'E':unary_union([box(x3,0,39.1,13.9),box(39.1,0,60,30)])}
for k,r in R.items(): print(k,round(F.intersection(r).area,1))
