import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = json.load(open("input.json"))
OUT = Polygon(data["outline"])
CORES = [Polygon(c["polygon"]) for c in data["cores"]]
AW = math.atan2(5.99, 15.62)
AE = math.atan2(7.44, 14.81)
def rot(ang):
    c, s = math.cos(ang), math.sin(ang)
    return np.array([[c, s], [-s, c]])
RW, RE = rot(AW), rot(AE)
def w2f(pts, R): return (R @ np.array(pts).T).T
def f2w(pts, R): return (R.T @ np.array(pts).T).T

FACADE = 0.45
walls = []
def addw(path, t):
    walls.append(([[round(float(x), 2), round(float(y), 2)] for x, y in path], t))
def addf(pts, t, which):
    addw(f2w(pts, RW if which == "W" else RE), t)

def offset_line(p, q, dist):
    p, q = np.array(p), np.array(q)
    d = (q - p) / np.linalg.norm(q - p)
    n = np.array([-d[1], d[0]])
    return p + n * dist, q + n * dist, n
A, B = (18.47, 5.21), (15.01, 12.99)
pA, pB, nA = offset_line(A, B, 0.1)
if nA[0] > 0: pA, pB, nA = offset_line(A, B, -0.1)
C, D = (20.93, 6.05), (17.45, 13.83)
pC, pD, nC = offset_line(C, D, 0.1)
if nC[0] < 0: pC, pD, nC = offset_line(C, D, -0.1)
def ext(p, q, L):
    p, q = np.array(p), np.array(q)
    d = (q - p) / np.linalg.norm(q - p)
    return p - d * L, q + d * L
sw_w = ext(pA, pB, 0.8)
sw_e = ext(pC, pD, 0.8)
addw(sw_w, 0.2); addw(sw_e, 0.2)
def stair_end_wall(p, q, sign):
    p, q = np.array(p), np.array(q)
    d = (q - p) / np.linalg.norm(q - p)
    n = np.array([-d[1], d[0]]) * sign
    m = (p + q) / 2
    inter = LineString([m, m + n * 3]).intersection(OUT.exterior)
    pt = np.array([inter.x, inter.y]) if inter.geom_type == "Point" else np.array(inter.geoms[0].coords[0])
    gap = np.linalg.norm(pt - m)
    pp, qq = ext(p + n * gap / 2, q + n * gap / 2, 0.6)
    return [pp, qq], min(0.4, max(0.12, gap - 0.05))
tw, tt = stair_end_wall(B, D, 1); addw(tw, tt)
bw, bt = stair_end_wall(A, C, -1); addw(bw, bt)

swW = w2f(sw_w, RW); swE = w2f(sw_e, RE)
def stair_u(sw, v):
    (u1, v1), (u2, v2) = sw
    return u1 + (u2 - u1) * (v - v1) / (v2 - v1)
def su_w(v): return stair_u(swW, v)
def su_e(v): return stair_u(swE, v)

labels, doors = [], []
def lab(u, v, typ, unit, which):
    p = f2w([[u, v]], RW if which == "W" else RE)[0]
    e = {"at": [round(float(p[0]), 2), round(float(p[1]), 2)], "type": typ}
    if unit is not None: e["unit"] = unit
    labels.append(e)
def door(u, v, w, kind, which):
    p = f2w([[u, v]], RW if which == "W" else RE)[0]
    doors.append({"at": [round(float(p[0]), 2), round(float(p[1]), 2)], "width": w, "kind": kind})

