import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union

O = np.array([0.0, 16.42])
d = np.array([39.34, 0.0]) - np.array([30.22, 3.81])
e1 = d / np.linalg.norm(d)
e2 = np.array([-e1[1], e1[0]])

def G(s, t):
    p = O + s * e1 + t * e2
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

F = 0.4  # facade

walls = []  # (points local, thickness)
def W(pts, th):
    walls.append((pts, th))

# --- perimeter / core / corridor walls ---
W([(8.6, 0), (8.6, 15.7)], 0.15)          # U0 east | left corridor / dining
W([(10.03, 0.4), (10.03, 9.85)], 0.14)      # left corridor east | shaft/elev1/stair1
W([(8.6, 9.85), (13.1, 9.85)], 0.15)      # corridor cap / stair1 top
W([(10.3, 9.85), (10.3, 15.7)], 0.2)      # U0 dining | U1 bed2 party
W([(13.1, 0), (13.1, 15.7)], 0.15)        # U1 west | stair1
W([(10.13, 1.995), (11.75, 1.995)], 0.45) # shaft-elev1 gap fill
W([(11.805, 0.17), (11.805, 4.2)], 0.11)  # elev1-stair1 gap fill
W([(21.3, 0), (21.3, 15.7)], 0.2)         # U1 | U2 party
W([(29.56, 0), (29.56, 15.7)], 0.15)      # U2 east | stair2 / stub / bedA
W([(29.56, 2.05), (32.56, 2.05)], 0.12)   # stair2 bottom
W([(32.56, 0.4), (32.56, 9.74)], 0.12)    # stair2/elev2 right | U3 west rooms
W([(29.56, 7.78), (30.91, 7.78)], 0.12)   # stair2 top | stub
W([(30.91, 7.78), (30.91, 9.74)], 0.12)   # elev2 left | stub
W([(30.91, 9.74), (33.9, 9.74)], 0.12)    # elev2 top / U3 WC top | corridor
W([(29.56, 11.1), (33.9, 11.1)], 0.12)    # corridor top | bedA / U3 bath
W([(32.35, 11.1), (32.35, 15.7)], 0.2)    # U2 bedA | U3 bath party
W([(33.9, 0), (33.9, 15.7)], 0.15)        # U3 west | corridor / west rooms
W([(13.1, 13.425), (21.3, 13.425)], 0.15)  # U1 loggia
W([(21.3, 13.425), (29.56, 13.425)], 0.15)  # U2 loggia
W([(33.9, 13.425), (42.63, 13.425)], 0.15)  # U3 loggia

# --- unit 0 ---
W([(4.625, 0), (4.625, 5.975)], 0.15)     # bed1 | living
W([(4.625, 5.975), (4.625, 9.85)], 0.0)   # kitchen open to living
W([(-1.15, 5.975), (4.625, 5.975)], 0.15)  # bed1 | kitchen
W([(4.625, 9.85), (4.625, 15.7)], 0.15)   # bed2 | hall strip
W([(-1.15, 9.85), (4.625, 9.85)], 0.15)   # kitchen | bed2
W([(4.625, 9.85), (6.25, 9.85)], 0.15)    # living | hall strip (door)
W([(6.25, 9.85), (8.6, 9.85)], 0.15)      # living | bath
W([(6.25, 9.85), (6.25, 13.425)], 0.15)   # hall strip | bath
W([(6.25, 13.425), (8.6, 13.425)], 0.15)  # bath | hall top (door)

# --- unit 1 ---
W([(13.1, 5.975), (16.075, 5.975)], 0.15)  # kitchen | hall (door)
W([(16.075, 5.975), (17.075, 5.975)], 0.0)  # dining open to hall
W([(16.075, 0), (16.075, 5.975)], 0.15)     # kitchen | dining
W([(17.075, 5.975), (17.075, 13.425)], 0.15) # living | bath/bed1 (doors)
W([(13.1, 7.925), (17.075, 7.925)], 0.0)    # hall open to living
W([(17.075, 9.425), (21.3, 9.425)], 0.15)    # bath/store | bed1
W([(19.275, 5.975), (19.275, 9.425)], 0.15)  # bath | store (door)
W([(17.075, 5.975), (21.3, 5.975)], 0.15)    # dining | bath/store

