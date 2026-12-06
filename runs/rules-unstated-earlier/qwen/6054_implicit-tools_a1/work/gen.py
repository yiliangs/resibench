import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import split, unary_union, polygonize
from shapely import affinity
from analyze import DATA, outline, D, u, v, to_local, to_global

FACADE = 0.3

def g(p):
    return to_global(p)

# walls: (path_local, thickness, extend_flags) extend flags: extend first/last endpoint beyond outline then clip
W = []
def wall(pts, t, ext=(False, False)):
    W.append((pts, t, ext))

# ---- party / core walls ----
wall([[7.70, -0.5], [7.70, 13.3]], 0.20, (True, True))    # W0 unit0 | unit1/landing1/stair1
wall([[10.34, 7.48], [10.34, 13.3]], 0.20, (False, True)) # W1 stair1 right | unit1
wall([[10.60, 4.35], [10.60, 7.48]], 0.15)                # landing1 right
wall([[7.70, 4.35], [10.60, 4.35]], 0.15)                 # landing1 bottom
wall([[7.70, 7.48], [10.60, 7.48]], 0.20)                 # stair1 bottom (incl step)
wall([[7.70, 5.72], [9.24, 5.72]], 0.12)                  # elev1 bottom
wall([[9.24, 5.72], [9.24, 7.35]], 0.12)                  # elev1 right
wall([[7.70, 7.35], [9.24, 7.35]], 0.15)                  # elev1 top
wall([[16.85, -0.5], [16.85, 13.3]], 0.20, (True, True))  # W2 unit1 | unit2
wall([[25.46, 4.35], [25.46, 13.3]], 0.20, (False, True)) # W3 unit2 | landing2/stair2
wall([[24.90, -0.5], [24.90, 4.35]], 0.20, (True, False)) # W3b unit2 | unit3 (below)
wall([[24.90, 4.35], [25.46, 4.35]], 0.20)                # P23
wall([[25.46, 4.35], [28.30, 4.35]], 0.15)                # landing2 bottom
wall([[28.30, 4.35], [28.30, 7.58]], 0.15)                # landing2 right
wall([[25.46, 7.58], [28.30, 7.58]], 0.20)                # stair2 bottom (incl step)
wall([[27.99, 7.58], [27.99, 13.3]], 0.20, (False, True)) # stair2 right
wall([[25.46, 5.70], [26.95, 5.70]], 0.12)                # elev2 bottom
wall([[26.95, 5.70], [26.95, 7.36]], 0.12)                # elev2 right
wall([[25.46, 7.36], [26.95, 7.36]], 0.15)                # elev2 top

# ---- unit 0 internal ----
wall([[-0.5, 4.50], [7.70, 4.50]], 0.10, (True, False))
wall([[4.40, 4.50], [4.40, 13.3]], 0.10, (False, True))
wall([[5.70, 5.80], [7.70, 5.80]], 0.10)
wall([[5.70, 5.80], [5.70, 13.3]], 0.10, (False, True))
wall([[5.70, 8.30], [7.70, 8.30]], 0.10)
wall([[5.70, 10.05], [7.70, 10.05]], 0.10)
wall([[-0.5, 8.30], [4.40, 8.30]], 0.10, (True, False))
wall([[2.10, 10.68], [2.10, 13.3]], 0.10, (False, True))  # loggia | bed2
wall([[-0.5, 10.68], [2.10, 10.68]], 0.10, (True, False)) # loggia | bed2
wall([[4.90, -0.5], [4.90, 4.50]], 0.0, (True, False))    # living | kitchen open

# ---- unit 1 internal ----
wall([[13.30, -0.5], [13.30, 4.35]], 0.0, (True, False))  # living | kitchen open
wall([[10.60, 4.35], [12.65, 4.35]], 0.0)                 # living | hall open
wall([[12.65, 4.35], [16.85, 4.35]], 0.10)                # kitchen | bath
wall([[12.65, 4.35], [12.65, 6.30]], 0.10)                # hall | bath
wall([[15.05, 4.35], [15.05, 6.30]], 0.10)                # bath | WC
wall([[12.65, 6.30], [16.85, 6.30]], 0.10)                # bath/WC | hall2
wall([[10.34, 7.60], [16.85, 7.60]], 0.10)                # hall | beds
wall([[13.95, 7.60], [13.95, 13.3]], 0.10, (False, True)) # bed1 | bed2

