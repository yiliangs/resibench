from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from geo import OUT, CORE, to_local, to_global
import numpy as np

fac=0.3
interior = OUT.buffer(-fac, join_style=2)
# transform interior to local for easy rects
import json
DATA=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ol=Polygon([to_local(p) for p in DATA['outline']])
cl=Polygon([to_local(p) for p in DATA['cores'][0]['polygon']])
interior_l = ol.buffer(-fac, join_style=2)
core_l = cl
print('interior area', round(interior_l.area,2), 'core', round(core_l.area,2))
print('interior bounds', [round(v,2) for v in interior_l.bounds])

def R(s0,t0,s1,t1): return box(s0,t0,s1,t1)
# territories
u0 = unary_union([R(0,0,11,5.15), R(1.77,5.15,8.7,9.4)]).intersection(interior_l).difference(core_l)
u1 = interior_l.difference(u0).difference(core_l)
# corridor
corr = unary_union([R(8.7,5.15,10,9.4), R(6.96,9.4,10,10.7), R(8.7,10.7,10,13.16)]).intersection(interior_l)
u1 = u1.difference(corr)
print('u0 gross', round(u0.area,2))
print('u1 gross', round(u1.area,2))
print('corr gross', round(corr.area,2))
print('sum', round(u0.area+u1.area+corr.area+core_l.area,2))
