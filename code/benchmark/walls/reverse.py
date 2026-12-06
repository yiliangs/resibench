"""Reverse converter: a built floor's reference layout (answers/<fid>.json, the layout the
grader's --built path grades) restated in the wall format, for the coverage round trip.

The restatement is mechanical and exact by construction, not an architect's drawing:
  - an edge on the outline or on a given core needs nothing;
  - an edge shared by two touching spaces gets a zero-thickness boundary;
  - two facing edges of different spaces, parallel within ANG_TOL, with nothing between them
    and at most the grader's thickest wall (grade.WALL_MAX) apart, get one wall whose face is
    the first edge and whose thickness is the nearer distance to the second; when the second is
    not exactly parallel, it is closed by a zero-thickness boundary on itself (the thin wedge
    between is an unlabelled face);
  - what is left of an edge is closed by a zero-thickness boundary along it, so a gap wider
    than any wall (a void, duct or shaft the dataset leaves untagged) is an unlabelled face.
Labels sit at a point inside each room and corridor; doors are stated at the
centre of the built door polygon with its long side as the width. The facade is 0: exterior
walls are stated as walls like any other.
"""
from __future__ import annotations

import math

ANG_TOL = 0.02    # rad, two edges are parallel within this
OFF_TOL = 0.01    # m, a gap narrower than this gets no wall (each side is closed by a boundary)
EPS_AREA = 1e-6   # m2, an overlap below this is no overlap
MIN_LEN = 0.002   # m, shorter edge pieces are ignored


def _merge(iv):
    iv = sorted(iv)
    out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 1e-9:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def _minus(span, covered):
    a, b = span
    out, cur = [], a
    for c0, c1 in _merge(covered):
        if c1 <= cur or c0 >= b:
            continue
        if c0 > cur:
            out.append((cur, min(c0, b)))
        cur = max(cur, c1)
    if cur < b:
        out.append((cur, b))
    return [(x, y) for x, y in out if y - x >= 1e-6]


class Edge:
    __slots__ = ("p", "u", "n", "L", "owner", "cov")

    def __init__(self, p, q, owner):
        self.p = p
        self.L = math.dist(p, q)
        self.u = ((q[0] - p[0]) / self.L, (q[1] - p[1]) / self.L)
        self.n = (self.u[1], -self.u[0])   # outward for a counter-clockwise exterior / cw hole
        self.owner = owner
        self.cov = []

    def at(self, s, off=0.0):
        return (self.p[0] + s * self.u[0] + off * self.n[0], self.p[1] + s * self.u[1] + off * self.n[1])

    def s_of(self, x):
        return (x[0] - self.p[0]) * self.u[0] + (x[1] - self.p[1]) * self.u[1]

    def off_of(self, x):
        return (x[0] - self.p[0]) * self.n[0] + (x[1] - self.p[1]) * self.n[1]


def _edges(g, owner):
    from shapely.geometry.polygon import orient
    g = orient(g, 1.0)
    out = []
    for ring in [g.exterior, *g.interiors]:
        cs = list(ring.coords)
        for i in range(len(cs) - 1):
            if math.dist(cs[i], cs[i + 1]) >= MIN_LEN:
                out.append(Edge(cs[i], cs[i + 1], owner))
    return out


def _rect(e, s0, s1, o0, o1):
    from shapely.geometry import Polygon
    return Polygon([e.at(s0, o0), e.at(s1, o0), e.at(s1, o1), e.at(s0, o1)])