# --- unit 2 ---
W([(24.875, 0), (24.875, 5.975)], 0.15)   # living | bedB
W([(27.325, 0), (27.325, 5.975)], 0.15)   # bedB | bedC
W([(21.3, 5.975), (29.56, 5.975)], 0.15)  # bottom / middle (doors)
W([(23.475, 5.975), (23.475, 9.425)], 0.15) # kitchen | hall (door)
W([(21.3, 9.425), (27.125, 9.425)], 0.15)  # hall | bath/WC (doors)
W([(27.125, 9.425), (29.56, 9.425)], 0.0)  # hall open to dining
W([(23.0, 9.425), (23.0, 13.425)], 0.15)   # store | bath (door)
W([(25.525, 9.425), (25.525, 13.425)], 0.15) # bath | WC
W([(27.125, 9.425), (27.125, 13.425)], 0.15) # WC | dining

# --- unit 3 ---
W([(36.975, 0), (36.975, 5.975)], 0.15)   # bed1 | bed2
W([(39.675, 0), (39.675, 5.975)], 0.15)   # bed2 | bed3
W([(33.9, 5.975), (42.63, 5.975)], 0.15)  # bottom / middle (doors)
W([(35.775, 5.975), (35.775, 9.425)], 0.15) # hall strip | kitchen (door)
W([(33.9, 9.425), (35.775, 9.425)], 0.0)    # hall strip open to dining
W([(35.775, 9.425), (37.675, 9.425)], 0.15) # kitchen | dining (door)
W([(37.675, 5.975), (37.675, 13.425)], 0.15) # dining/kitchen | living (door)
W([(32.56, 7.525), (33.9, 7.525)], 0.15)    # U3 store | WC

labels = []
def L(s, t, ty, u=None):
    labels.append((s, t, ty, u))

# unit 0
L(6.6, 4.0, 'living', 0)
L(2.4, 3.0, 'bedroom', 0)
L(2.4, 7.8, 'kitchen', 0)
L(2.4, 12.5, 'bedroom', 0)
L(5.4, 12.0, 'corridor', 0)
L(7.4, 11.5, 'bathroom', 0)
L(9.6, 12.5, 'dining', 0)
# unit 1
L(15.0, 11.0, 'living', 1)
L(19.0, 11.5, 'bedroom', 1)
L(11.8, 12.5, 'bedroom', 1)
L(14.5, 3.0, 'kitchen', 1)
L(18.5, 3.0, 'dining', 1)
L(18.1, 7.8, 'bathroom', 1)
L(20.2, 7.8, 'storeroom', 1)
L(15.0, 7.0, 'corridor', 1)
L(17.0, 14.4, 'balcony', 1)
# unit 2
L(23.0, 3.0, 'living', 2)
L(26.1, 3.0, 'bedroom', 2)
L(28.4, 3.0, 'bedroom', 2)
L(30.8, 13.0, 'bedroom', 2)
L(22.4, 7.8, 'kitchen', 2)
L(26.5, 7.8, 'corridor', 2)
L(28.3, 11.5, 'dining', 2)
L(24.5, 11.5, 'bathroom', 2)
L(26.3, 11.5, 'bathroom', 2)
L(22.4, 11.5, 'storeroom', 2)
L(31.0, 1.2, 'storeroom', 2)
L(25.0, 14.4, 'balcony', 2)
# unit 3
L(35.4, 3.0, 'bedroom', 3)
L(38.3, 3.0, 'bedroom', 3)
L(41.0, 3.0, 'bedroom', 3)
L(40.0, 10.0, 'living', 3)
L(36.7, 7.8, 'kitchen', 3)
L(34.8, 7.8, 'corridor', 3)
L(35.5, 11.5, 'dining', 3)
L(33.0, 13.0, 'bathroom', 3)
L(33.2, 8.6, 'bathroom', 3)
L(33.2, 3.0, 'storeroom', 3)
L(38.0, 14.4, 'balcony', 3)
# public
L(9.3, 3.0, 'corridor', None)
L(32.0, 10.4, 'corridor', None)

doors = []
def D(s, t, w, k):
    doors.append((s, t, w, k))

