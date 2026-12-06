"""Room shape reading for the architects' rules on niches (tier 4 of benchmark/clauses.toml).

A niche is a piece of a room outside the room's largest inscribed rectangle, taken in the room's
dominant wall direction. facade_niche counts the bedrooms, living rooms, dining rooms and kitchens holding
a niche at a step of the building outline (every bounding corner made by the floor outline or a core);
room_niche counts those holding a niche with at least one corner made by the plan's own walls. A measure
takes the unit's archgeo view (archgeo.UnitGeo) and the clause values, and returns the number of rooms that
break it, or None where the unit has no such room. The constants below are tolerances of the reading,
not limits; every limit comes from the clause values.
"""
from __future__ import annotations

import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.polygon import orient

from archgeo import DOOR_BUF, OPEN, _memo, adiff, mrr, polys

STEP = 0.10        # no clause: drawing noise tolerance, not a rule; steps and notches under 0.10 m are removed before the reading (agent judgment, noise only)
TURN_MIN = 10.0    # no clause: drawing noise tolerance, not a rule; a vertex turning less than 10 degrees is collinear (agent judgment, noise only)
CELL = 0.05        # no clause: search parameter, not a rule; raster pitch of the inscribed-rectangle search, each side then refined (agent judgment, run time)
REFINE = 0.01      # no clause: search parameter, not a rule; the refinement step of the rectangle sides (agent judgment, run time)
ARM_MIN = 0.25     # no clause: sliver tolerance, not a rule; a piece under 0.25 m2 is a sliver, not a niche (agent judgment, noise only)
SHELL_D = 0.55     # no clause: shell reading tolerance, not a rule; a room edge within 0.55 m of the outline or a core, parallel to it, lies on the shell (agent judgment: walls are at most 0.45 m)
SHELL_SHARE = 0.7  # no clause: shell reading tolerance, not a rule; share of an edge's sample points within SHELL_D of a parallel shell edge (agent judgment, noise only)
PAR_DEG = 10.0     # no clause: parallel tolerance, not a rule; of the shell test (agent judgment, noise only)
OPEN_MIN = 0.30    # no clause: contact tolerance, not a rule; an open stretch to another room under 0.30 m is a corner contact, not an opening (agent judgment)
PORT_IN = 0.12     # no clause: contact tolerance, not a rule; a door or opening belongs to a piece when half of it lies within 0.12 m of it (agent judgment, noise only)
CORNER_NEAR = 0.05  # no clause: contact tolerance, not a rule; a reflex corner bounds a piece when within 0.05 m of it (agent judgment, noise only)
TARGET = ("bedroom", "living", "dining", "kitchen")   # the rooms the two rules name


def _largest(g):
    ps = polys(g)
    return max(ps, key=lambda p: p.area) if ps else None


def dominant_angle(g):
    """Length-weighted circular mean of the edge directions modulo 90 degrees."""
    xs = list(g.exterior.coords)
    sx = sy = 0.0
    for (x0, y0), (x1, y1) in zip(xs, xs[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        a = math.atan2(y1 - y0, x1 - x0)
        sx += L * math.cos(4 * a)
        sy += L * math.sin(4 * a)
    return math.degrees(math.atan2(sy, sx) / 4)


def _simplify(g):
    m = dict(join_style="mitre", mitre_limit=10.0)
    s = _largest(g.buffer(STEP / 2, **m).buffer(-STEP, **m).buffer(STEP / 2, **m))
    if s is None:
        return None
    return orient(Polygon(s.simplify(0.01).exterior), 1.0)   # a hole (a column) does not change the shape reading


def _reflex(s):
    xs = list(s.exterior.coords)[:-1]
    n = len(xs)
    out = []
    for k in range(n):
        (x0, y0), (x1, y1), (x2, y2) = xs[k - 1], xs[k], xs[(k + 1) % n]
        turn = math.degrees((math.atan2(y2 - y1, x2 - x1) - math.atan2(y1 - y0, x1 - x0) + math.pi)
                            % (2 * math.pi) - math.pi)
        if turn < -TURN_MIN and min(math.dist((x0, y0), (x1, y1)), math.dist((x1, y1), (x2, y2))) >= STEP:
            out.append(((x0, y0), (x1, y1), (x2, y2)))
    return out


def max_rect(s):
    """Largest axis-aligned rectangle inside s: the largest rectangle of a CELL raster (histogram stack, so
    the search is deterministic), then each side grown in REFINE steps while the rectangle stays inside."""
    x0, y0, x1, y1 = s.bounds
    nx, ny = max(1, int((x1 - x0) / CELL)), max(1, int((y1 - y0) / CELL))
    X, Y = np.meshgrid(x0 + (np.arange(nx) + 0.5) * CELL, y0 + (np.arange(ny) + 0.5) * CELL)
    inside = shapely.contains_xy(s, X, Y)
    best, bi = 0, None
    h = np.zeros(nx, dtype=int)
    for j in range(ny):
        h = np.where(inside[j], h + 1, 0)
        hl = h.tolist() + [0]
        st = []
        for i, cur in enumerate(hl):
            start = i
            while st and st[-1][1] >= cur:
                si, sh = st.pop()
                if sh * (i - si) > best:
                    best, bi = sh * (i - si), (si, i, j - sh + 1, j + 1)
                start = si
            st.append((start, cur))
    if bi is None:
        return None
    i0, i1, j0, j1 = bi
    r = [x0 + i0 * CELL, y0 + j0 * CELL, x0 + i1 * CELL, y0 + j1 * CELL]
    sb = s.buffer(1e-6)
    for _ in range(20):
        if sb.contains(box(*r)):
            break
        r = [r[0] + REFINE, r[1] + REFINE, r[2] - REFINE, r[3] - REFINE]
    for side, d in ((0, -REFINE), (1, -REFINE), (2, REFINE), (3, REFINE)):
        for _ in range(30):
            t = list(r)
            t[side] += d
            if not sb.contains(box(*t)):
                break
            r = t
    return box(*r)


def _shell_segs(ug, theta):
    """Segments of the floor outline and the cores, rotated by -theta, with their directions."""
    rings = []
    ol = ug.outline
    if ol is not None:
        for p in polys(ol):
            rings += [p.exterior] + list(p.interiors)
    for c in ug.u.get("cores") or []:
        for p in polys(c):
            rings += [p.exterior] + list(p.interiors)
    segs = []
    for ring in rings:
        cs = list(affinity.rotate(LineString(ring.coords), -theta, origin=(0, 0)).coords)
        for a, b in zip(cs, cs[1:]):
            if math.dist(a, b) > 1e-6:
                segs.append((LineString([a, b]), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))))
    return segs