def reverse(ans, inst, G=None):
    """The wall-format dict that restates the reference answer `ans` on instance `inst`."""
    import shapely
    from shapely.geometry import LineString, Polygon
    from shapely.strtree import STRtree
    from walls import _band, grader   # walls.py sits beside this file
    if G is None:
        G = grader()
    PAIR_MAX = G.WALL_MAX   # m, widest gap one wall may close: the grader's thickest wall
    outline = Polygon(inst["outline"])
    if not outline.is_valid:
        outline = outline.buffer(0)

    def polys(obj):
        g = G.to_poly(obj)
        g = g if g.is_valid else shapely.make_valid(g)
        return [q for q in ([g] if g.geom_type == "Polygon" else getattr(g, "geoms", []))
                if q.geom_type == "Polygon" and q.area > 0]

    # spaces: (geometry, label or None, solid?)  solid = a given core, subtracted by the converter
    spaces, labels = [], []
    for u in ans["units"]:
        for r in u["rooms"]:
            for g in polys(r["polygon"]):
                spaces.append((g, True, False))
                p = g.representative_point()
                labels.append({"at": [p.x, p.y], "type": r["type"], "unit": u["unit_index"]})
    for c in ans["corridors"]:
        for g in polys(c):
            spaces.append((g, True, False))
            p = g.representative_point()
            labels.append({"at": [p.x, p.y], "type": "corridor"})
    for c in ans.get("cores", []):
        for g in polys(c["polygon"]):
            spaces.append((g, False, True))
    for o in ans.get("other_public", []):
        for g in polys(o["polygon"]):
            spaces.append((g, False, False))

    geoms = [g for g, _, _ in spaces]
    tree = STRtree(geoms)
    edges = [e for k, (g, _, _) in enumerate(spaces) for e in _edges(g, k)]
    # the outside of the outline as a pseudo-space facing inward (reversed outline edges)
    out_edges = []
    oc = list(shapely.geometry.polygon.orient(outline, 1.0).exterior.coords)
    for i in range(len(oc) - 1):
        if math.dist(oc[i], oc[i + 1]) >= MIN_LEN:
            out_edges.append(Edge(oc[i + 1], oc[i], -1))
    all_edges = edges + out_edges
    etree = STRtree([LineString([e.p, e.at(e.L)]) for e in all_edges])
    ring = outline.exterior

    def clear(R):
        """R enters no space."""
        for k in tree.query(R):
            if geoms[k].intersection(R).area > EPS_AREA:
                return False
        return True

    walls = []
    # 1. pieces on the outline, on a given core, or shared with a touching space
    for e in edges:
        seg = LineString([e.p, e.at(e.L)])
        on = seg.intersection(ring.buffer(1e-6))
        for part in getattr(on, "geoms", [on]):
            if part.geom_type == "LineString" and part.length >= MIN_LEN:
                xs = sorted(e.s_of(c) for c in part.coords)
                e.cov.append((xs[0], xs[-1]))
        for k in tree.query(seg.buffer(1e-6)):
            if k == e.owner:
                continue
            g, lab, solid = spaces[k]
            sh = seg.intersection(g.boundary.buffer(1e-6))
            for part in getattr(sh, "geoms", [sh]):
                if part.geom_type != "LineString" or part.length < MIN_LEN:
                    continue
                xs = sorted(e.s_of(c) for c in part.coords)
                e.cov.append((xs[0], xs[-1]))
                if not solid and e.owner < k:   # one zero-thickness boundary per shared piece
                    walls.append({"path": [list(e.at(xs[0])), list(e.at(xs[-1]))], "thickness": 0})

    def line(e, a, b):
        walls.append({"path": [list(e.at(a)), list(e.at(b))], "thickness": 0})

    # 2. paired walls between facing edges (parallel within ANG_TOL): the wall's inner face is
    # edge e, its thickness the nearer distance to f over the shared stretch; when f is not
    # exactly parallel, f's stretch is closed by a zero-thickness boundary on f itself
    # (unlabelled spaces and given cores are paired too, so that a door between them has a wall)
    labelled = {k for k, (_, lab, _) in enumerate(spaces) if lab}
    for e in sorted(edges, key=lambda e: e.owner not in labelled):
        reach = _rect(e, 0, e.L, 0, PAIR_MAX)
        cands = []
        for j in etree.query(reach):
            f = all_edges[j]
            if f.owner == e.owner:
                continue
            if e.u[0] * f.u[0] + e.u[1] * f.u[1] > -math.cos(ANG_TOL):
                continue
            q = f.at(f.L)
            s0, s1 = sorted((e.s_of(f.p), e.s_of(q)))
            s0, s1 = max(s0, 0.0), min(s1, e.L)
            if s1 - s0 < MIN_LEN:
                continue
            # f's distance from e at the two ends of the shared stretch
            fa_, fb_ = f.s_of(e.at(s0)), f.s_of(e.at(s1))
            d0, d1 = e.off_of(f.at(fa_)), e.off_of(f.at(fb_))
            if min(d0, d1) <= OFF_TOL or max(d0, d1) > PAIR_MAX:
                continue
            cands.append((min(d0, d1), abs(d0 - d1), s0, s1, f))
        for d, skew, s0, s1, f in sorted(cands, key=lambda c: c[0]):
            for a, b in _minus((s0, s1), e.cov):
                fa, fb = sorted((f.s_of(e.at(a)), f.s_of(e.at(b))))
                if f.owner >= 0 and _minus((fa, fb), f.cov) != [(fa, fb)]:
                    continue  # the facing stretch is partly closed already
                if not clear(_rect(e, a, b, 0, d)):
                    continue
                walls.append({"path": [list(e.at(a, d / 2)), list(e.at(b, d / 2))], "thickness": d})
                e.cov.append((a, b))
                if f.owner >= 0:
                    if skew > 1e-6 and f.owner in labelled:
                        line(f, fa, fb)
                    f.cov.append((fa, fb))

    # 3. what is left of an edge is closed by a zero-thickness boundary along the edge itself
    for e in edges:
        if e.owner not in labelled:
            continue
        for a, b in _minus((0.0, e.L), e.cov):
            line(e, a, b)
            e.cov.append((a, b))

    # 4. doors; a door whose centre lies in no wall stated so far (its gap was closed by
    # boundaries, not by a wall) gets a wall the size of the door opening to sit in
    from shapely.geometry import Point
    bands = [(LineString(w["path"]), w["thickness"]) for w in walls if w["thickness"] > 0]
    btree = STRtree([b for b, _ in bands]) if bands else None
    doors = []
    for d in ans["doors"]:
        for g in polys(d["polygon"]):
            r = g.minimum_rotated_rectangle
            cs = list(r.exterior.coords)
            l01, l12 = math.dist(cs[0], cs[1]), math.dist(cs[1], cs[2])
            w, t = max(l01, l12), min(l01, l12)
            c = r.centroid
            doors.append({"at": [c.x, c.y], "width": w, "kind": d["kind"]})
            a, b = (cs[0], cs[1]) if l01 >= l12 else (cs[1], cs[2])
            ux, uy = (b[0] - a[0]) / w, (b[1] - a[1]) / w

            def along(ln):   # the band's direction at c is the door's, within 5 degrees
                p, q = ln.coords[0], ln.coords[-1]
                L = math.dist(p, q)
                return abs((q[0] - p[0]) * ux + (q[1] - p[1]) * uy) / L >= math.cos(math.radians(5))
            inside = btree is not None and any(
                bands[k][0].distance(c) - bands[k][1] / 2 <= -0.005 and along(bands[k][0])
                for k in btree.query(c.buffer(1.0)))
            if inside:
                continue
            path = [[c.x - ux * w / 2, c.y - uy * w / 2], [c.x + ux * w / 2, c.y + uy * w / 2]]
            while t >= 0.02:
                if clear(_band(path, t)):
                    walls.append({"path": path, "thickness": t})
                    break
                t /= 2
    return {"facade": 0, "walls": walls, "labels": labels, "doors": doors}
