import json, math, itertools
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
import shapely

d = json.load(open("/home/agent/work/input.json"))
OUT = Polygon(d["outline"])
CORES = [Polygon(c["polygon"]) for c in d["cores"]]
FAC = 0.25
USABLE = OUT.buffer(-FAC, join_style=2)

def mk(deg, ox, oy):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    R = np.array([[c, -s], [s, c]])
    def f(x, y):
        p = R @ np.array([x, y]) + np.array([ox, oy])
        return (float(p[0]), float(p[1]))
    return f
W = mk(4.5, 2.6, 2.0)
S = mk(2.4, 4.0, 2.0)

rooms = []   # (unit_or_None, type, polygon_pts)
def R(unit, typ, pts):
    rooms.append([unit, typ, pts])

# ---------------- WEST WING ----------------
# U_a unit2 3.5
R(2, "living",   [W(0.3,3.6), W(6.6,3.6), W(6.6,7.0), W(0.3,7.0)])
R(2, "kitchen",  [W(0.3,-0.4), W(3.4,-0.4), W(3.4,3.6), W(0.3,3.6)])
R(2, "bedroom",  [W(3.4,-0.4), W(6.6,-0.4), W(6.6,3.6), W(3.4,3.6)])
R(2, "bedroom",  [W(6.6,-0.4), W(9.9,-0.4), W(9.9,3.4), W(6.6,3.4)])
R(2, "bathroom", [W(6.6,3.4), W(9.9,3.4), W(9.9,5.2), W(6.6,5.2)])
R(2, "corridor", [W(6.6,5.2), W(9.9,5.2), W(9.9,7.0), W(6.6,7.0)])
# U_b unit0 3.5
R(0, "living",   [W(0.3,10.4), W(7.6,10.4), W(7.6,15.0), W(0.3,15.0)])
R(0, "kitchen",  [W(0.3,7.0), W(3.6,7.0), W(3.6,10.4), W(0.3,10.4)])
R(0, "bedroom",  [W(3.6,7.0), W(7.6,7.0), W(7.6,10.4), W(3.6,10.4)])
R(0, "bedroom",  [W(7.6,7.0), W(9.9,7.0), W(9.9,10.4), W(7.6,10.4)])
R(0, "bathroom", [W(7.6,10.4), W(9.9,10.4), W(9.9,12.6), W(7.6,12.6)])
R(0, "corridor", [W(7.6,12.6), W(9.9,12.6), W(9.9,15.0), W(7.6,15.0)])
# U_c unit5 4.5
R(5, "living",   [W(0.3,18.7), W(7.6,18.7), W(7.6,23.3), W(0.3,23.3)])
R(5, "kitchen",  [W(0.3,15.0), W(3.6,15.0), W(3.6,18.7), W(0.3,18.7)])
R(5, "bedroom",  [W(3.6,15.0), W(7.6,15.0), W(7.6,18.7), W(3.6,18.7)])
R(5, "bedroom",  [W(7.6,15.0), W(9.9,15.0), W(9.9,18.7), W(7.6,18.7)])
R(5, "bathroom", [W(7.6,18.7), W(9.9,18.7), W(9.9,20.9), W(7.6,20.9)])
R(5, "corridor", [W(7.6,20.9), W(9.9,20.9), W(9.9,24.7), W(7.6,24.7)])
R(5, "bedroom",  [W(6.71,24.7), W(9.9,24.7), W(9.9,27.4), W(6.71,27.4)])
# U_d unit6 3.5
R(6, "living",   [W(0.3,29.6), W(7.0,29.6), W(7.0,34.7), W(0.3,34.7)])
R(6, "kitchen",  [W(7.0,30.6), W(11.5,30.6), W(11.5,34.7), W(7.0,34.7)])
R(6, "bedroom",  [W(9.9,23.3), W(11.5,23.3), W(11.5,30.6), W(9.3,30.6), W(9.3,27.4), W(9.9,27.4)])
R(6, "bathroom", [W(7.0,27.4), W(9.3,27.4), W(9.3,30.6), W(7.0,30.6)])
R(6, "corridor", [W(4.6,27.4), W(7.0,27.4), W(7.0,29.6), W(4.6,29.6)])
R(6, "bedroom",  [W(0.3,27.4), W(4.6,27.4), W(4.6,29.6), W(0.3,29.6)])
# public corridor west
R(None, "corridor", [W(9.9,10.0), W(11.5,10.0), W(11.5,23.3), W(9.9,23.3)])
R(None, "corridor", [W(0.3,23.3), W(6.71,23.3), W(6.71,25.0), W(0.3,25.0)])
R(None, "corridor", [W(6.71,23.3), W(7.6,23.3), W(7.6,24.7), W(6.71,24.7)])

