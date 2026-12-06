import math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import OUTLINE, CORES, rot_frame

# right wing frame: origin (19.08,19.65), axis -11.5deg; local (u, w) w down
tw, tl = rot_frame((19.08,19.65), -11.5)
def RW(u0,u1,w0,w1):
    # w down = -v ; rot_frame v=(-sin,cos)=(0.199,0.98) up. world = o + u*U + v*V ; w=-v
    pts=[(u0,-w0),(u1,-w0),(u1,-w1),(u0,-w1)]
    return Polygon([tw(p) for p in pts])
coresU=unary_union(CORES)
def area(g): return g.intersection(OUTLINE).difference(coresU).area

print('RIGHT WING zones (u along, w down):')
zones={
 'NW u-3..16 w1.16..7.55': RW(-3,16,1.16,7.55),
 'SW u-3..16 w8.85..15.2': RW(-3,16,8.85,15.2),
 'coreband u16..24 full': RW(16,24,0,16),
 'E u24..29 full': RW(24,29,0,16),
 'tip u29..40 full': RW(29,40,0,20),
}
for k,g in zones.items(): print(f'  {k}: {area(g):.1f}')

# left wing frame: origin (0,22.57), axis 123.3deg ; local (s along up-left, t toward west?)
tw2, tl2 = rot_frame((0,22.57), 123.3)
# v=(-sin123.3,cos123.3)=(-0.836,-0.549) points down-left = toward west facade. use t=v (west positive)
def LW(s0,s1,t0,t1):
    pts=[(s0,t0),(s1,t0),(s1,t1),(s0,t1)]
    return Polygon([tw2(p) for p in pts])
print('LEFT WING zones (s along up-left from (0,22.57), t toward west):')
# find local coords of key pts
for p in [(17.03,22.39),(12.05,29.99),(7.95,27.97),(8.48,9.94),(13.61,18.3),(18.86,21.03)]:
    l=tl2(p); print('  ',p,'-> s,t=',round(l[0],2),round(l[1],2))
lz={
 'LW s0..18 t0..6.4 (east half)': LW(0,18,0,6.4),
 'LW s0..18 t7.7..14.2 (west half)': LW(0,18,7.7,14.2),
 'LW top cap s14..20 full': LW(14,20,-1,15),
}
for k,g in lz.items(): print(f'  {k}: {area(g):.1f}')
print('total cores', coresU.area)
