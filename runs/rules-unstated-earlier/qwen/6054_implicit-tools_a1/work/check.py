import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union
from analyze import DATA, outline, to_local

lay = json.load(open("/home/agent/work/layout.json"))
cells = json.load(open("/home/agent/work/cells.json"))
cores = [Polygon(c["polygon"]) for c in DATA["cores"]]
FACADE = lay["facade"]
interior = outline.buffer(-FACADE, join_style=2)

# 1) demising: no unit cell may touch a core (must be separated by a wall)
wall_solids = [LineString(w["path"]).buffer(w["thickness"]/2+0.001, cap_style=2, join_style=2)
               for w in lay["walls"] if w["thickness"] > 0]
wunion = unary_union(wall_solids)
print("== demising check (unit cell touching core) ==")
bad = 0
for c in cells:
    if c["unit"] is None or c["type"] == "balcony":
        continue
    poly = Polygon(c["poly"])
    for k, core in enumerate(cores):
        if poly.distance(core) < 0.02:  # touching
            # is the shared boundary covered by a wall?
            shared = poly.boundary.intersection(core.boundary)
            if shared.length > 0.05 and not wunion.covers(shared):
                print("  UNIT", c["unit"], c["type"], "touches core", k, "shared len %.2f" % shared.length)
                bad += 1
print("  demising violations:", bad)

# 2) wall endpoints: each must lie on outline boundary or on another wall centreline
print("== wall endpoint connectivity ==")
lines = [LineString(w["path"]) for w in lay["walls"]]
ob = outline.boundary
floaters = 0
for i, w in enumerate(lay["walls"]):
    ln = lines[i]
    for end in [ln.coords[0], ln.coords[-1]]:
        p = Point(end)
        on_outline = ob.distance(p) < 0.06
        on_wall = any(j != i and lines[j].distance(p) < 0.06 for j in range(len(lines)))
        if not (on_outline or on_wall):
            print("  floating endpoint", end, "wall", i, "local", [round(x,2) for x in to_local(end)])
            floaters += 1
print("  floating endpoints:", floaters)

# 3) labels clear of walls & facade
print("== label clearance ==")
nbad = 0
for l in lay["labels"]:
    p = Point(l["at"])
    if not interior.contains(p):
        print("  label outside interior", l); nbad += 1; continue
    if wunion.contains(p):
        print("  label inside wall", l); nbad += 1
print("  bad labels:", nbad)

# 4) doors on a wall centreline
print("== doors on walls ==")
nbad = 0
for d in lay["doors"]:
    p = Point(d["at"])
    if not any(ln.distance(p) < 0.04 for ln in lines):
        print("  door not on wall", d); nbad += 1
print("  bad doors:", nbad)

# 5) coordinate precision & schema
print("== schema ==")
maxdec = 0
def chk(v):
    global maxdec
    s = repr(v)
    if '.' in s:
        maxdec = max(maxdec, len(s.split('.')[1]))
for w in lay["walls"]:
    for x, y in w["path"]: chk(x); chk(y)
for l in lay["labels"]:
    chk(l["at"][0]); chk(l["at"][1])
for d in lay["doors"]:
    chk(d["at"][0]); chk(d["at"][1])
print("  max decimals:", maxdec)
print("  walls:", len(lay["walls"]), "labels:", len(lay["labels"]), "doors:", len(lay["doors"]))
# room convention
from collections import Counter
for u in range(4):
    types = Counter(c["type"] for c in cells if c["unit"] == u)
    rooms = types["living"] + types["bedroom"] + 0.5*types["kitchen"]
    print("  unit", u, dict(types), "-> swiss rooms", rooms, "target", DATA["programme"][u]["rooms"])
print("ALL CHECKS DONE")