# ---------------- SOUTH WING ----------------
# U_e unit4 3.5  (corner)
R(4, "corridor", [W(9.9,5.0), W(9.9,7.0), S(11.4,7.45), S(11.4,5.0)])
R(4, "bathroom", [W(9.9,2.8), W(9.9,5.0), S(11.4,5.0), S(11.4,2.8)])
R(4, "bedroom",  [W(9.9,-0.4), W(9.9,2.8), S(11.4,2.8), S(13.7,2.8), S(13.7,-2.0), S(11.0,-2.0)])
R(4, "living",   [S(11.4,5.0), S(17.2,5.0), S(17.2,7.45), S(11.4,7.45)])
R(4, "kitchen",  [S(11.4,2.8), S(13.7,2.8), S(13.7,5.0), S(11.4,5.0)])
R(4, "bedroom",  [S(13.7,-2.0), S(17.2,-2.0), S(17.2,5.0), S(13.7,5.0)])
# U_f unit1 3.5
R(1, "corridor", [S(21.9,5.0), S(25.2,5.0), S(25.2,7.8), S(24.36,7.8), S(24.36,9.31), S(21.9,9.31)])
R(1, "bathroom", [S(21.9,2.8), S(25.2,2.8), S(25.2,5.0), S(21.9,5.0)])
R(1, "bedroom",  [S(19.6,-2.0), S(27.15,-2.0), S(27.15,3.48), S(25.2,3.48), S(25.2,2.8), S(19.6,2.8)])
R(1, "living",   [S(17.2,5.0), S(21.9,5.0), S(21.9,7.45), S(17.2,7.45)])
R(1, "kitchen",  [S(19.6,2.8), S(21.9,2.8), S(21.9,5.0), S(19.6,5.0)])
R(1, "bedroom",  [S(17.2,-2.0), S(19.6,-2.0), S(19.6,5.0), S(17.2,5.0)])
# U_g unit3 3.5 (east)
R(3, "corridor", [S(25.2,5.0), S(29.6,5.0), S(29.6,7.4), S(25.2,7.4)])
R(3, "bedroom",  [S(27.15,7.4), S(29.6,7.4), S(29.6,11.95), S(24.36,11.95), S(24.36,9.31), S(27.15,9.31)])
R(3, "bathroom", [S(29.6,7.4), S(32.0,7.4), S(32.0,9.6), S(29.6,9.6)])
R(3, "bedroom",  [S(29.6,9.6), S(34.4,9.6), S(34.4,11.95), S(29.6,11.95)])
R(3, "living",   [S(27.15,-2.0), S(32.0,-2.0), S(32.0,5.0), S(34.4,5.0), S(34.4,9.6),
                  S(32.0,9.6), S(32.0,7.4), S(29.6,7.4), S(29.6,5.0), S(27.15,5.0)])
R(3, "kitchen",  [S(32.0,-2.0), S(34.4,-2.0), S(34.4,5.0), S(32.0,5.0)])

open_pairs = {(2,"living","kitchen"), (0,"living","kitchen"), (5,"living","kitchen"),
              (6,"living","kitchen"), (4,"living","kitchen"), (1,"living","kitchen"),
              (3,"living","kitchen")}

# build polygons clipped
polys = []
for unit, typ, pts in rooms:
    p = Polygon(pts)
    if not p.is_valid: p = p.buffer(0)
    p = p.intersection(USABLE)
    for c in CORES: p = p.difference(c)
    polys.append([unit, typ, p])

# walls from shared edges
def edges_of(p):
    out = []
    geoms = p.geoms if isinstance(p, MultiPolygon) else [p]
    for g in geoms:
        cs = list(g.exterior.coords)
        for a, b in zip(cs, cs[1:]):
            out.append((a, b))
    return out

