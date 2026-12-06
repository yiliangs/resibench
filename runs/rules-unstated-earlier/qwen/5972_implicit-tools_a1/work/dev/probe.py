from geom import *
from shapely.geometry import box

F = 0.30
INNER = OUT_UV.buffer(-F, join_style=2)
print('plate', OUT_UV.area, 'inner', INNER.area, 'facade band', OUT_UV.area-INNER.area)
core_u = unary_union([g for t, g in CORES_UV])
print('cores total', core_u.area)
free = INNER.difference(core_u)
print('free (inner minus cores)', free.area)
print('sum targets', sum(p['net_area'] for p in DATA['programme']))

def slice_area(a, b, ulo=0, uhi=40):
    return free.intersection(box(ulo, a, uhi, b)).area

print('\nv-slices of free area:')
edges = [-3, 7.40, 10.21, 17.0, 27.08, 29.86, 37.0, 46.77, 49.53, 60]
for a, b in zip(edges, edges[1:]):
    print('  v %6.2f..%6.2f  len %5.2f  area %7.2f' % (a, b, b-a, slice_area(a, b)))

print('\ncumulative free area by v:')
for v in range(-2, 60, 2):
    print('  v=%3d  cum %7.2f' % (v, slice_area(-3, v)))