# entrances
D(8.6, 7.0, 1.0, 'entrance')    # U0 -> left corridor
D(13.1, 6.9, 1.0, 'entrance')  # U1 -> stair1
D(29.56, 6.5, 1.0, 'entrance')  # U2 -> stair2
D(33.9, 10.4, 1.0, 'entrance')  # U3 -> right corridor
# corridor -> stairs
D(10.03, 7.0, 1.2, 'room')
D(30.2, 7.78, 1.2, 'room')
# unit 0
D(4.625, 3.0, 0.9, 'room')    # bed1-living
D(4.625, 12.0, 0.9, 'room')   # bed2-hall
D(5.4, 9.85, 0.9, 'room')     # living-hall
D(7.4, 13.425, 0.9, 'room')   # bath-hall
D(8.6, 14.4, 0.9, 'room')     # hall-dining
# unit 1
D(14.5, 5.975, 0.9, 'room')   # kitchen-hall
D(17.075, 8.7, 0.9, 'room')   # bath-living
D(17.075, 11.5, 0.9, 'room')  # bed1-living
D(19.275, 7.5, 0.8, 'room')   # store-bath
D(13.1, 12.0, 0.9, 'room')   # bed2-living
D(15.0, 13.425, 0.9, 'room')  # living-loggia
D(19.0, 13.425, 0.9, 'room')  # bed1-loggia
# unit 2
D(24.2, 5.975, 0.9, 'room')   # living-hall
D(26.0, 5.975, 0.9, 'room')   # bedB-hall
D(28.4, 5.975, 0.9, 'room')   # bedC-hall
D(23.475, 7.5, 0.9, 'room')   # kitchen-hall
D(24.5, 9.425, 0.9, 'room')   # bath-hall
D(26.3, 9.425, 0.8, 'room')   # WC-hall
D(23.0, 11.0, 0.8, 'room')    # store-bath
D(29.56, 13.0, 0.9, 'room')   # bedA-dining
D(29.56, 1.2, 0.8, 'room')    # store-bedC
D(28.0, 13.425, 0.9, 'room')  # dining-loggia
# unit 3
D(34.8, 5.975, 0.9, 'room')   # bed1-hall
D(38.5, 5.975, 0.9, 'room')   # bed2-living
D(41.0, 5.975, 0.9, 'room')   # bed3-living
D(35.775, 7.5, 0.9, 'room')   # hall-kitchen
D(36.7, 9.425, 0.9, 'room')   # kitchen-dining
D(37.675, 11.0, 0.9, 'room')  # dining-living
D(33.9, 13.0, 0.9, 'room')    # bath-dining
D(33.9, 8.6, 0.8, 'room')     # WC-hall
D(33.9, 3.0, 0.8, 'room')     # store-bed1
D(35.5, 13.425, 0.9, 'room')  # dining-loggia
D(40.0, 13.425, 0.9, 'room')  # living-loggia

out = {
    "facade": F,
    "walls": [{"path": [G(s, t) for s, t in pts], "thickness": th} for pts, th in walls],
    "labels": [{"at": G(s, t), "type": ty, **({"unit": u} if u is not None else {})} for s, t, ty, u in labels],
    "doors": [{"at": G(s, t), "width": w, "kind": k} for s, t, w, k in doors],
}
with open('layout.json', 'w') as f:
    json.dump(out, f)