def key(a, b):
    a = (round(a[0],2), round(a[1],2)); b = (round(b[0],2), round(b[1],2))
    return (a, b) if a <= b else (b, a)

def wl(f, a, b, th):
    walls.append({"path": [list(f(*a)), list(f(*b))], "thickness": th})
walls = []
# ---- west wing ----
wl(W, (6.6,-0.4), (6.6,7.0), 0.15)
wl(W, (3.4,0.4), (3.4,3.6), 0.1)
wl(W, (9.9,-0.4), (9.9,7.0), 0.15)
wl(W, (0.3,3.6), (3.4,3.6), 0.0)
wl(W, (3.4,3.6), (6.6,3.6), 0.15)
wl(W, (6.6,3.4), (9.9,3.4), 0.1)
wl(W, (6.6,5.2), (9.9,5.2), 0.1)
wl(W, (0.3,7.0), (9.9,7.0), 0.15)
wl(W, (3.6,7.0), (3.6,10.4), 0.1)
wl(W, (7.6,7.0), (7.6,15.0), 0.1)
wl(W, (9.9,7.0), (9.9,15.0), 0.15)
wl(W, (0.3,10.4), (3.6,10.4), 0.0)
wl(W, (3.6,10.4), (7.6,10.4), 0.1)
wl(W, (7.6,10.4), (9.9,10.4), 0.1)
wl(W, (7.6,12.6), (9.9,12.6), 0.1)
wl(W, (0.3,15.0), (9.9,15.0), 0.15)
wl(W, (3.6,15.0), (3.6,18.7), 0.1)
wl(W, (7.6,15.0), (7.6,24.7), 0.1)
wl(W, (9.9,15.0), (9.9,24.7), 0.15)
wl(W, (0.3,18.7), (3.6,18.7), 0.0)
wl(W, (3.6,18.7), (7.6,18.7), 0.1)
wl(W, (7.6,18.7), (9.9,18.7), 0.1)
wl(W, (7.6,20.9), (9.9,20.9), 0.1)
wl(W, (0.3,23.3), (7.6,23.3), 0.15)
wl(W, (6.71,24.7), (9.9,24.7), 0.15)
wl(W, (7.6,23.3), (7.6,24.7), 0.15)
wl(W, (6.71,24.7), (6.71,25.0), 0.15)
wl(W, (6.71,25.0), (6.71,27.4), 0.2)
wl(W, (9.9,23.3), (9.9,27.4), 0.15)
wl(W, (9.9,23.3), (11.5,23.3), 0.15)
wl(W, (9.9,10.0), (11.5,10.0), 0.2)
wl(W, (0.3,27.4), (6.71,27.4), 0.2)
wl(W, (6.71,27.4), (9.9,27.4), 0.15)
wl(W, (4.6,27.4), (4.6,29.6), 0.1)
wl(W, (7.0,27.4), (7.0,30.6), 0.1)
wl(W, (9.3,27.4), (9.3,30.6), 0.1)
wl(W, (0.3,29.6), (7.0,29.6), 0.1)
wl(W, (7.0,30.6), (11.5,30.6), 0.1)
wl(W, (7.0,30.6), (7.0,34.7), 0.0)
wl(W, (0.3,25.0), (5.9,25.0), 0.2)
wl(W, (6.71,23.3), (6.71,24.7), 0.2)
walls.append({"path": [list(W(3.4,-0.4)), list(W(6.6,-0.4)), list(W(6.6,3.6)), list(W(3.4,3.6)), list(W(3.4,-0.4))], "thickness": 0.15})
# ---- south wing ----
wl(S, (11.4,2.8), (11.4,7.45), 0.1)
wl(S, (13.7,-2.0), (13.7,5.0), 0.1)
wl(S, (17.2,-2.0), (17.2,7.45), 0.15)
wl(S, (11.4,5.0), (13.7,5.0), 0.0)
wl(S, (13.7,5.0), (17.2,5.0), 0.1)
wl(S, (11.4,2.8), (13.7,2.8), 0.1)
wl(S, (19.6,-2.0), (19.6,5.0), 0.1)
wl(S, (21.9,2.8), (21.9,7.45), 0.1)
wl(S, (24.36,7.8), (24.36,9.31), 0.2)
wl(S, (25.2,3.48), (25.2,7.8), 0.2)
wl(S, (25.2,2.8), (25.2,3.48), 0.1)
wl(S, (24.36,7.8), (25.2,7.8), 0.2)
wl(S, (24.36,5.0), (25.2,5.0), 0.1)
wl(S, (27.15,-2.0), (27.15,3.48), 0.15)
wl(S, (17.2,5.0), (19.6,5.0), 0.1)
wl(S, (19.6,5.0), (21.9,5.0), 0.0)
wl(S, (21.9,5.0), (24.36,5.0), 0.1)
wl(S, (19.6,2.8), (25.2,2.8), 0.1)
wl(S, (25.2,3.48), (27.15,3.48), 0.2)
wl(S, (29.6,5.0), (29.6,11.95), 0.1)
wl(S, (32.0,-2.0), (32.0,5.0), 0.0)
wl(S, (32.0,7.4), (32.0,9.6), 0.1)
wl(S, (27.15,5.0), (27.15,9.31), 0.2)
wl(S, (25.2,7.8), (27.15,7.8), 0.2)
wl(S, (27.15,5.0), (29.6,5.0), 0.1)
wl(S, (27.15,7.4), (32.0,7.4), 0.1)
wl(S, (29.6,9.6), (34.4,9.6), 0.1)
wl(S, (24.36,9.31), (27.15,9.31), 0.2)
# U_e mixed-frame edges (west column uses W frame, rest S frame)
walls.append({"path": [list(W(9.9,7.0)), list(S(11.4,7.45))], "thickness": 0.2})
walls.append({"path": [list(W(9.9,5.0)), list(S(11.4,5.0))], "thickness": 0.1})
walls.append({"path": [list(W(9.9,2.8)), list(S(11.4,2.8))], "thickness": 0.1})

