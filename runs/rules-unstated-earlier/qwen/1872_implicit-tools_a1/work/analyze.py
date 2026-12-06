from frame import *
from shapely.geometry import box
import numpy as np

inner = OUTL.buffer(-0.3, join_style=2)
coreU = unary_union([l for t, g, l in CORES])
usable = inner.difference(coreU)
print('inner area %.2f' % inner.area, 'cores inside %.2f' % coreU.intersection(inner).area,
      'usable %.2f' % usable.area)
print('usable bounds', usable.bounds)

# cumulative usable area along u
def area_between(u0, u1):
    return usable.intersection(box(u0, -1, u1, 20)).area

edges = [0, 6.07, 8.44, 20.01, 22.32, 33.88, 36.29, 42.35]
for a, b in zip(edges[:-1], edges[1:]):
    print('strip u %.2f..%.2f : %.2f' % (a, b, area_between(a, b)))

for u in np.arange(0, 43, 1.0):
    print('cum %5.1f  %7.2f' % (u, area_between(-1, u)))
