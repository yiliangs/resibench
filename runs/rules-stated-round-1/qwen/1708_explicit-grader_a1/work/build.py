import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity
from geom import INPUT, OUTLINE, CORES, THETA, EV, EU, P0, to_frame, to_world

F = 0.40          # facade
TD = 0.25         # demising
TI = 0.15         # internal
A2 = 18.30        # unit2 north / unit1 south

A_SS = 9.74       # stair block south face
A_SN = 12.11      # stair block north face
A_TN = 15.46      # stair strip north face
B_CW = 7.29       # core west face
B_SE = 8.53       # strip east face

WALLS = []   # (path in frame, thickness)
LABELS = []  # (a,b,type,unit)
DOORS = []   # (a,b,width,kind)


def W(path, t):
    WALLS.append((path, t))


def L(a, b, ty, u=None):
    LABELS.append((a, b, ty, u))


def D(a, b, w, k):
    DOORS.append((a, b, w, k))


# ---------------- unit 0 / unit 2 boundary (also stair south wall)
W([(A_SS, -1.0), (A_SS, 5.40)], TD)
W([(9.70, 5.40), (9.70, 6.40)], 0.45)
W([(A_SS, 6.40), (A_SS, 13.60)], TD)

# ---------------- unit 0 interior
W([(-1.0, 5.60), (A_SS, 5.60)], TI)          # corridor south
W([(-1.0, 6.80), (8.50, 6.80)], TI)          # corridor north
W([(8.50, 6.80), (A_SS, 6.80)], 0.0)         # hall open to corridor
W([(3.50, -1.0), (3.50, 5.60)], TI)
W([(6.60, -1.0), (6.60, 5.60)], TI)
W([(4.50, 6.80), (4.50, 13.60)], 0.0)        # living open to kitchen
W([(6.90, 6.80), (6.90, 13.60)], TI)
W([(6.90, 9.30), (8.50, 9.30)], TI)
W([(8.50, 6.80), (8.50, 13.60)], TI)

L(1.9, 3.0, "bedroom", 0)
L(5.0, 3.0, "bedroom", 0)
L(8.2, 3.0, "bedroom", 0)
L(2.4, 9.2, "living", 0)
L(5.7, 9.2, "kitchen", 0)
L(7.7, 8.0, "bathroom", 0)
L(7.7, 10.6, "bathroom", 0)
L(4.0, 6.2, "corridor", 0)
L(9.1, 8.6, "corridor", 0)

D(9.68, 9.50, 1.00, "entrance")
D(2.40, 6.80, 0.80, "room")
D(5.70, 6.80, 0.80, "room")
D(7.70, 6.80, 0.80, "room")
D(8.50, 10.80, 0.80, "room")
D(1.90, 5.60, 0.80, "room")
D(5.00, 5.60, 0.80, "room")
D(8.20, 5.60, 0.80, "room")

# ---------------- unit 2
W([(A_SS, 7.10), (15.56, 7.10)], 0.45)       # east wall against core
W([(15.46, 7.00), (A2, 7.00)], TD)         # east wall against corridor
W([(A2, -1.0), (A2, 9.00)], TD)              # north wall (unit1 south)
W([(9.80, 4.50), (11.80, 4.50)], 0.0)        # kitchen open to living
W([(11.80, 4.50), (A2, 4.50)], TI)
W([(11.80, 4.50), (11.80, 7.10)], TI)
W([(14.00, 4.50), (14.00, 7.10)], TI)
W([(15.00, -1.0), (15.00, 4.50)], TI)

L(12.0, 2.4, "living", 2)
L(16.6, 2.4, "bedroom", 2)
L(10.8, 5.7, "kitchen", 2)
L(12.9, 5.7, "bathroom", 2)
L(16.2, 5.7, "corridor", 2)

D(16.80, 7.00, 1.00, "entrance")
D(16.60, 4.50, 0.80, "room")
D(14.00, 5.70, 0.80, "room")
D(14.50, 4.50, 0.80, "room")

# ---------------- public corridor
L(16.9, 7.8, "corridor")

# ---------------- unit 1
W([(A_SN, B_SE), (A_SN, 13.60)], TD)                       # ext south (stair north)
W([(A_SN, B_SE), (A_TN, B_SE), (A_TN, 8.75), (A2, 8.75)], TD)  # ext west
W([(17.00, 8.75), (17.00, 13.60)], 0.0)
W([(A2, 9.00), (A2, 13.60)], 0.0)                    # living open to hall
W([(21.40, -1.0), (21.40, 9.00)], TI)
W([(21.40, 9.00), (21.40, 13.60)], 0.0)
W([(22.72, -1.0), (22.72, 13.60)], 0.28)                   # shaft wall
W([(22.72, 4.20), (28.00, 4.20)], TI)
W([(22.72, 8.10), (28.00, 8.10)], TI)
W([(A2, 4.00), (21.40, 4.00)], TI)
W([(A2, 6.00), (21.40, 6.00)], TI)
W([(A2, 8.00), (21.40, 8.00)], TI)
W([(A2, 9.00), (21.40, 9.00)], TI)

