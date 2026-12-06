import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import design as D

layout = D.build()
outline = D.outline
cores = D.cores
facade = layout["facade"]

inner = outline.buffer(-facade, join_style=2)
facade_band = outline.difference(inner)
wall_geoms = []
for w in layout["walls"]:
    ls = LineString(w["path"])
    wall_geoms.append((ls, w["thickness"], ls.buffer(w["thickness"] / 2, cap_style=2, join_style=2) if w["thickness"] > 0 else None))
solid = unary_union([facade_band] + [g for _, _, g in wall_geoms if g] + cores)
free = outline.difference(solid)
polys = [p for p in (free.geoms if free.geom_type == "MultiPolygon" else [free]) if p.area > 1e-6]

def space_at(pt):
    for i, p in enumerate(polys):
        if p.contains(Point(pt)):
            return ("space", i)
    for j, c in enumerate(cores):
        if c.contains(Point(pt)):
            return ("core", j)
    if facade_band.contains(Point(pt)):
        return ("facade", -1)
    return (None, -1)

labels = {}
for lab in layout["labels"]:
    k, i = space_at(lab["at"])
    assert k == "space", f"label {lab} not in a space"
    labels[i] = lab

# door sides
edges = []
for d in layout["doors"]:
    at = np.array(d["at"])
    best = None
    for ls, th, g in wall_geoms:
        if th == 0:
            continue
        dist = ls.distance(Point(at))
        if dist < 0.02 and (best is None or dist < best[0]):
            best = (dist, ls, th)
    assert best is not None, f"door {d} not on a wall"
    _, ls, th = best
    # direction of wall at door
    coords = np.array(ls.coords)
    segs = np.diff(coords, axis=0)
    lengths = np.linalg.norm(segs, axis=1)
    # find closest segment
    pt = Point(at)
    idx = min(range(len(segs)), key=lambda i: LineString(coords[i:i+2]).distance(pt))
    dirv = segs[idx] / lengths[idx]
    perp = np.array([-dirv[1], dirv[0]])
    off = th / 2 + 0.08
    a = space_at(at + perp * off)
    b = space_at(at - perp * off)
    edges.append((d, a, b))
    print(f"door {d['kind']:<8} at {d['at']} w={d['width']} sides: {a} {b}")

# connectivity graph over spaces via doors
adj = {}
for d, a, b in edges:
    if a[0] == "space" and b[0] == "space":
        adj.setdefault(a[1], set()).add(b[1])
        adj.setdefault(b[1], set()).add(a[1])
    elif a[0] == "space" and b[0] == "core":
        adj.setdefault(a[1], set()).add(("core", b[1]))
        adj.setdefault(("core", b[1]), set()).add(a[1])
    elif b[0] == "space" and a[0] == "core":
        adj.setdefault(b[1], set()).add(("core", a[1]))
        adj.setdefault(("core", a[1]), set()).add(b[1])

pub = [i for i, l in labels.items() if l["type"] == "corridor" and "unit" not in l]
start = pub[0]
seen = {start}
stack = [start]
while stack:
    n = stack.pop()
    for m in adj.get(n, ()):
        if m not in seen:
            seen.add(m)
            stack.append(m)
unreachable = [labels[i] for i in labels if i not in seen]
print("unreachable spaces:", unreachable)

# room counts
for un in range(2):
    cnt = sum(1 for l in labels.values() if l.get("unit") == un and l["type"] in ("living", "bedroom"))
    cnt += 0.5 * sum(1 for l in labels.values() if l.get("unit") == un and l["type"] == "kitchen")
    print(f"unit {un}: rooms convention = {cnt}, target {D.INPUT['programme'][un]['rooms']}")

# core intrusion by walls / facade
for j, c in enumerate(cores):
    intr = unary_union([g for _, _, g in wall_geoms if g] + [facade_band]).intersection(c).area
    print(f"core {j} intrusion area: {intr:.4f}")

# thickness limits
assert facade <= 0.45
assert all(w["thickness"] <= 0.45 for w in layout["walls"])

# door opening fits within its wall segment
for d in layout["doors"]:
    at = np.array(d["at"])
    for ls, th, g in wall_geoms:
        if th and ls.distance(Point(at)) < 0.02:
            coords = np.array(ls.coords)
            idx = min(range(len(coords) - 1), key=lambda i: LineString(coords[i:i+2]).distance(Point(at)))
            p0, p1 = coords[idx], coords[idx + 1]
            L = np.linalg.norm(p1 - p0)
            t = np.dot(at - p0, p1 - p0) / L / L
            margin = min(t * L, (1 - t) * L)
            if margin < d["width"] / 2 - 1e-6:
                print(f"WARNING door {d} opening overruns wall end (margin {margin:.2f})")
            break

results, polys2, net, cov = D.simulate(layout, verbose=False)
print("net:", {k: round(v, 2) for k, v in net.items()}, "coverage:", round(cov * 100, 2))
print("targets:", [p["net_area"] for p in D.INPUT["programme"]])
