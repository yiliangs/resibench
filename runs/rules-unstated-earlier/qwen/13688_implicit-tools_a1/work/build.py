import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from geo import DATA, to_local, to_global, r2

def L(poly):
    return Polygon([to_local(p) for p in poly.exterior.coords])

OUT = L(Polygon(DATA["outline"]))
CORES = [L(Polygon(c["polygon"])) for c in DATA["cores"]]
FACADE = 0.3
INNER = OUT.buffer(-FACADE, join_style=2)

def facade_hit(c, axis, side):
    line = LineString([(c, -10), (c, 40)]) if axis == "v" else LineString([(-10, c), (40, c)])
    inter = line.intersection(OUT.boundary)
    pts = []
    for g in (inter.geoms if hasattr(inter, "geoms") else [inter]):
        if g.geom_type == "Point":
            pts.append((g.x, g.y))
        else:
            pts.extend(list(getattr(g, "coords", [])))
    vals = [p[1] if axis == "v" else p[0] for p in pts]
    return min(vals) if side == "min" else max(vals)

def S(u): return facade_hit(u, "v", "min") + 0.15
def N(u): return facade_hit(u, "v", "max") - 0.15
def W(v): return facade_hit(v, "u", "min") + 0.15
def E(v): return facade_hit(v, "u", "max") - 0.15

P = dict(a=4.8, b=5.75, c=12.82, he=15.70)

def plan(P):
    a, b, c, he = P["a"], P["b"], P["c"], P["he"]
    sp = b - 1.35
    walls, labels, doors = [], [], []
    def wall(pts, t): walls.append(([(float(x), float(y)) for x, y in pts], t))
    def lab(u, v, ty, unit=None): labels.append((u, v, ty, unit))
    def door(u, v, w, kind, d): doors.append((u, v, w, kind, d))

    sw, sn, se, ts, ce, en = 10.05, 6.54, 12.80, 4.65, 14.01, 7.04

    wall([(sw, S(sw)), (sw, sn)], 0.2)
    wall([(sw, sn), (c, sn)], 0.2)
    wall([(se, S(se)), (se, ts)], 0.2)
    wall([(se, ts), (he, ts)], 0.2)
    wall([(ce, ts), (ce, en)], 0.2)
    wall([(c, 5.70), (c, N(c))], 0.25)
    wall([(c, 5.80), (ce, 5.80)], 0.2)
    wall([(c, en), (he, en)], 0.2)
    wall([(sw, 0.36), (se, 0.36)], 0.25)
    wall([(he, ts), (he, en)], 0.2)

    wall([(a, b), (sw, b)], 0.25)
    wall([(a, b), (a, N(a))], 0.25)

    wall([(2.0, sp), (sw, sp)], 0.12)
    wall([(2.0, sp), (2.0, b)], 0.12)
    wall([(3.6, S(3.6)), (3.6, sp)], 0.12)
    wall([(5.4, S(5.4)), (5.4, sp)], 0.0)
    wall([(W(b), b), (a, b)], 0.12)
    wall([(3.0, b), (3.0, N(3.0))], 0.12)
    wall([(3.0, 8.0), (a, 8.0)], 0.12)
    lab(1.6, 2.2, "bedroom", 0); lab(4.5, 2.2, "kitchen", 0); lab(7.8, 2.2, "living", 0)
    lab(7.0, b - 0.65, "corridor", 0); lab(1.6, 8.5, "bedroom", 0)
    lab(3.85, 6.9, "bathroom", 0); lab(3.85, 9.5, "storeroom", 0)
    door(sw, 5.12, 0.9, "entrance", "v")
    door(2.8, sp, 0.8, "room", "h"); door(4.5, sp, 0.9, "room", "h"); door(8.5, sp, 0.9, "room", "h")
    door(2.6, b, 0.8, "room", "h"); door(3.85, b, 0.8, "room", "h"); door(3.0, 9.2, 0.7, "room", "v")

    wall([(7.0, b), (7.0, 7.6)], 0.12)
    wall([(7.0, 7.6), (7.0, N(7.0))], 0.0)
    wall([(a, 7.6), (7.0, 7.6)], 0.12)
    lab(10.5, 9.3, "living", 1); lab(5.8, 9.3, "kitchen", 1); lab(5.8, 6.7, "bathroom", 1)
    door(11.3, sn, 0.95, "entrance", "h")
    door(7.0, 6.7, 0.8, "room", "v")

    wall([(he, S(he)), (he, ts)], 0.12)
    wall([(he, 3.5), (16.9, 3.5)], 0.12)
    wall([(16.9, 3.5), (16.9, 4.9)], 0.12)
    wall([(16.9, 4.9), (20.4, 4.9)], 0.12)
    wall([(he, 6.5), (E(6.5), 6.5)], 0.12)
    wall([(18.2, S(18.2)), (18.2, 4.9)], 0.12)
    wall([(20.4, 4.9), (20.4, 6.5)], 0.12)
    wall([(17.2, 6.5), (17.2, N(17.2))], 0.12)
    wall([(19.0, 6.5), (19.0, N(19.0))], 0.12)
    lab(14.0, 2.2, "bedroom", 2); lab(16.8, 1.8, "kitchen", 2); lab(21.5, 3.0, "living", 2)
    lab(18.5, 5.7, "corridor", 2); lab(16.0, 9.0, "bedroom", 2); lab(18.1, 8.8, "bathroom", 2)
    lab(21.0, 8.8, "bedroom", 2)
    door(he, 5.7, 0.95, "entrance", "v")
    door(he, 4.2, 0.8, "room", "v"); door(17.5, 4.9, 0.9, "room", "h"); door(19.3, 4.9, 0.9, "room", "h")
    door(16.3, 6.5, 0.8, "room", "h"); door(18.1, 6.5, 0.8, "room", "h"); door(19.7, 6.5, 0.8, "room", "h")

    lab(14.7, 5.9, "corridor")
    door(ce, 5.20, 0.9, "room", "v")
    return walls, labels, doors

