from geom import *
from shapely.ops import unary_union

fac = 0.3  # real facade thickness
facg = fac/1.0128  # grid equivalent (perpendicular scale ~1.0128)
# Actually compute facade band in real space then to grid for accuracy.
outline_inner_real = outline_real.buffer(-fac, join_style=2)
outline_inner_grid = Polygon([r2g(x,y) for x,y in outline_inner_real.exterior.coords])

cores_g = [core_grid(c) for c in CORES]
stair1 = cores_g[1]; stair2 = cores_g[5]

def interior(poly_grid):
    p = poly_grid.intersection(outline_inner_grid)
    for c in cores_g:
        p = p.difference(c)
    return p.area*D

# main zones (grid). east band split at mid stair t.
sL, sR = 1.011, 13.398
t_bot, t_top = 2.151, 35.541
st1b, st1t = 9.371, 11.834
st2b, st2t = 25.854, 28.321
mid1 = (st1b+st1t)/2
mid2 = (st2b+st2t)/2
sStairE = 6.80
# shafts A/B gap -> U1/U2 boundary
t_mid12 = 18.845

zones = {
 0: box(sL,t_bot,sR,st1b).union(box(sStairE,st1b,sR,mid1)),
 1: box(sL,st1t,sR,t_mid12).union(box(sStairE,mid1,sR,st1t)),
 2: box(sL,t_mid12,sR,st2b).union(box(sStairE,st2b,sR,mid2)),
 3: box(sL,st2t,sR,t_top).union(box(sStairE,mid2,sR,st2t)),
}
for u,z in zones.items():
    print('unit',u,'gross interior (no internal walls) m2 =', round(interior(z),2))
print('sum', round(sum(interior(z) for z in zones.values()),2))
print('stair areas', round(stair1.area*D,2), round(stair2.area*D,2))
# bulge areas (outside main rect)
main = box(sL,t_bot,sR,t_top)
bulge = outline_grid.difference(main)
print('total bulge area', round(bulge.area*D,2))
