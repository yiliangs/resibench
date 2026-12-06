import json, math
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
th = math.atan2(21.67-20.89, 15.28-13.57)
C, S = math.cos(th), math.sin(th)
def st(x, y): return (x*C + y*S, -x*S + y*C)
def xy(a, b): return (round(a*C - b*S, 2), round(a*S + b*C, 2))

outline = Polygon(data['outline'])
ost = Polygon([st(*p) for p in data['outline']])
cores_st = [Polygon([st(*p) for p in c['polygon']]) for c in data['cores']]
cores_xy = [Polygon(c['polygon']) for c in data['cores']]

# ---- design parameters (st frame) ----
FAC = 0.40            # facade thickness
S0, S1 = 6.17, 41.5   # bar s-range (approx; actual outline used)
Tbot, Ttop = -2.64, 13.37
# stair B: flight s14.61-17.25 t-1.53-6.06 ; landing s12.56-14.61 t-1.53--0.20
# elevator s12.66-14.36 t0.07-1.87
# stair A: s34.94-45.31 t4.09-6.73 + landing s33.57-34.94 t4.70-6.09
CB = 4.09             # corridor bottom (= stair A bottom)
CT = 5.89             # corridor top  (tunable)
U0E = 12.56           # unit0 east wall
B2 = 22.0             # unit2 / unit4 boundary (north strip)
# end block
EB_s = 41.5

def rect(s0, t0, s1, t1): return box(s0, t0, s1, t1)

# Unit zones (gross, before wall deduction) - design intent
unit0 = rect(6.0, Tbot, U0E, Ttop)
lobby = rect(12.56, 1.87, 14.61, 6.06)
corr  = rect(17.25, CB, 33.57, CT)
unit2 = unary_union([rect(12.56, 6.06, 17.25, Ttop), rect(17.25, CT, B2, Ttop)])
unit4 = rect(B2, CT, 33.57, Ttop)
unit3 = rect(17.25, Tbot, 33.57, CB)
# unit1 = end block minus stair A
endblock = ost.intersection(box(EB_s, -10, 60, 30))
unit1 = endblock.difference(cores_st[0])

zones = {0:unit0, 2:unit2, 3:unit3, 4:unit4, 1:unit1}
for u,z in zones.items():
    print('unit',u,'gross %.1f'%z.area)
print('lobby %.1f corr %.1f'%(lobby.area, corr.area))
print('cores total %.1f'%sum(c.area for c in cores_st))
facband = ost.area - ost.buffer(-FAC, join_style=2).area
print('facade band %.1f'%facband)
assigned = unary_union(list(zones.values())+[lobby,corr]+cores_st).area
print('assigned union %.1f of %.1f  -> leftover %.1f (%.1f%%)'%(assigned, ost.area, ost.area-assigned, 100*(ost.area-assigned)/ost.area))
