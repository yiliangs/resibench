import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open("input.json"))
L = json.load(open("layout_draft.json"))
OUT = Polygon(data["outline"])
CORES = [Polygon(c["polygon"]) for c in data["cores"]]
F = L["facade"]
assert F <= 0.45
for w in L["walls"]:
    assert w["thickness"] <= 0.45, w
    for x, y in w["path"]:
        assert round(x, 2) == x and round(y, 2) == y
for d in L["doors"]:
    for v in d["at"]:
        assert round(v, 2) == v

def wp(w):
    return LineString(w["path"]).buffer(max(w["thickness"] / 2, 0.001), cap_style=2, join_style=2)
fb = OUT.difference(OUT.buffer(-F))
solid = unary_union([fb] + [wp(w) for w in L["walls"]] + CORES)
free = OUT.difference(solid)
spaces = list(free.geoms) if free.geom_type == "MultiPolygon" else [free]
res, used = [], set()
ok = True
for lab in L["labels"]:
    pt = Point(lab["at"])
    hit = [i for i, s in enumerate(spaces) if s.contains(pt)]
    if not hit:
        print("MISS", lab); ok = False; continue
    i = hit[0]
    if i in used:
        print("DUP", lab); ok = False
    used.add(i)
    res.append((lab, spaces[i].area, i))
net = {}
for lab, a, i in res:
    u = lab.get("unit")
    if u is not None and lab["type"] != "balcony":
        net[u] = net.get(u, 0) + a
print("net", {k: round(v, 2) for k, v in net.items()})
cov = unary_union([solid] + [spaces[i] for i in used]).area / OUT.area
print("coverage", round(cov * 100, 2))
assert cov >= 0.95

def region(pt):
    for i, s in enumerate(spaces):
        if s.contains(pt): return ("r", i)
    for k, c in enumerate(CORES):
        if c.contains(pt): return ("c", k)
    return None
adj = {}
for d in L["doors"]:
    pt = np.array(d["at"]); best = None
    for w in L["walls"]:
        ls = LineString(w["path"]); t = w["thickness"]
        if ls.distance(Point(pt)) < max(t / 2, 0.01) + 0.02:
            co = np.array(w["path"]); sl = np.linalg.norm(np.diff(co, axis=0), axis=1)
            cum = np.concatenate([[0], np.cumsum(sl)]); s = ls.project(Point(pt))
            k = min(np.searchsorted(cum, s, "right") - 1, len(co) - 2)
            dv = co[k + 1] - co[k]; dv /= np.linalg.norm(dv); best = (t, dv); break
    if best is None:
        print("DOOR OFF WALL", d); ok = False; continue
    t, dv = best; n = np.array([-dv[1], dv[0]]); off = max(t / 2, 0.01) + 0.08
    r1, r2 = region(Point(pt + n * off)), region(Point(pt - n * off))
    if not r1 or not r2:
        print("DOOR SIDE", d, r1, r2); ok = False; continue
    adj.setdefault(r1, set()).add(r2); adj.setdefault(r2, set()).add(r1)
for w in L["walls"]:
    if w["thickness"] == 0:
        ls = LineString(w["path"]); co = np.array(w["path"])
        dv = co[-1] - co[0]; dv /= np.linalg.norm(dv); n = np.array([-dv[1], dv[0]])
        for f in (0.3, 0.6):
            p = np.array(ls.interpolate(f, True).coords[0])
            r1, r2 = region(Point(p + n * 0.05)), region(Point(p - n * 0.05))
            if r1 and r2:
                adj.setdefault(r1, set()).add(r2); adj.setdefault(r2, set()).add(r1)
seen = {("c", 6)}; st = [("c", 6)]
while st:
    c = st.pop()
    for nb in adj.get(c, ()):
        if nb not in seen: seen.add(nb); st.append(nb)
for lab, a, i in res:
    if ("r", i) not in seen:
        print("UNREACHABLE", lab); ok = False
print("max wall", max(w["thickness"] for w in L["walls"]))
print("VALID" if ok else "PROBLEMS")
