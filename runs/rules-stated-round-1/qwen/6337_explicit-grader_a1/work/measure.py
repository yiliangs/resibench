import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from conv import OUT, CORES, to_rot

f=0.45; cw=1.6
inner=OUT.buffer(-f)
coreU=unary_union(CORES)
usable=inner.difference(coreU)

corrA=box(3.5,11.74-cw,20.3,11.74)
corrB=box(20.3,11.47-cw,27.43,11.47)
corr=unary_union([corrA,corrB]).intersection(usable)
midabove=box(14.95,11.74,20.3,15.38).intersection(usable)

units={
 4: box(3.5,1.2,13.39,11.74-cw),
 1: box(13.39,1.05,20.3,11.74-cw),
 2: unary_union([box(3.5,11.74,14.95,23.2), box(0,10.88,3.5,20.0)]),
 3: box(20.3,0.1,27.43,11.47-cw),
 0: box(27.43,0.1,34.9,14.95),
}
tot=0
for k,g in units.items():
    reg=g.intersection(usable).difference(corr)
    print('unit',k,'gross %.1f'%reg.area, 'nparts', len(reg.geoms) if hasattr(reg,'geoms') else 1)
    tot+=reg.area
print('corr area %.1f'%corr.area, 'midabove %.1f'%midabove.area)
print('usable %.1f'%usable.area, 'inner %.1f'%inner.area, 'facadeband %.1f'%(OUT.area-inner.area))
assigned=tot+corr.area
print('assigned gross %.1f'%assigned, 'unassigned %.1f'%(usable.area-assigned-midabove.area))
print('plate %.1f'%OUT.area)