# ---------------- self-check with shapely ----------------
outline = [[12.36, 11.12], [12.26, 11.16], [12.09, 11.23], [12.09, 11.22], [10.88, 11.73], [9.27, 12.4], [8.97, 12.53], [8.95, 12.54], [9.0, 12.65], [9.0, 12.66], [0.0, 16.42], [0.58, 17.79], [0.46, 17.84], [1.85, 21.18], [1.37, 21.37], [1.16, 21.47], [1.15, 21.45], [0.92, 21.55], [1.67, 23.34], [2.88, 26.24], [2.91, 26.23], [3.11, 26.15], [3.79, 25.86], [5.75, 30.55], [5.89, 30.49], [6.07, 30.91], [15.18, 27.11], [15.19, 27.15], [15.23, 27.13], [15.3, 27.1], [15.29, 27.06], [21.49, 24.47], [25.67, 22.72], [25.7, 22.79], [25.77, 22.76], [25.81, 22.75], [25.78, 22.68], [32.61, 19.82], [36.16, 18.34], [36.19, 18.39], [36.3, 18.34], [36.28, 18.29], [45.38, 14.48], [45.34, 14.38], [45.21, 14.07], [45.35, 14.02], [40.03, 1.3], [39.9, 1.35], [39.34, 0.0], [30.22, 3.81], [30.2, 3.75], [30.16, 3.76], [30.09, 3.79], [30.11, 3.86], [22.61, 6.99], [19.74, 8.19], [19.71, 8.12], [19.6, 8.17], [19.6, 8.18], [19.63, 8.24], [16.55, 9.53], [12.42, 11.25]]
cores = [
 [[13.08, 21.63], [15.86, 20.47], [12.69, 12.89], [12.68, 12.89], [12.12, 11.54], [11.01, 12.0], [11.06, 12.13], [11.07, 12.13], [11.63, 13.47], [11.64, 13.46], [11.81, 13.87], [11.82, 13.86], [12.59, 15.72], [11.36, 16.23], [11.36, 16.24], [10.95, 16.41], [10.94, 16.4], [10.9, 16.42]],
 [[30.83, 5.76], [28.07, 6.91], [30.27, 12.18], [31.7, 11.59], [31.7, 11.6], [32.62, 11.22], [32.62, 11.2], [33.03, 11.03]],
 [[11.5, 13.52], [10.96, 12.23], [9.49, 12.85], [10.03, 14.14]],
 [[32.68, 11.34], [32.63, 11.23], [31.71, 11.61], [31.76, 11.73], [31.58, 11.81], [32.28, 13.49], [33.74, 12.88], [33.03, 11.2]],
 [[11.29, 16.07], [11.36, 16.22], [12.23, 15.85], [12.17, 15.7], [12.4, 15.61], [11.7, 13.95], [10.21, 14.57], [10.91, 16.23]],
]
plate = Polygon(outline)
interior = plate.buffer(-F)
core_u = unary_union([Polygon(c) for c in cores])
# wall bands in local coords, then transform
def local_poly(pts):
    return Polygon([G(s, t) for s, t in pts])
bands = []
for pts, th in walls:
    ls = LineString([tuple(O + s * e1 + t * e2) for s, t in pts])
    bands.append(ls.buffer(max(th, 0.01) / 2, cap_style=2, join_style=2))
wall_u = unary_union(bands)
free = interior.difference(core_u).difference(wall_u)
comps = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
comps = [c for c in comps if c.area > 0.05]
print("components:", len(comps))
lab_pts = [(Point(G(s, t)), ty, u) for s, t, ty, u in labels]
unlabeled = []
net = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0}
corr_area = 0.0
for c in comps:
    ls = [ (ty, u) for p, ty, u in lab_pts if c.contains(p) ]
    if len(ls) == 0:
        unlabeled.append((c.area, c.centroid.x, c.centroid.y))
    elif len(ls) > 1:
        print("MULTI-LABEL component area %.2f" % c.area, ls)
    else:
        ty, u = ls[0]
        print("  %-9s u=%s area %6.2f" % (ty, u, c.area))
        if ty == 'corridor' and u is None:
            corr_area += c.area
        elif ty != 'balcony' and u is not None:
            net[u] += c.area
print("unlabeled comps:", [(round(a,2), round(x,1), round(y,1)) for a,x,y in unlabeled])
print("net areas:", {k: round(v,1) for k,v in net.items()}, "targets 120/113/109/112")
print("public corridor area %.1f  share %.2f%%" % (corr_area, 100*corr_area/plate.area))
covered = plate.area - sum(a for a,_,_ in unlabeled)
print("tiling coverage %.2f%%" % (100*covered/plate.area))
# corridor width check: erode public corridor by 0.6
for c in comps:
    ls = [(ty,u) for p,ty,u in lab_pts if c.contains(p)]
    if ls and ls[0] == ('corridor', None):
        er = c.buffer(-0.6)
        print("corridor comp area %.2f eroded parts %s" % (c.area, [round(g.area,2) for g in (er.geoms if isinstance(er, MultiPolygon) else [er]) if not g.is_empty]))
