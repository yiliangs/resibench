from common import *
from shapely.geometry import box

FAC = 0.3
INT = OUT_UV.buffer(-FAC, join_style=2)
print('interior area %.2f bbox' % INT.area, tuple(round(b,2) for b in INT.bounds))
R = box(15.36, 7.10, 26.06, 13.58)
west = INT.intersection(box(-10, -10, 15.36, 40))
east = INT.intersection(box(26.06, -10, 50, 40))
north = INT.intersection(box(15.36, 13.58, 26.06, 40))
south = INT.intersection(box(15.36, -10, 26.06, 7.10))
ring = INT.intersection(R).difference(unary_union(CORES_UV))
for n, g in [('west', west), ('east', east), ('north', north), ('south', south), ('ring', ring)]:
    print(n, '%.2f' % g.area, tuple(round(b,2) for b in g.bounds))
print('sum', west.area+east.area+north.area+south.area+ring.area)
# west split candidates
for v in [9.0, 10.0, 10.3, 11.0]:
    a = INT.intersection(box(-10, v, 15.36, 40)).area
    b = INT.intersection(box(-10, -10, 15.36, v)).area
    print('west split v=%.1f -> N %.1f S %.1f' % (v, a, b))
for v in [9.0, 10.0, 10.3, 11.0]:
    a = INT.intersection(box(26.06, v, 50, 40)).area
    b = INT.intersection(box(26.06, -10, 50, v)).area
    print('east split v=%.1f -> N %.1f S %.1f' % (v, a, b))