# ---- unit 2 internal ----
wall([[21.80, -0.5], [21.80, 4.35]], 0.0, (True, False))  # living | kitchen open
wall([[16.85, 4.35], [24.90, 4.35]], 0.10)
wall([[20.45, 4.35], [20.45, 8.20]], 0.10)                # bed1 | bath/WC
wall([[23.50, 4.35], [23.50, 6.65]], 0.10)                # bath | hall
wall([[23.50, 6.65], [23.50, 8.20]], 0.10)                # WC | connector
wall([[20.45, 6.65], [23.50, 6.65]], 0.10)                # bath | WC
wall([[16.85, 8.20], [23.50, 8.20]], 0.10)                # bed1/WC | branch
wall([[16.85, 9.50], [25.46, 9.50]], 0.10)                # branch | bed2/bed3
wall([[21.05, 9.50], [21.05, 13.3]], 0.10, (False, True)) # bed2 | bed3

# ---- unit 3 internal ----
wall([[30.40, -0.5], [30.40, 4.35]], 0.0, (True, False))  # living | dining open
wall([[33.00, -0.5], [33.00, 4.35]], 0.0, (True, False))  # dining | kitchen open
wall([[33.95, 4.35], [36.3, 4.35]], 0.0, (False, True))   # kitchen | corridor open
wall([[28.30, 4.35], [33.95, 4.35]], 0.10)
wall([[31.65, 4.35], [31.65, 7.57]], 0.10)                # bed1 | bath/WC
wall([[33.95, 4.35], [33.95, 7.57]], 0.10)                # bath/WC | corridor
wall([[31.65, 6.30], [33.95, 6.30]], 0.10)                # bath | WC
wall([[27.99, 7.57], [33.95, 7.57]], 0.10)                # middle | branch
wall([[27.99, 8.90], [36.3, 8.90]], 0.10, (False, True))  # branch | bed2/bed3
wall([[31.35, 8.90], [31.35, 13.3]], 0.10, (False, True)) # bed2 | bed3

# ---- labels (local) ----
L = []
def lab(p, t, unit=None):
    L.append((p, t, unit))

lab([9.9, 5.0], "corridor")
lab([26.3, 5.0], "corridor")
# unit 0
lab([2.6, 2.4], "living", 0)
lab([6.3, 2.4], "kitchen", 0)
lab([2.3, 6.4], "bedroom", 0)
lab([2.3, 10.4], "bedroom", 0)
lab([6.7, 7.0], "bathroom", 0)
lab([6.7, 9.2], "storeroom", 0)
lab([6.7, 11.3], "bathroom", 0)
lab([5.0, 5.1], "corridor", 0)
lab([1.15, 11.6], "balcony", 0)
# unit 1
lab([10.5, 2.3], "living", 1)
lab([15.0, 2.3], "kitchen", 1)
lab([13.8, 5.3], "bathroom", 1)
lab([15.9, 5.3], "bathroom", 1)
lab([11.6, 6.5], "corridor", 1)
lab([12.1, 10.0], "bedroom", 1)
lab([15.4, 10.0], "bedroom", 1)
# unit 2
lab([19.3, 2.3], "living", 2)
lab([23.3, 2.3], "kitchen", 2)
lab([18.6, 6.3], "bedroom", 2)
lab([22.0, 5.5], "bathroom", 2)
lab([22.0, 7.4], "bathroom", 2)
lab([24.4, 5.5], "corridor", 2)
lab([19.0, 11.0], "bedroom", 2)
lab([23.2, 11.0], "bedroom", 2)
# unit 3
lab([27.7, 2.3], "living", 3)
lab([31.7, 2.3], "dining", 3)
lab([34.2, 2.3], "kitchen", 3)
lab([30.0, 6.0], "bedroom", 3)
lab([32.8, 5.3], "bathroom", 3)
lab([32.8, 6.9], "bathroom", 3)
lab([34.7, 6.5], "corridor", 3)
lab([29.7, 10.7], "bedroom", 3)
lab([33.4, 10.7], "bedroom", 3)

# ---- doors (local) ----
DR = []
def door(p, w, k):
    DR.append((p, w, k))

door([7.70, 5.0], 0.95, "entrance")
door([9.5, 4.35], 0.95, "entrance")
door([25.46, 5.0], 0.95, "entrance")
door([26.5, 4.35], 0.95, "entrance")
door([9.9, 7.48], 1.0, "room")     # stair 1
door([27.5, 7.58], 1.0, "room")    # stair 2
door([8.5, 5.72], 0.9, "room")     # elev 1
door([26.2, 5.70], 0.9, "room")    # elev 2
# unit 0
door([6.6, 4.50], 0.9, "room")
door([4.40, 5.4], 0.8, "room")
door([4.40, 9.5], 0.8, "room")
door([5.70, 7.0], 0.8, "room")
door([5.70, 9.2], 0.8, "room")
door([5.70, 11.3], 0.8, "room")
door([2.10, 11.5], 0.8, "room")   # bed2 -> loggia
# unit 1
door([12.65, 5.3], 0.8, "room")
door([15.9, 6.30], 0.8, "room")
door([13.2, 7.60], 0.8, "room")
door([15.4, 7.60], 0.8, "room")
# unit 2
door([24.3, 4.35], 0.9, "room")
door([23.50, 5.3], 0.8, "room")
door([22.0, 8.20], 0.8, "room")
door([18.6, 8.20], 0.8, "room")
door([19.0, 9.50], 0.8, "room")
door([23.2, 9.50], 0.8, "room")
# unit 3
door([30.0, 7.57], 0.8, "room")
door([33.95, 5.3], 0.8, "room")
door([33.95, 6.9], 0.8, "room")
door([29.7, 8.90], 0.8, "room")
door([33.4, 8.90], 0.8, "room")

