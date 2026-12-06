import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

S2 = math.sqrt(2.0)

def ab_to_xy(a, b):
    return (round((a - b) / S2, 2), round((a + b) / S2, 2))

def xy_to_ab(x, y):
    return ((x + y) / S2, (y - x) / S2)

outline = [[0.0, 14.13], [1.08, 15.2], [0.44, 15.84], [0.73, 16.13], [1.27, 15.6], [4.51, 18.84], [3.68, 19.67], [3.79, 19.78], [3.8, 19.76], [5.09, 21.05], [4.56, 21.57], [4.69, 21.71], [11.51, 14.89], [15.27, 18.65], [15.48, 18.45], [18.27, 15.65], [18.45, 15.48], [18.65, 15.28], [15.39, 12.01], [14.89, 11.51], [15.08, 11.32], [15.33, 11.08], [19.56, 6.84], [19.5, 6.77], [19.49, 6.77], [18.32, 5.6], [18.15, 5.42], [18.6, 4.97], [18.64, 4.93], [18.82, 4.75], [18.95, 4.62], [15.61, 1.27], [16.14, 0.73], [15.85, 0.44], [15.21, 1.08], [14.14, 0.0], [7.05, 7.09], [6.92, 7.21]]
cores = [
    {"type": "shaft", "polygon": [[17.96, 14.99], [14.99, 17.96], [15.39, 18.36], [18.36, 15.39]]},
    {"type": "elevator", "polygon": [[14.82, 13.7], [13.7, 14.82], [14.96, 16.08], [16.08, 14.96]]},
    {"type": "staircase", "polygon": [[13.48, 14.92], [12.72, 15.68], [14.96, 17.93], [17.93, 14.96], [15.88, 12.9], [15.12, 13.66], [16.27, 14.82], [16.41, 14.96], [14.97, 16.41], [14.82, 16.26]]},
]

poly = Polygon(outline)
print("plate area", poly.area)
for c in cores:
    cp = Polygon(c["polygon"])
    a1, b1 = xy_to_ab(*c["polygon"][0])
    print(c["type"], "area", round(cp.area, 2), "valid", cp.is_valid)

FAC = 0.3
interior = poly.buffer(-FAC, join_style="mitre")
core_union = unary_union([Polygon(c["polygon"]) for c in cores])
free = interior.difference(core_union)
print("interior", interior.area, "free (minus cores)", free.area)

# walls in (a,b) frame: (path, thickness)
walls_ab = [
    ([(9.99, -0.26), (16.86, -0.26)], 0.2),          # demising
    ([(16.86, -9.0), (16.86, 11.31)], 0.2),          # units / public corridor
    ([(14.24, -0.26), (14.24, 10.13)], 0.12),        # u0 row
    ([(14.24, -10.13), (14.24, -0.26)], 0.12),       # u1 row
    ([(14.24, 1.36), (16.86, 1.36)], 0.12),          # u0 hall/bed1
    ([(14.24, 5.56), (16.86, 5.56)], 0.12),          # u0 bed1/bath
    ([(14.24, 7.96), (16.86, 7.96)], 0.12),          # u0 bath/store
    ([(9.99, 1.8), (14.24, 1.8)], 0.0),              # u0 kitchen/living open
    ([(9.99, 6.66), (14.24, 6.66)], 0.12),           # u0 living/bed2
    ([(14.24, -1.96), (16.86, -1.96)], 0.12),        # u1 hall/bed1
    ([(14.24, -6.16), (16.86, -6.16)], 0.12),        # u1 bed1/bath
    ([(14.24, -7.96), (16.86, -7.96)], 0.12),        # u1 bath/store
    ([(9.99, -2.45), (14.24, -2.45)], 0.0),          # u1 kitchen/living open
    ([(9.99, -6.96), (14.24, -6.96)], 0.12),         # u1 living/bed2
]

labels_ab = [
    (12.2, 0.9, "kitchen", 0),
    (12.2, 4.3, "living", 0),
    (12.2, 8.3, "bedroom", 0),
    (15.6, 0.5, "corridor", 0),
    (15.6, 3.4, "bedroom", 0),
    (15.6, 6.7, "bathroom", 0),
    (15.6, 8.9, "storeroom", 0),
    (12.2, -1.4, "kitchen", 1),
    (12.2, -4.7, "living", 1),
    (12.2, -8.4, "bedroom", 1),
    (15.6, -1.1, "corridor", 1),
    (15.6, -4.0, "bedroom", 1),
    (15.6, -7.0, "bathroom", 1),
    (15.6, -8.9, "storeroom", 1),
    (17.8, 0.0, "corridor", None),
]

doors_ab = [
    (16.86, 0.5, 1.0, "entrance"),
    (16.86, -1.1, 1.0, "entrance"),
    (15.6, 1.36, 0.8, "room"),
    (14.24, 0.5, 0.8, "room"),
    (12.2, 6.66, 0.8, "room"),
    (15.6, 5.56, 0.8, "room"),
    (14.24, 8.9, 0.8, "room"),
    (15.6, -1.96, 0.8, "room"),
    (14.24, -1.1, 0.8, "room"),
    (12.2, -6.96, 0.8, "room"),
    (15.6, -6.16, 0.8, "room"),
    (14.24, -8.9, 0.8, "room"),
]

