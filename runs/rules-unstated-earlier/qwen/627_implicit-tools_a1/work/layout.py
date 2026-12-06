import json, itertools
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

OUTLINE = [[13.5, 34.19], [13.37, 26.97], [13.37, 26.61], [13.36, 26.48], [13.58, 26.47], [13.58, 26.45], [13.54, 23.88], [13.48, 20.59], [13.5, 20.59], [13.46, 17.87], [13.45, 17.83], [13.45, 17.37], [14.41, 17.36], [15.03, 17.35], [15.03, 16.94], [15.02, 16.94], [14.87, 8.1], [14.88, 8.1], [14.88, 7.66], [14.59, 7.67], [14.55, 5.39], [14.46, 0.0], [14.09, 0.01], [14.09, 0.0], [1.53, 0.22], [1.53, 0.24], [1.3, 0.24], [1.36, 3.55], [1.42, 6.71], [1.42, 7.14], [1.44, 8.25], [1.57, 15.74], [1.57, 16.17], [1.58, 16.49], [1.24, 16.49], [1.16, 16.5], [1.16, 17.02], [1.09, 17.02], [0.41, 17.04], [0.41, 17.03], [0.0, 17.04], [0.19, 27.95], [0.25, 31.14], [0.3, 34.4], [0.72, 34.4], [0.72, 34.39], [13.04, 34.18], [13.04, 34.2]]
P = Polygon(OUTLINE)
STAIR_A = Polygon([[5.12, 29.5], [7.85, 29.45], [7.74, 23.17], [5.01, 23.21]])
STAIR_B = Polygon([[9.13, 11.18], [9.02, 4.89], [6.31, 4.94], [6.42, 11.22], [6.51, 11.22], [6.51, 11.21], [6.52, 11.21], [6.52, 11.22]])
SHAFT = Polygon([[1.3, 16.64], [1.3, 17.02], [1.59, 17.01], [1.58, 16.64]])
CORES = [STAIR_A, STAIR_B, SHAFT]

F = 0.25
CW, CE, DY = 6.42, 7.74, 17.36
T2 = 9.05
# unit1 lower west (3.5)
u1_liv_y, u1_kit_y, u1_bath_y, u1_bed2_y = 5.4, 8.2, 10.6, 13.5
u1_hall_x, u1_bs_x = 5.2, 3.4
# unit3 lower east+south (4.5)
u3_corr_x, u3_bed2_y, u3_bed1_y = 10.4, 8.9, 13.2
u3_bath_x, u3_bath_y, u3_bed3_x = 12.2, 2.7, 9.13
# unit2 upper west (4.5)
u2_liv_x, u2_bath_y, u2_corr_x = 4.1, 19.9, 4.1
u2_kit_y, u2_bed1_y = 26.0, 29.9
# unit0 upper east (3.5)
u0_liv_y, u0_hall_y = 20.4, 21.8
u0_corr_x, u0_room_x = 9.1, 10.2
u0_bed1_y, u0_kit_y, u0_bath_y = 25.8, 28.6, 30.6
u0_wedge_y, u0_wedge2_y = 23.0, 26.0

W = []
def wall(pts, t=0.1): W.append((pts, t))

# public corridor spine (x CW..CE, y 11.2..23.19) + lower-east public landing (x CE..9.13, y 11.2..DY)
# + upper-west landing (x 5.4..CW, y 20.4..23.19) + upper-east landing (x CE..9.1, y 21.8..23.0)
wall([[CW, 11.22], [CW, 20.4]], 0.1)           # spine west (opens to upper-west landing above)
wall([[CE, DY], [CE, 21.8]], 0.1)              # spine east lower part
wall([[CE, 23.0], [CE, 23.17]], 0.1)           # spine east upper part
wall([[5.4, 20.4], [5.4, 23.19]], 0.1)         # upper-west landing west
wall([[5.4, 20.4], [CW, 20.4]], 0.1)           # upper-west landing south
wall([[CE, 21.8], [u0_corr_x, 21.8]], 0.1)     # upper-east landing south
wall([[u0_corr_x, 21.8], [u0_corr_x, u0_wedge_y]], 0.1)  # upper-east landing east
wall([[u3_bed3_x, 11.20], [u3_bed3_x, DY]], 0.1)  # landing east / unit3 west
# section demising
wall([[0.01, DY], [CW, DY]], 0.2)
wall([[CE, DY], [13.45, DY]], 0.2)
# stair A
wall([[5.01, 23.21], [5.12, 29.5]], 0.15)
wall([[5.12, 29.5], [7.85, 29.45]], 0.15)
wall([[7.85, 29.45], [7.74, 23.17]], 0.15)
wall([[5.01, 23.21], [CW, 23.19]], 0.15)
# stair B
wall([[6.31, 4.94], [6.42, 11.22]], 0.15)
wall([[6.31, 4.94], [9.02, 4.89]], 0.15)
wall([[9.02, 4.89], [9.13, 11.18]], 0.15)
wall([[CE, 11.20], [9.13, 11.18]], 0.15)
# shaft
wall([[1.3, 16.64], [1.58, 16.64], [1.59, 17.01], [1.3, 17.02]], 0.1)
# upper demising unit2/unit0
wall([[T2, 34.15], [T2, u0_wedge2_y]], 0.15)
# lower demising unit1/unit3
wall([[6.31, 0.25], [6.31, 4.94]], 0.15)