# ================= build & check =================
interior = outline.buffer(-FACADE, join_style=2)
cores = [Polygon(c["polygon"]) for c in DATA["cores"]]

def clip_line(pts, ext):
    p0, p1 = np.array(pts[0], float), np.array(pts[-1], float)
    d = p1 - p0; d /= np.linalg.norm(d)
    if ext[0]: p0 = p0 - d * 1.0
    if ext[1]: p1 = p1 + d * 1.0
    line = LineString([to_global(p0), to_global(p1)])
    inter = line.intersection(outline)
    return inter

wall_solids = []
zero_lines = []
walls_out = []
for pts, t, ext in W:
    ln = clip_line(pts, ext)
    if ln.is_empty:
        print("EMPTY WALL", pts); continue
    if ln.geom_type == "MultiLineString":
        ln = max(ln.geoms, key=lambda x: x.length)
    gp = [[round(x, 2), round(y, 2)] for x, y in ln.coords]
    walls_out.append({"path": gp, "thickness": t})
    gl = LineString(gp)
    if t > 0:
        wall_solids.append(gl.buffer(t / 2 + 0.001, cap_style=2, join_style=2))
    else:
        zero_lines.append(gl)

block = unary_union(wall_solids + cores)
free = interior.difference(block)
cells = []
for poly in (free.geoms if free.geom_type == "MultiPolygon" else [free]):
    if poly.area < 0.02:
        continue
    parts = [poly]
    for zl in zero_lines:
        nxt = []
        for p in parts:
            if p.intersects(zl):
                try:
                    r = split(p, zl)
                    nxt.extend([q for q in r.geoms if q.area > 0.02])
                except Exception:
                    nxt.append(p)
            else:
                nxt.append(p)
        parts = nxt
    cells.extend(parts)

labels_out = []
assign = {}
used = set()
for p, t, unit in L:
    gp = g(p)
    pt = Point(gp)
    hit = [i for i, c in enumerate(cells) if c.contains(pt)]
    if len(hit) != 1:
        print("LABEL PROBLEM", p, t, unit, "hits:", len(hit))
        continue
    i = hit[0]
    if i in used:
        print("DUPLICATE CELL LABEL", p, t, unit)
    used.add(i)
    assign[i] = (t, unit)
    labels_out.append({"at": gp, "type": t, **({"unit": unit} if unit is not None else {})})

print("\n--- unlabelled cells ---")
for i, c in enumerate(cells):
    if i not in used:
        cen = c.representative_point()
        print("area %.3f at local %s" % (c.area, [round(x, 2) for x in to_local([cen.x, cen.y])]))

print("\n--- unit areas ---")
sums = {}
for i, (t, unit) in assign.items():
    if unit is not None and t != "balcony":
        sums.setdefault(unit, []).append((t, cells[i].area))
for unit in sorted(sums):
    tot = sum(a for _, a in sums[unit])
    tgt = DATA["programme"][unit]["net_area"]
    print("unit %d: net %.2f target %d  (%+.1f%%)" % (unit, tot, tgt, 100 * (tot - tgt) / tgt))
    for t, a in sorted(sums[unit]):
        print("   %-10s %.2f" % (t, a))
pub = sum(cells[i].area for i, (t, un) in assign.items() if un is None)
print("public corridor total: %.2f" % pub)

# door checks: point must lie on a wall centreline; opening must connect two cells
print("\n--- door checks ---")
doors_out = []
allw = [LineString(w["path"]) for w in walls_out]
for p, w, k in DR:
    gp = g(p)
    pt = Point(gp)
    on = [i for i, ln in enumerate(allw) if ln.distance(pt) < 0.03]
    if not on:
        print("DOOR NOT ON WALL", p, k)
    # find cells on either side
    i = on[0]
    ln = allw[i]
    # direction of wall at nearest point
    d = ln.project(pt)
    a = ln.interpolate(max(0, d - 0.05)); b = ln.interpolate(min(ln.length, d + 0.05))
    dx, dy = b.x - a.x, b.y - a.y
    n = np.array([-dy, dx]); n /= np.linalg.norm(n)
    t = W[i][1] if i < len(W) else 0.1
    off = max(t / 2 + 0.03, 0.08)
    s1 = Point(gp[0] + n[0] * off, gp[1] + n[1] * off)
    s2 = Point(gp[0] - n[0] * off, gp[1] - n[1] * off)
    c1 = [j for j, c in enumerate(cells) if c.contains(s1)]
    c2 = [j for j, c in enumerate(cells) if c.contains(s2)]
    n1 = assign.get(c1[0]) if c1 else None
    n2 = assign.get(c2[0]) if c2 else None
    if not c1 or not c2:
        print("DOOR SIDE MISSING", p, k, n1, n2)
    doors_out.append({"at": gp, "width": w, "kind": k})