def band(pts, t):
    ls = LineString(pts)
    return ls if t == 0 else ls.buffer(t / 2.0, cap_style=2, join_style=2)

def faces_of(walls, doors, cut):
    bands = [band(p, t) for p, t in walls if t > 0]
    zeros = [band(p, t) for p, t in walls if t == 0]
    if cut:
        cuts = [box(u - w / 2, v - .4, u + w / 2, v + .4) if d == "h" else box(u - .4, v - w / 2, u + .4, v + w / 2)
                for (u, v, w, k, d) in doors]
        cu = unary_union(cuts)
        bands = [x.difference(cu) for x in bands]
    solid = unary_union([OUT.difference(INNER)] + bands + CORES)
    free = OUT.difference(solid)
    lines = unary_union(zeros + [solid.boundary])
    out = []
    for f in polygonize(lines):
        if f.area > 0.02 and f.intersection(free).area / f.area > 0.9:
            out.append(f)
    return out, free, solid

def analyse(P, verbose=True):
    walls, labels, doors = plan(P)
    faces, free, solid = faces_of(walls, doors, False)
    assigned, problems = {}, []
    for (u, v, ty, unit) in labels:
        hit = [i for i, f in enumerate(faces) if f.covers(Point(u, v))]
        if len(hit) != 1:
            problems.append(("label", u, v, ty, unit, len(hit))); continue
        if hit[0] in assigned:
            problems.append(("double", u, v, ty, unit))
        assigned[hit[0]] = (ty, unit)
    tot, unused = {}, []
    for i, f in enumerate(faces):
        rp = f.representative_point()
        if i in assigned:
            ty, unit = assigned[i]
            if unit is not None:
                tot[unit] = tot.get(unit, 0) + f.area
            if verbose:
                print("  %-9s u=%s %6.2f  (%.2f,%.2f)" % (ty, unit, f.area, rp.x, rp.y))
        else:
            unused.append(f)
            if verbose:
                print("  UNUSED    %6.3f  (%.2f,%.2f)" % (f.area, rp.x, rp.y))
    devs = {}
    for u_, tgt in [(0, 72), (1, 38), (2, 92)]:
        got = tot.get(u_, 0)
        devs[u_] = 100 * (got - tgt) / tgt
        print("unit %d: %6.2f / %d  %+5.1f%%" % (u_, got, tgt, devs[u_]))
    print("unused %.3f in %d pieces; problems %s" % (sum(f.area for f in unused), len(unused), problems))
    return tot, devs, unused, problems, (walls, labels, doors, faces, assigned)

if __name__ == "__main__":
    analyse(P)