def _on_shell(segs, a, b):
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    par = [s for s, sa in segs if adiff(ang, sa) <= PAR_DEG]
    if not par:
        return False
    n = max(5, int(math.dist(a, b) / 0.05))
    pts = [Point(a[0] + (b[0] - a[0]) * (k + 0.5) / n, a[1] + (b[1] - a[1]) * (k + 0.5) / n) for k in range(n)]
    return sum(1 for p in pts if any(s.distance(p) <= SHELL_D for s in par)) / n >= SHELL_SHARE


def niches(ug, i):
    """The pieces of room i outside its largest inscribed rectangle, each {area, mouth, fill, ports, kinds}:
    mouth, the length of its boundary on the rectangle; fill, its area over its minimum rotated rectangle;
    ports, the doors and openings (OPEN_MIN or more) of the room that belong to it; kinds, the set of its
    bounding reflex corners, each "shell" (both edges on the outline or a core), "author" (neither) or
    "mixed". Empty for a room with no reflex corner."""
    def f():
        g = _largest(ug.geoms[i])
        if g is None or g.area <= 0:
            return []
        theta = dominant_angle(g)
        s = _simplify(affinity.rotate(g, -theta, origin=(0, 0)))
        if s is None or s.area <= 0:
            return []
        corners = _reflex(s)
        if not corners:
            return []
        segs = _shell_segs(ug, theta)
        cpts = []
        for p0, p1, p2 in corners:
            e1, e2 = _on_shell(segs, p0, p1), _on_shell(segs, p1, p2)
            cpts.append((Point(p1), "shell" if e1 and e2 else ("author" if not (e1 or e2) else "mixed")))
        rect = max_rect(s)
        if rect is None:
            return []
        ports = []
        for _k, dg, _w, db in ug.dbuf:
            if db.intersects(ug.geoms[i]):
                ports.append(affinity.rotate(dg, -theta, origin=(0, 0)))
        for j, h in enumerate(ug.geoms):
            if j != i and ug.geoms[i].distance(h) < OPEN:
                st = ug.geoms[i].boundary.intersection(h.buffer(OPEN))
                if st.length >= OPEN_MIN:
                    ports.append(affinity.rotate(st, -theta, origin=(0, 0)))
        out = []
        for p in polys(s.difference(rect)):
            p = _largest(p.buffer(-0.03, join_style="mitre").buffer(0.03, join_style="mitre"))
            if p is None or p.area < ARM_MIN:
                continue
            pb = p.buffer(PORT_IN)
            held = 0
            for pg in ports:
                if pg.area > 0:
                    m, mm = pg.area, pg.intersection(pb).area
                else:
                    m, mm = pg.length, pg.intersection(pb).length
                held += m > 0 and mm / m >= 0.5
            sm, lg, _a = mrr(p)
            out.append({"area": p.area, "mouth": p.boundary.intersection(rect.buffer(0.02)).length,
                        "fill": p.area / (sm * lg) if sm * lg > 0 else 0.0, "ports": held,
                        "kinds": {k for pt, k in cpts if pt.distance(p) < CORNER_NEAR}})
        return out
    return _memo(ug, ("niches", i), f)


def _is_niche(x, v):
    """A piece that holds no door or opening, of v["area_min_m2"] or more, at least v["depth_share_min"]
    as deep as its mouth is wide (depth = area / mouth) and filling v["fill_min"] of its own rectangle."""
    return (x["ports"] == 0 and x["area"] >= v["area_min_m2"] - 1e-9 and x["mouth"] > 0.05
            and x["area"] / x["mouth"] >= v["depth_share_min"] * x["mouth"] - 1e-9
            and x["fill"] >= v["fill_min"] - 1e-9)


def _count(ug, v, shell):
    ti = ug.idx(*TARGET)
    if not ti:
        return None
    n = 0
    for i in ti:
        for x in niches(ug, i):
            if _is_niche(x, v) and x["kinds"] and ((x["kinds"] == {"shell"}) == shell):
                n += 1
                break
    return n


def facade_niche(ug, v):
    """Bedrooms, living rooms, dining rooms and kitchens holding a niche bounded only by reflex corners whose
    two edges lie on the floor outline or a core."""
    return _count(ug, v, True)


def room_niche(ug, v):
    """Bedrooms, living rooms, dining rooms and kitchens holding a niche bounded by at least one corner the
    plan's own walls make (an author or mixed corner)."""
    return _count(ug, v, False)


RULES = {"facade_niche": facade_niche, "room_niche": room_niche}