# ---------------- WEST (unit 0) ----------------
LOG_W = 6.05; HALL_S = 3.78; HALL_N = 5.06; NORTH = 7.3; SOUTH = -2.0
LIV_E = 11.0; B1_E = 14.8; BATH_W = 16.9; KIT_E = 17.6; HALL_W = 9.0
addf([[LOG_W, SOUTH], [LOG_W, NORTH]], 0.2, "W")
addf([[LOG_W, HALL_S], [HALL_W, HALL_S]], 0.15, "W")
addf([[LIV_E, SOUTH], [LIV_E, HALL_S]], 0.15, "W")
addf([[LIV_E, HALL_N], [LIV_E, NORTH]], 0.15, "W")
addf([[HALL_W, HALL_S], [su_w(HALL_S), HALL_S]], 0.15, "W")
addf([[HALL_W, HALL_N], [su_w(HALL_N), HALL_N]], 0.15, "W")
addf([[HALL_W, HALL_S], [HALL_W, HALL_N]], 0.15, "W")
addf([[B1_E, SOUTH], [B1_E, HALL_S]], 0.15, "W")
addf([[B1_E, 1.6], [su_w(1.6), 1.6]], 0.15, "W")
addf([[BATH_W, SOUTH], [BATH_W, 1.6]], 0.15, "W")
addf([[KIT_E, HALL_N], [KIT_E, NORTH]], 0.15, "W")
addf([[14.30, 4.78], [16.06, 4.78]], 0.12, "W")
addf([[14.30, 4.78], [14.30, HALL_N]], 0.12, "W")
addf([[16.06, 4.78], [16.06, HALL_N]], 0.12, "W")
addf([[9.46, 6.53], [9.93, 6.53]], 0.12, "W")
addf([[9.46, 6.53], [9.46, NORTH]], 0.12, "W")
addf([[9.93, 6.53], [9.93, NORTH]], 0.12, "W")
addf([[18.6, SOUTH], [18.6, 1.6]], 0.15, "W")
addf([[18.6, 0.78], [su_w(0.78), 0.78]], 0.15, "W")
lab(4.5, 2.5, "balcony", 0, "W")
lab(8.2, 1.0, "living", 0, "W")
lab(8.0, 5.6, "bedroom", 0, "W")
lab(12.8, 1.0, "bedroom", 0, "W")
lab(15.8, 2.7, "bathroom", 0, "W")
lab(15.8, -0.2, "storeroom", 0, "W")
lab(17.7, -0.2, "bathroom", 0, "W")
lab(14.0, 4.4, "corridor", 0, "W")
lab(14.0, 6.1, "kitchen", 0, "W")
door(su_w(4.4), 4.4, 1.0, "entrance", "W")
door(LOG_W, 1.0, 0.9, "room", "W")
door(10.0, HALL_N, 0.85, "room", "W")
door(10.0, HALL_S, 0.9, "room", "W")
door(12.5, HALL_S, 0.85, "room", "W")
door(15.8, HALL_S, 0.8, "room", "W")
door(B1_E, 0.0, 0.8, "room", "W")
door(17.7, 1.6, 0.75, "room", "W")
door(13.0, HALL_N, 0.9, "room", "W")