# merge collinear wall segments with same thickness
def merge(walls):
    groups = {}
    out = []
    for w in walls:
        if len(w["path"]) != 2:
            out.append(w)
            continue
        a, b = w["path"]
        groups.setdefault(w["thickness"], []).append((a, b))
    for th, segs in groups.items():
        # union via linestring merge
        ls = unary_union([LineString([a, b]) for a, b in segs])
        geoms = ls.geoms if hasattr(ls, "geoms") else [ls]
        for g in geoms:
            cs = list(g.coords)
            out.append({"path": [[x, y] for x, y in cs], "thickness": th})
    return out
walls = merge(walls)

def extend(w):
    p = w["path"]
    if len(p) < 2: return w
    for idx in (0, -1):
        pt = np.array(p[idx]); other = np.array(p[1 if idx == 0 else -2])
        v = pt - other; v = v / np.linalg.norm(v)
        ext = 0.35 if OUT.exterior.distance(Point(pt)) < 1.0 else 0.12
        np_ = pt + v * ext
        p[idx] = [float(np_[0]), float(np_[1])]
    return w
walls = [extend(w) for w in walls]

labels = []
for u, t, p in polys:
    if p.is_empty or p.area < 0.5: continue
    c = p.representative_point()
    lab = {"at": [round(c.x,2), round(c.y,2)], "type": t}
    if u is not None: lab["unit"] = u
    labels.append(lab)

