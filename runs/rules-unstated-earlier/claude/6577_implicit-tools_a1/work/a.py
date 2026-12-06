from data import D
from shapely.geometry import Polygon
from shapely.ops import unary_union
o=Polygon(D['outline'])
print(o.area, o.length)
for f in (0.25,0.3):
  inn=o.buffer(-f,join_style=2)
  cores=unary_union([Polygon(c['polygon']['exterior']).buffer(0.2,join_style=2) for c in D['cores']])
  print(f, inn.area, cores.area, inn.difference(cores).area)
