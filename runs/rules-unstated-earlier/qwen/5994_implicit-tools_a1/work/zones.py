import math
import geom
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import shapely

def rotpt(p, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)

def invpt(p, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)

def halfplane_v(deg, v, below=True):
    # big box in rotated frame: u in [-50,90], v in [-60, v] or [v, 90]
    if below:
        pts = [(-50,-60),(90,-60),(90,v),(-50,v)]
    else:
        pts = [(-50,v),(90,v),(90,90),(-50,90)]
    return Polygon([invpt(p, deg) for p in pts])

def halfplane_u(deg, u, left=True):
    if left:
        pts = [(-50,-60),(u,-60),(u,90),(-50,90)]
    else:
        pts = [(u,-60),(90,-60),(90,90),(u,90)]
    return Polygon([invpt(p, deg) for p in pts])

P = geom.OUTLINE
cores = unary_union(geom.CORES)
fac = geom.facade_band(0.3)
usable = P.difference(unary_union([cores, fac]))
print('usable (no cores/facade):', round(usable.area,1))

for v in [10, 12.9, 15, 17, 19, 21]:
    a = P.intersection(halfplane_v(26.4, v, True)).area
    print(f'plate v1<={v}: {a:.1f}')
for v in [8, 10, 12, 14.2, 16, 18]:
    a = P.intersection(halfplane_v(21.4, v, False)).area
    print(f'plate v2>={v}: {a:.1f}')

# lower wing candidate: v1 <= 12.9
lw = P.intersection(halfplane_v(26.4, 12.9, True))
uw = P.intersection(halfplane_v(21.4, 14.2, False))
mid = P.difference(unary_union([lw, uw]))
print('lower wing gross', round(lw.area,1), 'upper wing gross', round(uw.area,1), 'middle', round(mid.area,1))
print('middle bounds', tuple(round(x,1) for x in mid.bounds))
# usable per zone
for name, z in [('lower', lw), ('upper', uw), ('middle', mid)]:
    print(name, 'usable', round(z.intersection(usable).area,1))
