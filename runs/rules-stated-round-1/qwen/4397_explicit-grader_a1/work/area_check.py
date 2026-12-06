import json
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import O, C, DATA, rot
from shapely import affinity

FAC = 0.3
# usable interior = outline inset by facade
inner = O.buffer(-FAC, join_style=2)
cores_u = unary_union(C)

def R(u0, v0, u1, v1):
    return box(u0, v0, u1, v1)

# unit gross regions (rotated frame), before facade/core subtraction
regions = {}
regions[3] = R(11.6, 2.61, 16.36, 14.5)
# u0: R1 west of u3, minus stair A
stairA = C[4]
r1 = R(-0.42, 2.61, 11.6, 14.5)
regions[0] = r1.difference(stairA)
regions[5] = R(1.31, 14.18, 7.9, 22.6)
regions[2] = R(9.2, 14.18, 14.73, 22.6).union(R(9.2, 22.6, 13.0, 30.5))
regions[1] = R(0.2, 22.6, 7.9, 36.32).union(R(6.03, 36.32, 7.9, 38.83))
regions[4] = R(8.0, 38.83, 13.0, 52.75).union(R(9.2, 35.5, 13.0, 38.83))
regions[6] = R(0.2, 40.23, 8.0, 52.75).union(R(6.03, 38.83, 7.9, 40.23))

corridor = R(7.9, 14.18, 9.2, 38.83).union(R(9.2, 30.5, 13.0, 35.5)).union(R(0.2, 38.83, 6.03, 40.23))

targets = {0:101,1:101,2:65,3:53,4:65,5:53,6:93}
print('unit  gross   net_est  target  min    max')
tot_net = 0
for i in range(7):
    g = regions[i].intersection(inner).difference(cores_u)
    gross = regions[i].area
    net = g.area
    tot_net += net
    t = targets[i]
    print(f'{i}   {gross:7.2f} {net:7.2f}  {t:5.0f}  {t*0.9:6.1f} {t*1.1:6.1f}  {"OK" if t*0.9<=net<=t*1.1 else "**"}')
print('corridor area', corridor.intersection(inner).difference(cores_u).area, 'budget', 0.087*690.55)
print('total net est', tot_net)
# coverage estimate
allrooms = unary_union(list(regions.values())).union(corridor)
claimed = allrooms.intersection(O)
unused = O.difference(claimed).difference(cores_u)
print('unused (no facade/wall credit)', unused.area)
print('unused pieces:')
for g in (unused.geoms if unused.geom_type=='MultiPolygon' else [unused]):
    if g.area > 0.3:
        print('  ', round(g.area,2), [round(v,2) for v in g.bounds])