# ---- connectivity check ----
import itertools
adj = {i: set() for i in range(len(cells))}
def cell_at(pt):
    for j, c in enumerate(cells):
        if c.contains(pt):
            return j
    return None
# door edges
for p, w, k in DR:
    gp = g(p); pt = Point(gp)
    on = [i for i, ln in enumerate(allw) if ln.distance(pt) < 0.03]
    if not on: continue
    ln = allw[on[0]]; d = ln.project(pt)
    a = ln.interpolate(max(0, d-0.05)); b = ln.interpolate(min(ln.length, d+0.05))
    dx, dy = b.x-a.x, b.y-a.y; n = np.array([-dy, dx]); n /= np.linalg.norm(n)
    t = W[on[0]][1]; off = max(t/2+0.03, 0.08)
    c1 = cell_at(Point(gp[0]+n[0]*off, gp[1]+n[1]*off))
    c2 = cell_at(Point(gp[0]-n[0]*off, gp[1]-n[1]*off))
    if c1 is not None and c2 is not None:
        adj[c1].add(c2); adj[c2].add(c1)
# open-plan (zero wall) edges
for zl in zero_lines:
    zlen = zl.length
    for f in np.linspace(0.05, 0.95, 25):
        p = zl.interpolate(f, normalized=True)
        a = zl.interpolate(max(0, f*zlen-0.05)); b = zl.interpolate(min(zlen, f*zlen+0.05))
        dx, dy = b.x-a.x, b.y-a.y
        if dx == 0 and dy == 0: continue
        n = np.array([-dy, dx]); n /= np.linalg.norm(n)
        c1 = cell_at(Point(p.x+n[0]*0.06, p.y+n[1]*0.06))
        c2 = cell_at(Point(p.x-n[0]*0.06, p.y-n[1]*0.06))
        if c1 is not None and c2 is not None:
            adj[c1].add(c2); adj[c2].add(c1)

def reach(start):
    seen = {start}; stack = [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    return seen

print("\n--- connectivity ---")
# entrance door unit-side cell per unit
ent = {0: [7.70, 5.0], 1: [9.5, 4.35], 2: [25.46, 5.0], 3: [26.5, 4.35]}
for unit, ep in ent.items():
    gp = g(ep); pt = Point(gp)
    on = [i for i, ln in enumerate(allw) if ln.distance(pt) < 0.03]
    ln = allw[on[0]]; d = ln.project(pt)
    a = ln.interpolate(max(0, d-0.05)); b = ln.interpolate(min(ln.length, d+0.05))
    dx, dy = b.x-a.x, b.y-a.y; n = np.array([-dy, dx]); n /= np.linalg.norm(n)
    t = W[on[0]][1]; off = max(t/2+0.03, 0.08)
    sides = [cell_at(Point(gp[0]+n[0]*off, gp[1]+n[1]*off)), cell_at(Point(gp[0]-n[0]*off, gp[1]-n[1]*off))]
    uc = [s for s in sides if s is not None and assign.get(s, (None, None))[1] == unit]
    if not uc:
        print("unit", unit, "no entrance side found"); continue
    r = reach(uc[0])
    missing = [i for i, (tt, uu) in assign.items() if uu == unit and i not in r]
    print("unit", unit, "rooms reachable:", "ALL" if not missing else ["%s@%s" % (assign[i][0], [round(x,1) for x in to_local([cells[i].representative_point().x, cells[i].representative_point().y])]) for i in missing])

def jl_len(zl):
    return zl.length

out = {"facade": FACADE, "walls": walls_out, "labels": labels_out, "doors": doors_out}
with open("/home/agent/work/layout.json", "w") as f:
    json.dump(out, f)
cell_dump = []
for i, c in enumerate(cells):
    t, un = assign.get(i, (None, None))
    cell_dump.append({"type": t, "unit": un, "poly": [[round(x,3), round(y,3)] for x, y in c.exterior.coords]})
json.dump(cell_dump, open("/home/agent/work/cells.json", "w"))
print("\nwrote layout.json: %d walls, %d labels, %d doors" % (len(walls_out), len(labels_out), len(doors_out)))
