from geo import *
from shapely.geometry import box
from shapely.ops import transform as shp_transform
import shapely

# work in ab frame: transform outline & cores
def ab_geom(g):
    return shapely.ops.transform(lambda x,y: (x*VA[0]+y*VA[1], x*UB[0]+y*UB[1]), g)

OUTab = ab_geom(OUT)
COREab = [ab_geom(c) for c in CORES]
minx,miny,maxx,maxy = OUTab.bounds
print('ab bounds', OUTab.bounds)

# slice areas by a-range (full depth), subtract nothing
def slice_area(a0,a1):
    clip = box(a0, miny-1, a1, maxy+1)
    return OUTab.intersection(clip).area

# stair a-extents
print('stair0 a', COREab[0].bounds)
print('stair1 a', COREab[1].bounds)

# candidate boundaries
segs = {
 'unit0 left of stair0': (-22.77, -11.73),
 'mid between stairs': (-9.14, 5.36),
 'unit3 right of stair1': (7.96, 19.08),
}
for k,(a0,a1) in segs.items():
    print(k, a0,a1, 'len', round(a1-a0,2), 'gross slice area', round(slice_area(a0,a1),2))

# depth profile: sample b_top and b_bot along a
print('\ndepth profile (a, b_bottom, b_top, depth):')
import numpy as np
for a in np.arange(-22, 19, 1.0):
    line = LineString([(a, miny-1),(a, maxy+1)])
    inter = OUTab.intersection(line)
    if inter.is_empty: 
        continue
    ys = [p[1] for p in (inter.coords if inter.geom_type=='LineString' else [c for g in inter.geoms for c in g.coords])]
    print(f'  a={a:6.1f}  b_bot={min(ys):6.2f} b_top={max(ys):6.2f} depth={max(ys)-min(ys):5.2f}')