L(14.5, 10.2, "living", 1)
L(17.6, 10.2, "corridor", 1)
L(19.9, 10.4, "corridor", 1)
L(19.9, 8.5, "storeroom", 1)
L(19.9, 7.0, "bathroom", 1)
L(19.9, 5.0, "bathroom", 1)
L(19.9, 2.0, "kitchen", 1)
L(22.0, 6.0, "corridor", 1)
L(24.5, 2.2, "bedroom", 1)
L(24.5, 6.1, "bedroom", 1)
L(24.5, 9.9, "bedroom", 1)

D(A_SN, 10.20, 1.00, "entrance")
D(21.40, 2.00, 0.80, "room")
D(21.40, 5.00, 0.80, "room")
D(21.40, 7.00, 0.80, "room")
D(19.90, 9.00, 0.80, "room")
D(22.72, 2.20, 0.80, "room")
D(22.72, 6.80, 0.80, "room")
D(22.72, 9.90, 0.80, "room")


def build():
    walls = [{"path": [to_world(a, b) for (a, b) in p], "thickness": t} for p, t in WALLS]
    labels = []
    for a, b, ty, u in LABELS:
        d = {"at": to_world(a, b), "type": ty}
        if u is not None:
            d["unit"] = u
        labels.append(d)
    doors = [{"at": to_world(a, b), "width": w, "kind": k} for a, b, w, k in DOORS]
    return {"facade": F, "walls": walls, "labels": labels, "doors": doors}


# ------------------------------------------------------------------ converter
def wall_polys(layout):
    ps = []
    for w in layout["walls"]:
        ls = LineString(w["path"])
        t = w["thickness"]
        if t > 0:
            ps.append(ls.buffer(t / 2.0, cap_style=2, join_style=2))
    return ps


def convert(layout):
    F = layout["facade"]
    inner = OUTLINE.buffer(-F, join_style=2)
    wp = wall_polys(layout)
    slab = unary_union(wp) if wp else Polygon()
    free = inner.difference(slab)
    for w in layout["walls"]:
        if w["thickness"] == 0:
            free = free.difference(LineString(w["path"]).buffer(0.002, cap_style=2))
    free = free.difference(unary_union(CORES))
    parts = []
    for g in (free.geoms if hasattr(free, "geoms") else [free]):
        if isinstance(g, Polygon) and g.area > 0.02:
            parts.append(g)
    spaces = []
    for lb in layout["labels"]:
        pt = Point(lb["at"])
        hit = [i for i, p in enumerate(parts) if p.contains(pt)]
        if len(hit) != 1:
            print("LABEL MISS", lb, len(hit))
            spaces.append(None)
            continue
        spaces.append({"poly": parts[hit[0]], "type": lb["type"], "unit": lb.get("unit"), "idx": hit[0]})
    unl = [p.area for i, p in enumerate(parts) if i not in {s["idx"] for s in spaces if s}]
    return inner, slab, parts, spaces, unl


def door_links(layout, parts):
    links = []
    for d in layout["doors"]:
        p = np.array(d["at"], dtype=float)
        best = None
        for w in layout["walls"]:
            ls = LineString(w["path"])
            dist = ls.distance(Point(p))
            if dist < 0.06 and (best is None or dist < best[0]):
                best = (dist, w)
        if best is None:
            print("DOOR NO WALL", d)
            links.append(None)
            continue
        w = best[1]
        cs = list(w["path"])
        # local direction
        seg = None
        for a, b in zip(cs[:-1], cs[1:]):
            if LineString([a, b]).distance(Point(p)) < 0.06:
                seg = (np.array(a), np.array(b))
                break
        dv = seg[1] - seg[0]
        dv = dv / np.linalg.norm(dv)
        n = np.array([-dv[1], dv[0]])
        h = max(w["thickness"] / 2.0, 0.0) + 0.25
        probe = LineString([p - n * h, p + n * h]).buffer(0.02)
        touch = [i for i, g in enumerate(parts) if g.intersects(probe)]
        links.append((touch, d, dv, n))
    return links


def report(layout):
    inner, slab, parts, spaces, unl = convert(layout)
    links = door_links(layout, parts)
    print("plate %.2f inner %.2f walls %.2f" % (OUTLINE.area, inner.area, slab.area))
    print("unlabeled parts: %d  total %.2f m2" % (len(unl), sum(unl)))
    covered = sum(s["poly"].area for s in spaces if s) + slab.area + sum(c.area for c in CORES) + (OUTLINE.area - inner.area)
    print("coverage %.2f%%" % (100 * covered / OUTLINE.area))
    nets = {}
    for s in spaces:
        if s is None:
            continue
        u = s["unit"]
        print("  %-9s u=%s  %6.2f  bbox=%s" % (s["type"], u, s["poly"].area,
              tuple(round(v, 2) for v in s["poly"].bounds)))
        if u is not None:
            nets[u] = nets.get(u, 0) + s["poly"].area
    for u in sorted(nets):
        tgt = INPUT["programme"][u]["net_area"]
        print("UNIT %d net %.2f target %d  dev %+.1f%%" % (u, nets[u], tgt, 100 * (nets[u] / tgt - 1)))
    corr = sum(s["poly"].area for s in spaces if s and s["unit"] is None)
    print("public corridor %.2f = %.2f%% of plate" % (corr, 100 * corr / OUTLINE.area))
    return parts, spaces, links


if __name__ == "__main__":
    lay = build()
    with open("layout.json", "w") as f:
        json.dump(lay, f)
    report(lay)