walls = [{"path": [list(ab_to_xy(a, b)) for a, b in p], "thickness": t} for p, t in walls_ab]
labels = [{"at": list(ab_to_xy(a, b)), "type": ty, **({"unit": u} if u is not None else {})} for a, b, ty, u in labels_ab]
doors = [{"at": list(ab_to_xy(a, b)), "width": w, "kind": k} for a, b, w, k in doors_ab]

layout = {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}

# ---- check ----
wb = []
for w in walls:
    ls = LineString(w["path"])
    t = w["thickness"]
    wb.append(ls.buffer(max(t / 2, 0.004), cap_style="flat", join_style="mitre"))
wunion = unary_union(wb)
spaces = free.difference(wunion)
comps = list(spaces.geoms) if isinstance(spaces, MultiPolygon) else [spaces]
comps = [c for c in comps if c.area > 0.02]
print("n spaces", len(comps))

def comp_at(pt):
    p = Point(pt)
    for i, c in enumerate(comps):
        if c.contains(p):
            return i
    return None

net = {0: 0.0, 1: 0.0}
label_comp = {}
for lab in labels:
    i = comp_at(lab["at"])
    if i is None:
        print("LABEL IN WALL/OUTSIDE:", lab)
        continue
    label_comp[i] = lab
    c = comps[i]
    u = lab.get("unit")
    print(f'{lab["type"]:9s} unit={u} area={c.area:6.2f} at={lab["at"]}')
    if u is not None:
        net[u] += c.area
print("net areas:", {k: round(v, 2) for k, v in net.items()}, "targets 62 / 58")
unlabeled = [(i, round(c.area, 2)) for i, c in enumerate(comps) if i not in label_comp]
print("unlabeled spaces:", unlabeled, "total", round(sum(a for _, a in unlabeled), 2))

# door connectivity
import collections
adj = collections.defaultdict(set)
for d in doors:
    p = Point(d["at"])
    # find wall containing point
    best = None
    for w in walls:
        ls = LineString(w["path"])
        if ls.distance(p) < 0.02:
            best = w
            break
    if best is None:
        print("DOOR NOT ON WALL:", d)
        continue
    ls = LineString(best["path"])
    # tangent
    segs = list(ls.coords)
    tan = None
    for i in range(len(segs) - 1):
        l = LineString([segs[i], segs[i + 1]])
        if l.distance(p) < 0.02:
            dx = segs[i + 1][0] - segs[i][0]
            dy = segs[i + 1][1] - segs[i][1]
            n = math.hypot(dx, dy)
            tan = (dx / n, dy / n)
            break
    nx, ny = -tan[1], tan[0]
    off = best["thickness"] / 2 + 0.06
    i1 = comp_at((d["at"][0] + nx * off, d["at"][1] + ny * off))
    i2 = comp_at((d["at"][0] - nx * off, d["at"][1] - ny * off))
    if i1 is None or i2 is None or i1 == i2:
        print("DOOR BAD:", d, i1, i2)
        continue
    adj[i1].add(i2)
    adj[i2].add(i1)
    # door fits within wall segment extent? check opening endpoints inside wall buffer
    w = d["width"] / 2
    e1 = Point(d["at"][0] + tan[0] * w, d["at"][1] + tan[1] * w)
    e2 = Point(d["at"][0] - tan[0] * w, d["at"][1] - tan[1] * w)
    if not (wunion.contains(e1) and wunion.contains(e2)):
        print("DOOR OVERFLOWS WALL:", d)

# open-plan zero thickness adjacency (kitchen-living)
for p, t in walls_ab:
    if t == 0:
        ls = LineString([ab_to_xy(a, b) for a, b in p])
        dx = ls.coords[1][0] - ls.coords[0][0]
        dy = ls.coords[1][1] - ls.coords[0][1]
        n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        mid = ls.interpolate(0.5, normalized=True)
        i1 = comp_at((mid.x + nx * 0.06, mid.y + ny * 0.06))
        i2 = comp_at((mid.x - nx * 0.06, mid.y - ny * 0.06))
        adj[i1].add(i2); adj[i2].add(i1)

# connectivity per unit
for u in (0, 1):
    ids = [i for i, l in label_comp.items() if l.get("unit") == u]
    start = ids[0]
    seen = {start}
    stack = [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    missing = [label_comp[i] for i in ids if i not in seen]
    print(f"unit {u} connected: {not missing}", missing if missing else "")

# public corridor touches staircase?
pub = [i for i, l in label_comp.items() if l["type"] == "corridor" and "unit" not in l]
stair = Polygon(cores[2]["polygon"])
for i in pub:
    print("public corridor touches stair:", comps[i].distance(stair) < 0.01,
          "shared len:", round(comps[i].intersection(stair.buffer(0.01)).area, 2))
    # entrance doors connect to public corridor?
ent_ok = []
for d in doors:
    if d["kind"] == "entrance":
        p = Point(d["at"])
        found = False
        for i in pub:
            if comps[i].distance(p) < 0.2:
                found = True
        ent_ok.append(found)
print("entrances adjacent public corridor:", ent_ok)

with open("/home/agent/work/layout.json", "w") as f:
    json.dump(layout, f)
print("written layout.json")
