from geom import *
from shapely.geometry import box

inner = OUT.buffer(-0.25, join_style=2)
coreU = unary_union([c for t, c in CORES])
free = inner.difference(coreU)
print('free area', round(free.area,2))

def area(g): return round(g.intersection(free).area, 2)

# corridor
corr = box(14.67, 6.2, 23.5, 7.77)
print('corridor', area(corr))

# unit 0: west of x=15 below y=6.2, west of 14.67 above
u0 = free.intersection(box(7, -7, 15.0, 6.2)).union(free.intersection(box(7, 6.2, 14.67, 11)))
print('u0', round(u0.area,2))
# unit 3: south-center
u3 = free.intersection(box(15.0, -7, 21.6, 6.2))
print('u3', round(u3.area,2))
# unit 2: south-east below y=2.2
u2 = free.intersection(box(21.6, -7, 29.5, 2.2))
print('u2', round(u2.area,2))
# unit 1: remainder east
u1 = free.difference(unary_union([corr, u0, u3, u2]))
print('u1', round(u1.area,2))
print('sum', round(u0.area+u1.area+u2.area+u3.area+corr.intersection(free).area,2))
