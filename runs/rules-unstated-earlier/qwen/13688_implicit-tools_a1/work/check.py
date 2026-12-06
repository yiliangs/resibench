import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from build import (OUT, INNER, CORES, FACADE, P, plan, band, faces_of, analyse, S, N, W, E)
from geo import to_global, DATA

walls, labels, doors = plan(P)
closed, free, solid = faces_of(walls, doors, False)

def face_of(pt, faces):
    for i, f in enumerate(faces):
        if f.covers(Point(pt)):
            return i
    return None

info = {}
for (u, v, ty, unit) in labels:
    i = face_of((u, v), closed)
    info[i] = (ty, unit, (u, v))

print("=== doors ===")
bands = unary_union([band(p, t) for p, t in walls if t > 0])
fac = OUT.difference(INNER)
ok = True
for (u, v, w, kind, d) in doors:
    du, dv = (1, 0) if d == "h" else (0, 1)
    pu, pv = (0, 1) if d == "h" else (1, 0)
    # opening must lie fully inside wall material along its width
    inside = []
    for s in (-w / 2 + 0.03, 0.0, w / 2 - 0.03):
        inside.append(bands.covers(Point(u + du * s, v + dv * s)) or fac.covers(Point(u + du * s, v + dv * s)))
    # find faces on both sides
    sides = []
    for sgn in (-1, 1):
        off = 0.05
        while off < 1.2:
            p = Point(u + pu * sgn * off, v + pv * sgn * off)
            if not bands.covers(p) and not fac.covers(p):
                break
            off += 0.02
        p = (u + pu * sgn * off, v + pv * sgn * off)
        fi = face_of(p, closed)
        core = any(c.covers(Point(p)) for c in CORES)
        sides.append((fi, info.get(fi), "CORE" if core else None))
    a_, b_ = sides
    good = all(inside) and a_[0] is not None and b_[0] is not None and a_[0] != b_[0]
    ok &= good
    print("%-8s (%.2f,%.2f) w=%.2f %s  inside=%s  %s <-> %s" %
          (kind, u, v, w, d, inside, a_[1] or a_[2], b_[1] or b_[2]), "" if good else "  <<< PROBLEM")

print("=== connectivity (doors open, cores walkable, open-plan merged) ===")
opbands = [band(p, t) for p, t in walls if t > 0]
cuts = [box(u - w / 2, v - .4, u + w / 2, v + .4) if d == "h" else box(u - .4, v - w / 2, u + .4, v + w / 2)
        for (u, v, w, k, d) in doors]
cu = unary_union(cuts)
opbands = [x.difference(cu) for x in opbands]
solid2 = unary_union([fac] + opbands)
free2 = OUT.difference(solid2)
open_faces = [f for f in polygonize(solid2.boundary) if f.area > 0.02 and f.intersection(free2).area / f.area > 0.9]
groups = {}
for i, (ty, unit, pt) in info.items():
    j = face_of(pt, open_faces)
    groups.setdefault(j, []).append((ty, unit))
for j, members in groups.items():
    print("  group:", members)
stair_pt = CORES[1].representative_point()
print("  stair in group:", face_of((stair_pt.x, stair_pt.y), open_faces))

print("=== daylight / facade contact ===")
inner_edge = INNER.boundary
for i, (ty, unit, pt) in sorted(info.items(), key=lambda kv: (str(kv[1][1]), kv[1][0])):
    f = closed[i]
    touch = f.boundary.intersection(fac.buffer(0.01)).length
    need = ty in ("living", "bedroom", "kitchen", "dining")
    flag = "  <<< NO WINDOW" if (need and touch < 0.9) else ""
    print("  %-9s u=%s area %6.2f facade %5.2f m%s" % (ty, unit, f.area, touch, flag))

print("=== room counts ===")
for un, rooms in [(0, 3.5), (1, 1.5), (2, 4.5)]:
    types = [ty for (ty, u_, _) in info.values() if u_ == un]
    n = types.count("living") + types.count("bedroom") + types.count("dining") + 0.5 * types.count("kitchen")
    print("  unit %d: %s -> %.1f rooms (target %.1f)" % (un, sorted(types), n, rooms))