# ---------------- EAST (unit 1) ----------------
E_S = -4.7; E_N = 5.4; H_S = 1.5; H_N = 2.94; HALL_E = 30.5
B1E = 25.6; B2E = 29.2; B3E = 32.6; LOG_E = 37.2; BATH_E = 24.3
addf([[su_e(H_S), H_S], [B3E, H_S]], 0.15, "E")
addf([[su_e(H_N), H_N], [HALL_E, H_N]], 0.12, "E")
addf([[24.30, 2.62], [27.10, 2.62]], 0.12, "E")
addf([[24.30, 2.62], [24.30, H_N]], 0.12, "E")
addf([[27.10, 2.62], [27.10, H_N]], 0.12, "E")
addf([[B1E, E_S], [B1E, H_S]], 0.15, "E")
addf([[B2E, E_S], [B2E, H_S]], 0.15, "E")
addf([[B3E, E_S], [B3E, H_S]], 0.15, "E")
addf([[LOG_E, E_S], [LOG_E, E_N]], 0.2, "E")
addf([[BATH_E, H_N], [BATH_E, E_N]], 0.15, "E")
addf([[24.3, 0.0], [24.3, H_S]], 0.15, "E")
addf([[24.3, 0.0], [B1E, 0.0]], 0.15, "E")
addf([[HALL_E, H_N], [HALL_E, E_N]], 0.0, "E")
addf([[HALL_E, H_S], [HALL_E, H_N]], 0.0, "E")
addf([[HALL_E, H_N], [LOG_E, H_N]], 0.0, "E")
addf([[21.95, E_S], [21.95, H_S]], 0.15, "E")
addf([[21.95, -1.22], [su_e(-1.22), -1.22]], 0.15, "E")
addf([[21.96, 4.0], [22.28, 4.0]], 0.12, "E")
addf([[21.96, 4.0], [21.96, E_N]], 0.12, "E")
addf([[22.28, 4.0], [22.28, E_N]], 0.12, "E")
addf([[33.08, 4.24], [33.54, 4.24]], 0.12, "E")
addf([[33.08, 4.24], [33.08, E_N]], 0.12, "E")
addf([[33.54, 4.24], [33.54, E_N]], 0.12, "E")
lab(23.5, -1.0, "bedroom", 1, "E")
lab(27.3, -1.0, "bedroom", 1, "E")
lab(30.8, -1.0, "bedroom", 1, "E")
lab(34.8, -1.0, "living", 1, "E")
lab(34.0, 3.9, "dining", 1, "E")
lab(28.0, 3.9, "kitchen", 1, "E")
lab(24.9, 0.75, "bathroom", 1, "E")
lab(23.4, 3.4, "bathroom", 1, "E")
lab(26.0, 2.1, "corridor", 1, "E")
lab(38.2, 0.5, "balcony", 1, "E")
door(su_e(2.1), 2.1, 1.0, "entrance", "E")
door(23.5, H_S, 0.85, "room", "E")
door(27.3, H_S, 0.85, "room", "E")
door(29.9, H_S, 0.85, "room", "E")
door(23.0, H_N, 0.8, "room", "E")
door(24.9, H_S, 0.75, "room", "E")
door(28.5, H_N, 0.9, "room", "E")
door(LOG_E, 0.5, 0.9, "room", "E")

# extend wall ends that land on another wall's centreline to its far face (closes corner gaps)
def extend_ends(walls):
    segs = [(np.array(p), t) for p, t in walls]
    out = []
    for p, t in walls:
        p = [np.array(q, float) for q in p]
        for end in (0, -1):
            e = p[end]
            nb = p[1] if end == 0 else p[-2]
            d = (e - nb) / np.linalg.norm(e - nb)
            best = 0.0
            for q, tq in segs:
                if tq == 0 or np.array_equal(q, np.array(p)):
                    continue
                ls = LineString(q)
                if ls.distance(Point(e)) < 0.06 and ls.distance(Point(e + d * tq / 2)) < tq / 2 + 0.01:
                    best = max(best, tq / 2 - 0.005)
            if best > 0:
                p[end] = e + d * best
        out.append(([[round(float(x), 2), round(float(y), 2)] for x, y in p], t))
    return out
walls = extend_ends(walls)

# ---------------- check ----------------
def wall_poly(path, t):
    return LineString(path).buffer(max(t / 2, 0.001), cap_style=2, join_style=2)
facade_band = OUT.difference(OUT.buffer(-FACADE))
wpolys = [wall_poly(p, t) for p, t in walls]
solid = unary_union([facade_band] + wpolys + CORES)
free = OUT.difference(solid)
spaces = list(free.geoms) if free.geom_type == "MultiPolygon" else [free]
print("n spaces", len(spaces))
results, used = [], set()
for L in labels:
    pt = Point(L["at"])
    hit = [i for i, s in enumerate(spaces) if s.contains(pt)]
    if not hit:
        print("LABEL MISS", L); continue
    i = hit[0]
    if i in used: print("DOUBLE LABEL", L)
    used.add(i)
    results.append((L, spaces[i].area, i))
for L, a, i in sorted(results, key=lambda r: (r[0].get("unit", -1), r[0]["type"])):
    print(f'{L["type"]:10s} unit={L.get("unit")}  {a:6.2f}')
for i, s in enumerate(spaces):
    if i not in used and s.area > 0.05:
        print("UNLABELED", round(s.area, 3), [round(v, 2) for v in s.centroid.coords[0]])
net0 = sum(a for L, a, i in results if L.get("unit") == 0 and L["type"] != "balcony")
net1 = sum(a for L, a, i in results if L.get("unit") == 1 and L["type"] != "balcony")
print("NET unit0", round(net0, 2), "target 96")
print("NET unit1", round(net1, 2), "target 120")
covered = unary_union([solid] + [spaces[i] for i in used]).area
print("coverage", round(covered / OUT.area * 100, 2), "%")

