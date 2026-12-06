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
        return (round(float(p[0]), 2), round(float(p[1]), 2))
    return f
W = mk(4.5, 2.6, 2.0)
S = mk(2.4, 4.0, 2.0)

rooms = []   # (unit_or_None, type, polygon_pts)
def R(unit, typ, pts):
    rooms.append([unit, typ, pts])

# ---------------- WEST WING ----------------
# U_a unit2 3.5
R(2, "living",   [W(0.3,3.6), W(6.6,3.6), W(6.6,7.0), W(0.3,7.0)])
R(2, "kitchen",  [W(0.3,0.4), W(3.4,0.4), W(3.4,3.6), W(0.3,3.6)])
R(2, "bedroom",  [W(3.4,0.4), W(6.6,0.4), W(6.6,3.6), W(3.4,3.6)])
R(2, "bedroom",  [W(6.6,0.4), W(9.9,0.4), W(9.9,3.4), W(6.6,3.4)])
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
R(6, "bathroom", [W(7.0,27.4), W(9.3,27.4), W(9.3,29.6), W(7.0,29.6)])
R(6, "corridor", [W(4.6,27.4), W(7.0,27.4), W(7.0,29.6), W(4.6,29.6)])
R(6, "bedroom",  [W(0.3,27.4), W(4.6,27.4), W(4.6,29.6), W(0.3,29.6)])
# public corridor west
R(None, "corridor", [W(9.9,10.0), W(11.5,10.0), W(11.5,23.3), W(9.9,23.3)])
R(None, "corridor", [W(0.3,23.3), W(7.6,23.3), W(7.6,25.0), W(0.3,25.0)])

# ---------------- SOUTH WING ----------------
# U_e unit4 3.5  (corner)
R(4, "corridor", [W(9.9,5.0), W(9.9,7.0), S(11.4,7.45), S(11.4,5.0)])
R(4, "bathroom", [W(9.9,2.8), W(9.9,5.0), S(11.4,5.0), S(11.4,2.8)])
R(4, "bedroom",  [W(9.9,0.4), W(9.9,2.8), S(13.7,2.8), S(13.7,0.4)])
R(4, "living",   [S(11.4,5.0), S(16.0,5.0), S(16.0,7.45), S(11.4,7.45)])
R(4, "kitchen",  [S(11.4,2.8), S(13.7,2.8), S(13.7,5.0), S(11.4,5.0)])
R(4, "bedroom",  [S(13.7,0.4), S(16.0,0.4), S(16.0,5.0), S(13.7,5.0)])
# U_f unit1 3.5
R(1, "corridor", [S(21.9,5.0), S(24.3,5.0), S(24.3,7.45), S(21.9,7.45)])
R(1, "bathroom", [S(21.9,2.8), S(24.3,2.8), S(24.3,5.0), S(21.9,5.0)])
R(1, "bedroom",  [S(18.4,0.4), S(24.3,0.4), S(24.3,2.8), S(18.4,2.8)])
R(1, "living",   [S(16.0,5.0), S(21.9,5.0), S(21.9,7.45), S(16.0,7.45)])
R(1, "kitchen",  [S(18.4,2.8), S(21.9,2.8), S(21.9,5.0), S(18.4,5.0)])
R(1, "bedroom",  [S(16.0,0.4), S(18.4,0.4), S(18.4,5.0), S(16.0,5.0)])
# U_g unit3 3.5 (east)
R(3, "corridor", [S(27.2,5.0), S(29.6,5.0), S(29.6,7.4), S(27.2,7.4)])
R(3, "bedroom",  [S(27.2,7.4), S(29.6,7.4), S(29.6,11.95), S(27.2,11.95)])
R(3, "bathroom", [S(29.6,7.4), S(32.0,7.4), S(32.0,9.6), S(29.6,9.6)])
R(3, "bedroom",  [S(29.6,9.6), S(34.4,9.6), S(34.4,11.95), S(29.6,11.95)])
R(3, "living",   [S(27.2,0.4), S(32.0,0.4), S(32.0,5.0), S(34.4,5.0), S(34.4,9.6),
                  S(32.0,9.6), S(32.0,7.4), S(29.6,7.4), S(29.6,5.0), S(27.2,5.0)])
R(3, "kitchen",  [S(32.0,0.4), S(34.4,0.4), S(34.4,5.0), S(32.0,5.0)])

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

edge_owner = {}
for i, (u, t, p) in enumerate(polys):
    for a, b in edges_of(p):
        edge_owner.setdefault(key(a,b), []).append(i)