# unit1
wall([[1.55, u1_liv_y], [6.42, u1_liv_y]], 0.1)
wall([[u1_hall_x, u1_liv_y], [u1_hall_x, u1_bed2_y]], 0.1)
wall([[1.55, u1_kit_y], [u1_hall_x, u1_kit_y]], 0.1)
wall([[1.55, u1_bath_y], [u1_hall_x, u1_bath_y]], 0.1)
wall([[u1_bs_x, u1_kit_y], [u1_bs_x, u1_bath_y]], 0.1)
wall([[1.55, u1_bed2_y], [6.42, u1_bed2_y]], 0.1)

# unit3
wall([[u3_bed3_x, 0.25], [u3_bed3_x, 4.9]], 0.1)            # bed3 east
wall([[u3_corr_x, 0.25], [u3_corr_x, u3_bath_y]], 0.1)      # bath west
wall([[u3_corr_x, 4.9], [u3_corr_x, u3_bed1_y]], 0.1)       # corr east (beds)
wall([[u3_corr_x, u3_bath_y], [u3_bath_x, u3_bath_y]], 0.1) # bath top
wall([[u3_bath_x, 0.25], [u3_bath_x, 4.9]], 0.1)            # kitchen west
wall([[u3_corr_x, 4.9], [14.4, 4.9]], 0.1)                  # south strip top
wall([[u3_corr_x, u3_bed2_y], [14.7, u3_bed2_y]], 0.1)      # bed2 top
wall([[u3_bed3_x, u3_bed1_y], [14.8, u3_bed1_y]], 0.1)      # bed1 top / living bottom
wall([[u3_bed3_x, u3_bed1_y], [u3_bed3_x, DY]], 0.1)        # living west (faces landing)

# unit2
wall([[u2_liv_x, DY], [u2_liv_x, 23.19]], 0.1)
wall([[u2_liv_x, u2_bath_y], [CW, u2_bath_y]], 0.1)
wall([[0.25, 23.19], [u2_liv_x, 23.19]], 0.1)
wall([[u2_corr_x, 23.19], [u2_corr_x, 34.15]], 0.1)
wall([[0.25, u2_kit_y], [u2_corr_x, u2_kit_y]], 0.1)
wall([[0.25, u2_bed1_y], [u2_corr_x, u2_bed1_y]], 0.1)
wall([[5.12, 29.45], [5.12, 34.15]], 0.1)

# unit0
wall([[CE, u0_liv_y], [u0_room_x, u0_liv_y]], 0.1)          # living main top (west part only)
wall([[u0_room_x, u0_liv_y], [u0_room_x, u0_hall_y]], 0.1)  # hall east / living L bit west
wall([[u0_room_x, u0_hall_y], [u0_room_x, 34.15]], 0.1)     # rooms west wall
wall([[u0_room_x, u0_hall_y], [13.35, u0_hall_y]], 0.1)     # hall top / living L bit top
wall([[u0_corr_x, u0_wedge_y], [u0_corr_x, u0_wedge2_y]], 0.1)
wall([[7.74, u0_wedge_y], [u0_corr_x, u0_wedge_y]], 0.1)
wall([[7.74, u0_wedge2_y], [u0_corr_x, u0_wedge2_y]], 0.1)
wall([[u0_room_x, u0_bed1_y], [13.35, u0_bed1_y]], 0.1)
wall([[u0_room_x, u0_kit_y], [13.35, u0_kit_y]], 0.1)
wall([[u0_room_x, u0_bath_y], [13.35, u0_bath_y]], 0.1)

labels = []
def lab(x, y, t, u=None):
    d = {"at": [round(x, 2), round(y, 2)], "type": t}
    if u is not None: d["unit"] = u
    labels.append(d)

