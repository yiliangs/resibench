import json; from shapely.geometry import Polygon, box
from shapely.ops import unary_union
d=json.load(open('input.json'))
o=Polygon(d['outline']); inner=o.buffer(-0.3,join_style=2)
cores=unary_union([Polygon(c['polygon']).buffer(0.1,join_style=2) for c in d['cores']])
avail=inner.difference(cores)
R={
 'A':Polygon([(-1,30),(5,30),(7.5,30),(7.6,25.5),(14,25.5),(14,39),(-1,39)]),
 'B':Polygon([(-1,19.5),(14,19.5),(14,25.5),(7.6,25.5),(7.5,30),(-1,30)]),
 'C':box(-1,12.3,14,19.5),
 'D':box(-1,-1,10.3,12.3),
 'E':box(10.3,-1,20.5,12.3).union(box(14,12.3,16.5,14)),
 'F':box(20.5,-1,28.9,13).union(box(28.9,-1,33,6.4)),
 'G':box(28.9,6.4,40,16).union(box(33,-1,40,6.4)).union(box(27,13,28.9,16)),
}
tot=0
for k,r in R.items():
  a=avail.intersection(r).area; tot+=a; print(k,round(a,1))
print(tot, avail.area)
