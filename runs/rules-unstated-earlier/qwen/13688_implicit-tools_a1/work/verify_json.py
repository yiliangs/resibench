"""Standalone verification of layout.json against the task input, in global coordinates."""
import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from geo import DATA, to_local

J = json.load(open("/home/agent/work/layout.json"))
OUT = Polygon(DATA["outline"])
CORES = [Polygon(c["polygon"]) for c in DATA["cores"]]
FAC = J["facade"]
INNER = OUT.buffer(-FAC, join_style=2)
FACBAND = OUT.difference(INNER)

def band(w):
    ls = LineString(w["path"])
    t = w["thickness"]
    return ls if t == 0 else ls.buffer(t / 2.0, cap_style=2, join_style=2)

def faces(cut):
    bands = [band(w) for w in J["walls"] if w["thickness"] > 0]
    zeros = [band(w) for w in J["walls"] if w["thickness"] == 0]
    if cut:
        cs = []
        for d in J["doors"]:
            x, y = d["at"]
            # find wall direction at the door
            best, bd = None, 1e9
            for w in J["walls"]:
                ls = LineString(w["path"])
                dd = ls.distance(Point(x, y))
                if dd < bd:
                    bd, best = dd, w
            pts = best["path"]
            k = min(range(len(pts) - 1), key=lambda i: LineString(pts[i:i + 2]).distance(Point(x, y)))
            (x0, y0), (x1, y1) = pts[k], pts[k + 1]
            L = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            hw = d["width"] / 2
            nx, ny = -uy, ux
            ext = 0.5
            cs.append(Polygon([(x - ux * hw - nx * ext, y - uy * hw - ny * ext),
                               (x + ux * hw - nx * ext, y + uy * hw - ny * ext),
                               (x + ux * hw + nx * ext, y + uy * hw + ny * ext),
                               (x - ux * hw + nx * ext, y - uy * hw + ny * ext)]))
        cu = unary_union(cs)
        bands = [b.difference(cu) for b in bands]
    cores = [] if cut else CORES
    solid = unary_union([FACBAND] + bands + cores)
    free = OUT.difference(solid)
    lines = unary_union(zeros + [solid.boundary]) if not cut else solid.boundary
    fs = [f for f in polygonize(lines) if f.area > 0.02 and f.intersection(free).area / f.area > 0.9]
    return fs, free

closed, free = faces(False)
info, probs = {}, []
for l in J["labels"]:
    p = Point(l["at"])
    hit = [i for i, f in enumerate(closed) if f.covers(p)]
    if len(hit) != 1:
        probs.append(("label not in exactly one face", l, len(hit))); continue
    if hit[0] in info:
        probs.append(("two labels in one face", l))
    info[hit[0]] = l
unused = [(i, f) for i, f in enumerate(closed) if i not in info]
tot = {}
print("spaces:")
for i, f in enumerate(closed):
    l = info.get(i)
    rp = to_local([f.representative_point().x, f.representative_point().y])
    if l:
        u = l.get("unit")
        print("  %-9s unit=%-4s %6.2f m2  local(%5.2f,%5.2f)" % (l["type"], u, f.area, rp[0], rp[1]))
        if u is not None:
            tot[u] = tot.get(u, 0) + f.area
    else:
        print("  UNUSED %6.3f at local (%.2f,%.2f)" % (f.area, rp[0], rp[1]))
print("areas:")
for p in DATA["programme"]:
    u, t = p["unit_index"], p["net_area"]
    print("  unit %d %6.2f / %d  %+.1f%%" % (u, tot.get(u, 0), t, 100 * (tot.get(u, 0) - t) / t))
pub = sum(f.area for i, f in enumerate(closed) if info.get(i, {}).get("type") == "corridor" and "unit" not in info.get(i, {}))
print("public circulation %.2f m2 ; unused %.3f m2 ; problems %s" % (pub, sum(f.area for _, f in unused), probs))

# connectivity
op, _ = faces(True)
def face_of(pt, fs):
    for i, f in enumerate(fs):
        if f.covers(Point(pt)):
            return i
    return None
groups = {}
for i, l in info.items():
    j = face_of(l["at"], op)
    groups.setdefault(j, []).append((l["type"], l.get("unit")))
print("connectivity groups:", list(groups.values()))
st = CORES[1].representative_point()
print("stair group index:", face_of((st.x, st.y), op), " unit-space groups:", set(face_of(l['at'], op) for l in info.values()))

# daylight
print("daylight:")
for i, l in info.items():
    f = closed[i]
    touch = f.boundary.intersection(FACBAND.buffer(0.012)).length
    if l["type"] in ("living", "bedroom", "kitchen", "dining") and touch < 0.9:
        print("   NO WINDOW:", l, touch)
print("  (only problems listed)")

# room convention
for p in DATA["programme"]:
    u = p["unit_index"]
    ty = [l["type"] for l in info.values() if l.get("unit") == u]
    n = ty.count("living") + ty.count("bedroom") + ty.count("dining") + 0.5 * ty.count("kitchen")
    print("unit %d rooms %.1f target %.1f %s" % (u, n, p["rooms"], "OK" if abs(n - p["rooms"]) < 1e-6 else "MISMATCH"))

# doors inside walls, entrance per unit
bands = unary_union([band(w) for w in J["walls"] if w["thickness"] > 0])
for d in J["doors"]:
    x, y = d["at"]
    if not (bands.covers(Point(x, y)) or FACBAND.covers(Point(x, y))):
        print("  DOOR NOT IN WALL:", d)
ent = {}
for d in J["doors"]:
    if d["kind"] == "entrance":
        # which unit side
        for i, l in info.items():
            if l.get("unit") is not None and closed[i].distance(Point(d["at"])) < 0.35:
                ent.setdefault(l["unit"], 0)
                ent[l["unit"]] += 1
print("entrance doors per unit:", ent)