doors = [
    # entrances
    {"at": list(W(9.3,7.0)), "width": 0.95, "kind": "entrance"},
    {"at": list(W(9.9,13.8)), "width": 0.95, "kind": "entrance"},
    {"at": list(W(9.9,22.0)), "width": 0.95, "kind": "entrance"},
    {"at": list(W(5.8,27.4)), "width": 0.95, "kind": "entrance"},
    {"at": [round(W(9.9,7.0)[0]+0.25*(S(11.4,7.45)[0]-W(9.9,7.0)[0]),2), round(W(9.9,7.0)[1]+0.25*(S(11.4,7.45)[1]-W(9.9,7.0)[1]),2)], "width": 0.95, "kind": "entrance"},
    {"at": list(S(24.36,8.6)), "width": 0.95, "kind": "entrance"},
    {"at": list(S(27.15,6.2)), "width": 0.95, "kind": "entrance"},
    # U_a
    {"at": list(W(6.6,6.1)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.2,5.2)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.2,3.4)), "width": 0.8, "kind": "room"},
    {"at": list(W(5.0,3.6)), "width": 0.8, "kind": "room"},
    # U_b
    {"at": list(W(7.6,13.8)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.7,12.6)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.7,10.4)), "width": 0.8, "kind": "room"},
    {"at": list(W(5.6,10.4)), "width": 0.8, "kind": "room"},
    # U_c
    {"at": list(W(7.6,22.0)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.7,20.9)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.7,18.7)), "width": 0.8, "kind": "room"},
    {"at": list(W(5.6,18.7)), "width": 0.8, "kind": "room"},
    {"at": list(W(8.7,24.7)), "width": 0.8, "kind": "room"},
    # U_d
    {"at": list(W(5.8,29.6)), "width": 0.8, "kind": "room"},
    {"at": list(W(7.0,28.5)), "width": 0.8, "kind": "room"},
    {"at": list(W(4.6,28.5)), "width": 0.8, "kind": "room"},
    {"at": list(W(10.4,30.6)), "width": 0.8, "kind": "room"},
    # U_e
    {"at": list(S(11.4,6.2)), "width": 0.8, "kind": "room"},
    {"at": [round((W(9.9,5.0)[0]+S(11.4,5.0)[0])/2,2), round((W(9.9,5.0)[1]+S(11.4,5.0)[1])/2,2)], "width": 0.8, "kind": "room"},
    {"at": list(S(12.5,2.8)), "width": 0.8, "kind": "room"},
    {"at": list(S(14.8,5.0)), "width": 0.8, "kind": "room"},
    # U_f
    {"at": list(S(21.9,6.2)), "width": 0.8, "kind": "room"},
    {"at": list(S(23.1,5.0)), "width": 0.8, "kind": "room"},
    {"at": list(S(20.8,2.8)), "width": 0.8, "kind": "room"},
    {"at": list(S(18.4,5.0)), "width": 0.8, "kind": "room"},
    # U_g
    {"at": list(S(28.4,7.4)), "width": 0.8, "kind": "room"},
    {"at": list(S(30.8,7.4)), "width": 0.8, "kind": "room"},
    {"at": list(S(29.6,6.2)), "width": 0.8, "kind": "room"},
    {"at": list(S(33.2,9.6)), "width": 0.8, "kind": "room"},
]

def rnd(o):
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    if isinstance(o, list): return [rnd(v) for v in o]
    if isinstance(o, float): return round(o, 2)
    return o
layout = rnd({"facade": FAC, "walls": walls, "labels": labels, "doors": doors})
json.dump(layout, open("/home/agent/work/layout.json", "w"))

# ---- validation ----
bands = unary_union([LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2) for w in walls if w["thickness"] > 0])
coreu = unary_union(CORES)
spaces = USABLE.difference(bands).difference(coreu)
comps = list(spaces.geoms) if hasattr(spaces, "geoms") else [spaces]
print("n components", len(comps), "labels", len(labels))
unit_area = {}
unlabeled = 0
for c in comps:
    hit = [l for l in labels if c.contains(Point(l["at"]))]
    ok_open = len(hit) >= 2 and len({h.get("unit") for h in hit}) == 1 and all(
        (hit[0].get("unit"), a["type"], b["type"]) in open_pairs or (hit[0].get("unit"), b["type"], a["type"]) in open_pairs
        for a in hit for b in hit if a is not b)
    if len(hit) != 1 and not ok_open:
        unlabeled += 1
        print("BAD comp area", round(c.area,2), "hits", len(hit), c.representative_point())
        continue
    l = hit[0]
    if l.get("unit") is not None:
        unit_area[l["unit"]] = unit_area.get(l["unit"], 0) + c.area
covered = unary_union([USABLE, bands, coreu, OUT.difference(USABLE)]).intersection(OUT)
print("coverage", round(covered.area/OUT.area, 4))
for u in sorted(unit_area):
    tgt = d["programme"][u]["net_area"]
    print("unit", u, "net", round(unit_area[u],1), "target", tgt, "dev", round(100*(unit_area[u]-tgt)/tgt,1))
print("total net", round(sum(unit_area.values()),1))
