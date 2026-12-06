import json, numpy as np
from shapely.geometry import Polygon, box, MultiPolygon
from shapely.ops import unary_union
INP = json.load(open('/home/agent/work/input.json'))
outline = Polygon(INP['outline'])
d = np.array([-0.1403,1.0]); d/=np.linalg.norm(d); u=np.array([d[1],-d[0]])
def st(p): p=np.array(p); return (float(p@d), float(p@u))
def xy(s,t): p=s*d+t*u; return (float(p[0]),float(p[1]))
def P(pts_st): return Polygon([xy(s,t) for s,t in pts_st])
FAC=0.30
inner = outline.buffer(-FAC, join_style=2)  # interior face of facade
cores=[Polygon(c['polygon']) for c in INP['cores']]
coreU=unary_union(cores)

# core rects in st (approx)
# south stair s7.37..12.35 t18.60..22.19 (+ext), elevator s8.76..10.19 t23.51..25.09
# mid stair s27.06..29.84 t17.50..22.19, elevator s28.43..29.84 t22.55..23.97
# north stair s46.76..49.52 t16.31..21.06, elevator s48.13..49.52 t21.36..22.78

def band(s0,s1,t0,t1): return P([(s0,t0),(s1,t0),(s1,t1),(s0,t1)])

def territory(s0,s1, wrap=None):
    # full band minus cores; wrap = (s0w,s1w,t0w,t1w) extra rect
    g = band(s0,s1,6.0,27.0)
    if wrap: g = unary_union([g, band(*wrap)])
    g = g.intersection(inner).difference(coreU)
    return g

# landings (public) west of stairs
land_s = band(7.37,12.35,16.2,18.60)
land_m = band(27.06,29.84,15.1,17.50)
land_n = band(46.76,49.52,13.9,16.31)
lands = unary_union([land_s,land_m,land_n]).intersection(inner)

B1=18.6; B2=38.6
# wraps: west part of cluster band assigned to a unit
wrap_s = (7.37,12.35,6.0,16.2)   # south cluster west -> unit1
wrap_m = (27.06,29.84,6.0,15.1) # mid cluster west -> unit3
wrap_n = (46.76,49.52,6.0,13.9) # north cluster west -> unit5

units = {
 0: territory(-2.42,7.37),
 1: territory(12.35,B1, wrap_s),
 4: territory(B1,27.06),
 3: territory(29.84,B2, wrap_m),
 5: territory(B2,46.76, wrap_n),
 2: territory(49.52,59.34),
}
nets={0:100,1:87,2:107,3:81,4:81,5:93}
for k,g in units.items():
    print(f'unit {k}: gross(inner-core)={g.area:7.2f}  target_net={nets[k]}  diff={g.area-nets[k]:6.2f}')
print('landings area', lands.area)
print('sum gross', sum(g.area for g in units.values()))
# check leftover
used=unary_union(list(units.values())+[lands, coreU])
left=inner.difference(used)
print('leftover inner area', left.area)
for p in (left.geoms if hasattr(left,'geoms') else [left]):
    if p.area>0.05:
        c=p.centroid; print('  leftover patch area',round(p.area,2),'at st',tuple(round(v,2) for v in st((c.x,c.y))))
