import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, split

th = math.atan2(1.39, 11.92)
c, s = math.cos(th), math.sin(th)
ox, oy = 6.32, 0.0
def inv(p):
    u, v = p
    return [round(ox + u*c - v*s, 2), round(oy + u*s + v*c, 2)]

outline = [[4.69, 6.87], [4.28, 10.41], [5.12, 10.51], [4.98, 11.75], [4.25, 11.67], [1.31, 11.33], [1.29, 11.47], [0.45, 11.37], [0.4, 11.8], [0.0, 15.22], [0.87, 15.32], [0.87, 15.33], [0.83, 15.68], [0.84, 15.68], [0.78, 16.28], [0.24, 21.01], [0.25, 21.01], [0.21, 21.31], [3.87, 21.74], [3.88, 21.64], [4.84, 21.75], [5.56, 21.84], [6.81, 21.98], [12.08, 22.6], [12.1, 22.43], [12.11, 22.43], [13.17, 13.31], [13.38, 11.54], [17.01, 11.96], [17.01, 11.94], [17.02, 11.95], [18.22, 1.66], [18.2, 1.66], [18.24, 1.39], [6.32, 0.0], [6.28, 0.35], [6.3, 0.35], [5.53, 6.97]]
cores = [[[8.05, 10.91], [7.91, 12.15], [7.77, 13.41], [12.73, 13.99], [13.02, 11.5], [12.99, 11.49]],
         [[5.95, 21.62], [6.02, 20.99], [5.84, 20.97], [5.77, 21.59]],
         [[12.3, 2.62], [12.4, 2.63], [12.58, 1.09], [12.48, 1.08]]]

FAC = 0.4
T = 0.15
T0 = 0.2
walls = [
    ([(2.92,10.58),(8.05,10.58),(8.05,13.21),(2.92,13.21),(2.92,10.58)], 0.12),  # staircase ring
    ([(0.1,11.83),(2.92,11.83)], T0),           # demising
    ([(4.375,0.3),(4.375,10.58)], T0),          # u0 west/east divider
    ([(0.3,4.075),(4.375,4.075)], T0),          # bedA north
    ([(0.3,6.375),(4.375,6.375)], T0),          # bath1/stor1 north
    ([(2.375,4.075),(2.375,6.375)], T0),        # bath1 | stor1
    ([(0.3,10.5),(4.375,10.5)], T0),            # bedC north / stor2 south
    ([(4.375,4.525),(11.7,4.525)], T0),         # living north
    ([(5.725,6.975),(11.7,6.975)], T0),         # bath2/kitchen north
    ([(5.725,4.525),(5.725,10.58)], T0),        # hall east
    ([(7.8,4.525),(7.8,6.975)], T0),            # bath2 | kitchen
    ([(8.95,0.3),(8.95,4.525)], T0),            # living | bedD
    ([(6.29,0.0),(6.29,2.06)], 0.3),            # shaft stub u0
    ([(3.05,13.21),(3.05,18.125)], T),          # u1 hall west
    ([(4.925,13.21),(4.925,18.125)], T),        # u1 hall east / bedA west
    ([(-3.4,18.125),(8.1,18.125)], T),          # u1 living/bedC south
    ([(-0.575,11.83),(-0.575,16.075)], T),      # bedB east
    ([(-0.575,16.075),(3.05,16.075)], T),       # bath1/kitchen north
    ([(1.075,11.83),(1.075,16.075)], T),        # bath1 | kitchen/stor
    ([(1.075,13.27),(3.05,13.27)], T),          # stor2 north
    ([(1.075,18.125),(1.075,21.6)], T),         # bedC | living
    ([(6.5,13.21),(6.5,15.075)], T),            # bath2 east
    ([(4.925,15.075),(6.5,15.075)], T),         # bath2 north
    ([(2.045,20.83),(2.045,21.78)], 0.3),       # shaft stub u1
]
labels = [
    ((7.0,2.5),'living',0), ((2.0,2.0),'bedroom',0), ((8.5,8.7),'bedroom',0),
    ((2.0,8.3),'bedroom',0), ((10.3,2.0),'bedroom',0), ((9.8,5.7),'kitchen',0),
    ((1.3,5.2),'bathroom',0), ((6.8,5.7),'bathroom',0), ((5.05,9.3),'corridor',0),
    ((3.3,5.2),'storeroom',0), ((1.5,11.1),'storeroom',0),
    ((4.5,19.8),'living',1), ((2.0,14.5),'kitchen',1), ((7.0,16.5),'bedroom',1),
    ((-2.0,15.0),'bedroom',1), ((-1.5,19.8),'bedroom',1), ((0.2,14.5),'bathroom',1),
    ((5.7,14.0),'bathroom',1), ((2.0,12.5),'storeroom',1), ((4.0,16.0),'corridor',1),
]
doors = [
    ((5.05,10.58),1.0,'entrance'), ((4.0,13.21),1.0,'entrance'),
    ((4.375,2.0),0.85,'room'), ((1.3,4.075),0.8,'room'), ((3.3,6.375),0.8,'room'),
    ((4.375,6.9),0.85,'room'), ((5.725,6.5),0.8,'room'), ((5.725,8.5),0.85,'room'),
    ((8.4,4.525),0.8,'room'), ((1.5,10.5),0.8,'room'), ((5.05,4.525),1.1,'room'),
    ((8.95,2.0),0.85,'room'),
    ((4.0,18.125),1.2,'room'), ((4.925,16.5),0.85,'room'), ((3.05,17.0),0.85,'room'),
    ((4.925,14.0),0.8,'room'), ((3.05,14.5),0.8,'room'), ((0.2,16.075),0.8,'room'),
    ((2.0,13.27),0.8,'room'), ((1.075,19.8),0.85,'room'),
]

out = {"facade": FAC,
       "walls": [{"path": [inv(p) for p in path], "thickness": t} for path, t in walls],
       "labels": [{"at": inv(p), "type": ty, **({"unit": u} if u is not None else {})} for p, ty, u in labels],
       "doors": [{"at": inv(p), "width": w, "kind": k} for p, w, k in doors]}
json.dump(out, open('layout.json','w'))

# ---- local check ----
def fwd(p):
    x, y = p[0]-ox, p[1]-oy
    return (x*c + y*s, -x*s + y*c)
O = Polygon([fwd(p) for p in outline])
facband = O.difference(O.buffer(-FAC, join_style=2))
wallpolys = [LineString(path).buffer(t/2, cap_style=2, join_style=2) for path, t in walls if t > 0]
corepolys = [Polygon([fwd(p) for p in cp]) for cp in cores]
solid = unary_union([facband] + wallpolys + corepolys)
free = O.difference(solid)
freelist = list(free.geoms if free.geom_type=='MultiPolygon' else [free])
for path, t in walls:
    if t == 0:
        line = LineString(path)
        parts = []
        for g in freelist:
            parts.extend(split(g, line).geoms if line.intersects(g) else [g])
        freelist = parts
tot = {}
for g in freelist:
    if g.area <= 0.05:
        continue
    lab = None
    for p, ty, u in labels:
        if g.contains(Point(p)):
            lab = (ty, u); break
    if lab is None:
        print("UNLABELED", round(g.area,2), g.bounds)
    else:
        tot.setdefault(lab[1], 0)
        tot[lab[1]] += g.area
        print(lab, round(g.area,2), tuple(round(x,2) for x in g.bounds))
print("net per unit:", {k: round(v,2) for k,v in tot.items()})
covered = unary_union([solid] + [g for g in freelist if g.area > 0.05]).intersection(O).area
print("coverage frac:", round(covered/O.area, 4))