# door connectivity
def region_of(pt):
    for i, s in enumerate(spaces):
        if s.contains(pt): return ("room", i)
    for k, c in enumerate(CORES):
        if c.contains(pt): return ("core", k)
    return None
adj = {}
for d in doors:
    pt = np.array(d["at"])
    best = None
    for p, t in walls:
        ls = LineString(p)
        if ls.distance(Point(pt)) < max(t / 2, 0.01) + 0.02:
            # local direction
            coords = np.array(p)
            seglens = np.linalg.norm(np.diff(coords, axis=0), axis=1)
            cum = np.concatenate([[0], np.cumsum(seglens)])
            s = ls.project(Point(pt))
            k = np.searchsorted(cum, s, side="right") - 1
            k = min(k, len(coords) - 2)
            dirv = coords[k + 1] - coords[k]
            dirv /= np.linalg.norm(dirv)
            best = (t, dirv)
            break
    if best is None:
        print("DOOR NOT ON WALL", d); continue
    t, dirv = best
    n = np.array([-dirv[1], dirv[0]])
    off = max(t / 2, 0.01) + 0.08
    r1, r2 = region_of(Point(pt + n * off)), region_of(Point(pt - n * off))
    if r1 is None or r2 is None:
        print("DOOR SIDE MISSING", d, r1, r2); continue
    adj.setdefault(r1, set()).add(r2)
    adj.setdefault(r2, set()).add(r1)
for p, t in walls:
    if t == 0:
        ls = LineString(p)
        for frac in (0.25, 0.5, 0.75):
            pt = ls.interpolate(frac, normalized=True)
            coords = np.array(p)
            dirv = coords[-1] - coords[0]; dirv /= np.linalg.norm(dirv)
            n = np.array([-dirv[1], dirv[0]])
            r1 = region_of(Point(np.array(pt.coords[0]) + n * 0.05))
            r2 = region_of(Point(np.array(pt.coords[0]) - n * 0.05))
            if r1 and r2:
                adj.setdefault(r1, set()).add(r2)
                adj.setdefault(r2, set()).add(r1)
start = ("core", 6)
seen = {start}
stack = [start]
while stack:
    cur = stack.pop()
    for nb in adj.get(cur, ()):
        if nb not in seen:
            seen.add(nb); stack.append(nb)
for L, a, i in results:
    if ("room", i) not in seen:
        print("UNREACHABLE", L)

fig, ax = plt.subplots(figsize=(18, 10))
ax.plot(*OUT.exterior.xy, "k-", lw=1.5)
for g in (facade_band.geoms if facade_band.geom_type == "MultiPolygon" else [facade_band]):
    ax.fill(*g.exterior.xy, color="gray", alpha=0.6)
for wp in wpolys:
    for g in (wp.geoms if wp.geom_type == "MultiPolygon" else [wp]):
        ax.fill(*g.exterior.xy, color="black")
for cp in CORES:
    ax.fill(*cp.exterior.xy, color="red", alpha=0.5)
cols = {"living": "#ffe9a8", "kitchen": "#ffd0a8", "dining": "#fff3c8", "bedroom": "#c8e6ff",
        "bathroom": "#c8f0e0", "corridor": "#eeeeee", "storeroom": "#e0d0f0", "balcony": "#d8f0c0"}
for L, a, i in results:
    s = spaces[i]
    ax.fill(*s.exterior.xy, color=cols.get(L["type"], "white"), alpha=0.7)
    ax.text(L["at"][0], L["at"][1], f'{L["type"]}\n{a:.1f}', ha="center", fontsize=7)
for d in doors:
    ax.plot(d["at"][0], d["at"][1], "b+", ms=8)
ax.set_aspect("equal"); ax.grid(alpha=0.3)
plt.savefig("plan.png", dpi=130, bbox_inches="tight")
json.dump({"facade": FACADE, "walls": [{"path": p, "thickness": t} for p, t in walls],
           "labels": labels, "doors": doors}, open("layout_draft.json", "w"), indent=1)
