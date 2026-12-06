import json, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from framework import inp, toloc, toglob, OUT

FAC = 0.45
OUT_LOC = Polygon([toloc(p) for p in inp['outline']])
INNER = OUT_LOC.buffer(-FAC)
CORE_LOC = [Polygon([toloc(p) for p in c['polygon']]) for c in inp['cores']]
cores = unary_union(CORE_LOC)
AVAIL = INNER.difference(cores)
def rect(x0,y0,x1,y1): return Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def A(p): return p.intersection(AVAIL).area
L=0.626; B=0.625; T=15.725; R=41.77
sAe=11.068; sAt=8.875; sBe=28.762; sBw=27.391; sBb=6.864; sBl_t=7.472
upper_tab = rect(35.874,T,R,18.83).intersection(INNER)
lower_tab = rect(35.93,-2.49,R,B).intersection(INNER)

# ===== unit regions =====
u1 = rect(L,B,8.43,T)
u0 = rect(8.43,10.775,25.5,T)
u4 = rect(25.5,10.775,sBw,T).union(rect(sBw,10.775,sBe,T)).union(rect(sBe,11.0,39.121,T)).union(rect(39.121,11.0,R,T)).union(upper_tab)
u2 = rect(sAe,B,19.0,sAt)
u3 = rect(19.0,B,sBw,sAt).union(rect(sBw,B,sBe,sBl_t)).union(rect(sBe,B,31.0,sBb))
far_east = rect(31.0,B,39.121,sBb).union(rect(39.121,sBb,R,11.0)).union(rect(39.121,B,R,sBb)).union(lower_tab)
u3 = u3.union(far_east)
corridor = rect(8.43,sAt,sBe,10.775).union(rect(sBe,9.5,39.121,11.0))

units={0:u0,1:u1,2:u2,3:u3,4:u4}
for k,v in units.items():
    g=v.intersection(AVAIL); n=len(g.geoms) if isinstance(g,MultiPolygon) else 1
    print("unit",k,"gross",round(A(v),1),"comp",n)
print("corridor",round(A(corridor),1))
cov=unary_union(list(units.values())+[corridor]).intersection(AVAIL).area
print("unused",round(AVAIL.area-cov,1))