lab(7.08, 17.3, "corridor")          # public spine+landing
lab(3.8, 2.8, "living", 1)
lab(5.8, 9.0, "corridor", 1)
lab(3.0, 6.8, "kitchen", 1)
lab(4.3, 9.4, "bathroom", 1)
lab(2.4, 9.4, "storeroom", 1)
lab(3.0, 12.0, "bedroom", 1)
lab(3.5, 15.5, "bedroom", 1)
lab(9.7, 10.0, "corridor", 3)
lab(12.0, 15.2, "living", 3)
lab(12.5, 11.0, "bedroom", 3)
lab(12.5, 7.0, "bedroom", 3)
lab(7.7, 2.5, "bedroom", 3)
lab(13.4, 2.5, "kitchen", 3)
lab(11.3, 1.5, "bathroom", 3)
lab(2.0, 20.2, "living", 2)
lab(5.3, 18.6, "bathroom", 2)
lab(4.6, 27.0, "corridor", 2)
lab(2.0, 24.5, "kitchen", 2)
lab(2.0, 28.0, "bedroom", 2)
lab(2.0, 32.0, "bedroom", 2)
lab(6.3, 31.8, "bedroom", 2)
lab(10.5, 18.8, "living", 0)
lab(8.4, 21.1, "corridor", 0)
lab(11.8, 23.8, "bedroom", 0)
lab(11.8, 27.2, "kitchen", 0)
lab(11.8, 32.7, "bedroom", 0)
lab(11.8, 29.6, "bathroom", 0)
lab(8.5, 24.5, "bathroom", 0)

doors = []
def door(x, y, w=0.85, k="room"):
    doors.append({"at": [round(x, 2), round(y, 2)], "width": w, "kind": k})

door(CW, 12.2, 0.95, "entrance")     # unit1
door(u3_bed3_x, 12.0, 0.95, "entrance")  # unit3 from landing
door(5.4, 21.8, 0.95, "entrance")    # unit2 from upper-west landing
door(CE, 21.1, 0.95, "entrance")     # unit0
door(5.7, u1_liv_y); door(u1_hall_x, 6.8); door(u1_hall_x, 9.4); door(u1_hall_x, 11.8)
door(5.7, u1_bed2_y); door(2.4, u1_kit_y)
door(u3_bed3_x, 3.5); door(11.3, u3_bath_y); door(u3_bath_x, 3.8)
door(u3_corr_x, 7.0); door(u3_corr_x, 11.0); door(9.7, u3_bed1_y)
door(u2_liv_x, 21.5); door(5.3, u2_bath_y); door(u2_corr_x, 24.5)
door(u2_corr_x, 28.0); door(u2_corr_x, 32.0); door(5.12, 31.5)
door(u0_room_x, 21.1)
door(u0_room_x, 23.8); door(u0_room_x, 27.2); door(u0_room_x, 32.7); door(u0_room_x, 29.6)
door(u0_corr_x, 24.5)

def build():
    facade_band = P.difference(P.buffer(-F, join_style=2))
    bands = [LineString(pts).buffer(t / 2, cap_style=2) for pts, t in W if t > 0]
    inner = P.buffer(-F, join_style=2)
    space = inner.difference(unary_union(bands + CORES))
    cells = list(space.geoms) if space.geom_type == "MultiPolygon" else [space]
    return [c for c in cells if c.area > 1e-6], facade_band, bands

def evaluate(verbose=True):
    cells, fb, bands = build()
    assigned, problems = {}, []
    for l in labels:
        pt = Point(l["at"])
        hit = [j for j, c in enumerate(cells) if c.covers(pt)]
        if len(hit) != 1:
            problems.append(f"label {l} hits {len(hit)} cells"); continue
        j = hit[0]
        if j in assigned: problems.append(f"cell double-labelled {assigned[j]} / {l}")
        assigned[j] = l
    totals, rows = {}, []
    for j, c in enumerate(cells):
        l = assigned.get(j)
        if l is None:
            if c.area > 0.15:
                problems.append(f"unlabelled {c.area:.2f} at {tuple(round(v,2) for v in c.representative_point().coords[0])}")
            continue
        u = l.get("unit"); rows.append((u, l["type"], c.area, l["at"]))
        if u is not None: totals[u] = totals.get(u, 0) + c.area
    def near(pt, r=0.25): return {j for j, c in enumerate(cells) if c.distance(pt) < r}
    adj = {j: set() for j in range(len(cells))}
    for d in doors:
        pt = Point(d["at"])
        if not any(LineString(pts).distance(pt) <= t/2+1e-6 for pts, t in W):
            problems.append(f"door {d} not on wall")
        ns = near(pt)
        if len(ns) < 2: problems.append(f"door {d} connects {len(ns)}")
        for a, b in itertools.combinations(ns, 2): adj[a].add(b); adj[b].add(a)
    pub = [j for j, l in assigned.items() if l["type"] == "corridor" and "unit" not in l]
    seen, stack = set(pub), list(pub)
    while stack:
        for n in adj[stack.pop()]:
            if n not in seen: seen.add(n); stack.append(n)
    for j, l in assigned.items():
        if j not in seen: problems.append(f"unreachable {l}")
    if verbose:
        for u, t, na, at in sorted(rows, key=lambda r: (r[0] is None, r[0], r[1])):
            print(f"unit {u} {t:10s} {na:6.2f}  at {at}")
        print("totals:", {u: round(v, 2) for u, v in sorted(totals.items())}, "targets {0:74,1:74,2:99,3:99}")
        for p in problems: print("PROBLEM:", p)
    return cells, assigned, totals, problems

if __name__ == "__main__":
    evaluate()