walls = []
seen = set()
for k, owners in edge_owner.items():
    a, b = k
    mid = Point(((a[0]+b[0])/2, (a[1]+b[1])/2))
    if OUT.exterior.distance(mid) < FAC + 0.12:
        continue  # facade
    if len(owners) == 1:
        i = owners[0]
        u, t, p = polys[i]
        # edge against core or public? determine neighbour by probing other side
        n = np.array([b[1]-a[1], a[0]-b[0]]); n = n/np.linalg.norm(n)
        probe = Point(mid.x + n[0]*0.3, mid.y + n[1]*0.3)
        probe2 = Point(mid.x - n[0]*0.3, mid.y - n[1]*0.3)
        nb = None
        for j, (u2, t2, p2) in enumerate(polys):
            if j != i and (p2.contains(probe) or p2.contains(probe2)):
                nb = (u2, t2); break
        if nb is None:
            for c in CORES:
                if c.contains(probe) or c.contains(probe2): nb = ("core", None); break
        if nb is None:
            print('MISSING single-owner edge', k, 'unit', u, t)
            continue
        u2, t2 = nb
    else:
        i, j = owners[0], owners[1]
        u, t, _ = polys[i]; u2, t2, _ = polys[j]
    if u == u2 and u is not None:
        th = 0.0 if (u, t, t2) in open_pairs or (u, t2, t) in open_pairs else 0.1
    elif u is None or u2 is None:
        th = 0.15
    elif nb is not None and u2 == "core":
        th = 0.2
    else:
        th = 0.15
    walls.append({"path": [list(a), list(b)], "thickness": th})

# merge collinear wall segments with same thickness
def merge(walls):
    groups = {}
    for w in walls:
        a, b = w["path"]
        groups.setdefault(w["thickness"], []).append((a, b))
    out = []
    for th, segs in groups.items():
        # union via linestring merge
        ls = unary_union([LineString([a, b]) for a, b in segs])
        geoms = ls.geoms if hasattr(ls, "geoms") else [ls]
        for g in geoms:
            cs = list(g.coords)
            out.append({"path": [[round(x,2), round(y,2)] for x, y in cs], "thickness": th})
    return out
walls = merge(walls)
print('nwalls', len(walls))

labels = []
for u, t, p in polys:
    if p.is_empty or p.area < 0.5: continue
    c = p.representative_point()
    lab = {"at": [round(c.x,2), round(c.y,2)], "type": t}
    if u is not None: lab["unit"] = u
    labels.append(lab)

doors = [
    # entrances
    {"at": list(W(8.3,7.0)), "width": 0.95, "kind": "entrance"},
    {"at": list(W(9.9,13.8)), "width": 0.95, "kind": "entrance"},
    {"at": list(W(9.9,22.0)), "width": 0.95, "kind": "entrance"},
    {"at": list(W(5.8,27.4)), "width": 0.95, "kind": "entrance"},
    {"at": list(S(10.5,7.45)), "width": 0.95, "kind": "entrance"},
    {"at": list(S(24.3,6.2)), "width": 0.95, "kind": "entrance"},
    {"at": list(S(27.2,6.2)), "width": 0.95, "kind": "entrance"},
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
    {"at": list(S(10.6,5.0)), "width": 0.8, "kind": "room"},
    {"at": list(S(12.5,2.8)), "width": 0.8, "kind": "room"},
    {"at": list(S(14.8,5.0)), "width": 0.8, "kind": "room"},
    # U_f
    {"at": list(S(21.9,6.2)), "width": 0.8, "kind": "room"},
    {"at": list(S(23.1,5.0)), "width": 0.8, "kind": "room"},
    {"at": list(S(20.0,2.8)), "width": 0.8, "kind": "room"},
    {"at": list(S(17.2,5.0)), "width": 0.8, "kind": "room"},
    # U_g
    {"at": list(S(28.4,7.4)), "width": 0.8, "kind": "room"},
    {"at": list(S(30.8,7.4)), "width": 0.8, "kind": "room"},
    {"at": list(S(29.6,6.2)), "width": 0.8, "kind": "room"},
    {"at": list(S(33.2,9.6)), "width": 0.8, "kind": "room"},
]

layout = {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}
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
    if len(hit) != 1:
        unlabeled += 1
        print("BAD comp area", round(c.area,2), "hits", len(hit), c.representative_point())
        continue
    l = hit[0]
    if l.get("unit") is not None:
        unit_area[l["unit"]] = unit_area.get(l["unit"], 0) + c.area
covered = unary_union([USABLE, bands, coreu, OUT.difference(USABLE)])
print("coverage", round(covered.area/OUT.area, 4))
for u in sorted(unit_area):
    tgt = d["programme"][u]["net_area"]
    print("unit", u, "net", round(unit_area[u],1), "target", tgt, "dev", round(100*(unit_area[u]-tgt)/tgt,1))
print("total net", round(sum(unit_area.values()),1))
