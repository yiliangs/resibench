from geom import *
from shapely.ops import unary_union

fac = 0.3
inner = OUT_AB.buffer(-fac, join_style=2)
cores = unary_union(CORES_AB)
print('outline', OUT_AB.area)
print('inner', inner.area)
print('cores total', cores.area, 'inside inner', cores.intersection(inner).area)
usable = inner.difference(cores)
print('usable', usable.area)

def box(a0,b0,a1,b1):
    from shapely.geometry import box as B
    return B(a0,b0,a1,b1)

regions = {
 'U0 to A=11.0': box(0,0,11.0,11.2),
 'U0 north ext 11-12.45': box(11.0,5.8,12.45,11.2),
 'U0 to A=12.45': box(0,0,12.45,11.2),
 'south strip 11-18.6': box(11.0,0,18.6,4.45),
 'south strip 12.45-18.6': box(12.45,0,18.6,4.45),
 'piece b 15.2-17.6': box(15.2,5.8,17.6,11.2),
 'east block 17.6+': box(17.6,0,28,13),
 'east block 18.6+': box(18.6,0,28,13),
 'corridor 11-17.6': box(11.0,4.45,17.6,5.8),
}
for k,g in regions.items():
    print('%-26s usable %7.2f' % (k, g.intersection(usable).area))
