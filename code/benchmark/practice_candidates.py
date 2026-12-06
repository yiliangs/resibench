"""Measure five candidate practice rules on the built floors the practice tier is calibrated on.

  python -E benchmark/practice_candidates.py [--data data/msd/v2] [--run run9]
        [--out DIR] [--limit N] [--floors ID ...] [--seed 20261106] [--room-as-living]

Run from the repository root. The built set is every floor with status "ok" in
<data>/corpus_out/<run>/records.jsonl (corpus/run_corpus.py; run9 is the set
practice_thresholds.json is calibrated on: 3,085 eligible floors, 10,509 units, cores-given).
Each floor's built layout is rebuilt in memory with the corpus driver's builder
(build_instances.build through run_corpus.bi()); structural walls never enter the room
geometry these rules read. Each rebuilt floor is checked
against its record (unit count, and per unit the smallest kitchen and bathroom area and the
circulation breaks) and a mismatch is counted and printed.

The rules come from the owner's rulings on the sibling ArchMark benchmark, mapped onto the MSD
v2 vocabulary (living, kitchen, dining, bedroom, bathroom, corridor, storeroom, balcony):

1. exposed corner: every convex vertex of the unit's room union whose two incident edges lie on
   the floor outline is held by a living room (variant A) or a living room or bedroom (B);
2. window edge: every living room and bedroom has at least T m of edge on the outline, measured
   as grade.check_window measures L, with and without its balcony credit, T in 3.2, 2.5, 2.0 m;
   also measured on a tight zone without the zone's corner extensions (see window_lengths);
3. area order, five sub-rules (see area_order);
4. hall slack: no in-unit corridor keeps every reached room reached with 0.9 m cut from an end;
5. foyer: a corridor entrance room is at most 1.25 times the largest bathroom and touches the
   living room directly or through one other corridor;
6. glazing area (PBG s.302(2), window area at least one tenth of the floor area): every living
   room and bedroom has facade length times h at least 0.1 times its area, h in 1.2, 1.4,
   1.6 m, with the balcony credit, and at h 1.4 also without it (see facade_edges);
7. daylight reach: every living room and bedroom has at least c of its area within D of its
   facade edge and seen from it, D in 4 to 7 m, c in 0.8, 0.9, 0.95 (see reach).

Writes <out>/practice_candidates.json (per unit results) and <out>/summary.md. Nothing here is
graded; grade.py is imported and not changed.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade as G  # noqa: E402

DATA_DEFAULT = Path("data/msd/v2")
SEED = 20261106

# Rule 1, exposed corner (geometry and constants in grade.py)
CORNER_ROOMS = {"A": {"living"}, "B": {"living", "bedroom"}}
# Rule 1, variant C (round 2)
MERGE_EDGES = (1.0, 1.5)  # m, round 3: the merge edge also measured at these
# Rule 11, zone division (round 4)
ZONE_STEP = 0.2     # m, grid pitch of the walk inside a corridor (variant iii)
ZONE_PASS = 0.5     # m, a bedroom door this much nearer the way in than the way on is passed
# Rule 2, window edge
WIN_THRESHOLDS = (3.2, 2.5, 2.0)
WIN_MEASURES = ("L", "L_balcony", "tight", "tight_balcony")
# Rule 3, area order
KITCHEN_LIVING = (0.25, 0.67)
STORE_BATH = 1.25
# Rule 4, hall slack
HALL_CUT = 0.9      # m
# Rule 8, living room shape (round 2)
SHAPE_STEP = 0.25   # m, grid of the inscribed rectangle search
SHAPE_T = (0.6, 0.7, 0.8)
ENTRY_EXEMPT = 1.0  # m, round 2: an end strip within this of the entrance door is the foyer
# Round 3, rule 4c dead end
DEAD_A = (1.0, 1.5, 2.0, 3.0)  # m2, a corridor end past its last way in larger than this is refused
# the line of record (round 4: floor 3163 unit 3, 2.23 m2, a borderline pass, and every owner
# mark of rounds 2 to 4 agree with it); P11 of the grader until the hallway end replaced it
# (Author decision, 2026-11-18)
DEAD_LINE = 3.0
# Round 3, rule 8 neck
NECK_STEP = 0.1     # m, grid of the neck width search
NECK_MAX = 4.0      # m, the search stops here (no neck)
NECK_PART = 2.0     # m2, a part of the eroded room counts when it grows back to at least this
NECK_T = (0.9, 1.2, 1.5)  # m, a living room with a neck narrower than this is refused
# Round 3, rule 9 kitchen attached to the living room
KL_L = (1.0, 1.5, 2.0)  # m, open boundary between a kitchen and a living room
# Rule 5, foyer
FOYER_BATH = 1.25
# Rule 6, glazing area
GLAZE_H = (1.2, 1.4, 1.6)   # m, glazing height available on the facade
# Rule 7, daylight reach
REACH_D = (4.0, 5.0, 6.0, 7.0)  # m
REACH_C = (0.5, 0.8, 0.9, 0.95)
# Round 2, facade variant F3 and its ground truth
WINDOW_GT = 0.3     # m, a room has a window when an MSD WINDOW opening lies within this of it


# ---------------------------------------------------------------- rule 2


def _band(a, u, w, s0, s1, big=1e3):
    """The band s0 <= s <= s1 along axis u from a, as a polygon."""
    from shapely.geometry import Polygon

    def pt(s, t):
        return (a[0] + s * u[0] + t * w[0], a[1] + s * u[1] + t * w[1])
    return Polygon([pt(s0, -big), pt(s1, -big), pt(s1, big), pt(s0, big)])


def dead_ends(rooms, doors, entrance):
    """Moved from grade.py when the hallway end replaced the dead end (P11) on 2026-11-18;
    this probe is its only reader. Round 3, rule 4 reframed by the owner (a closet-sized dead end is fine, a squarish place at
    a corridor end is a bad plan): per in-unit corridor and end of the long axis of its minimum
    rotated rectangle, the part of the corridor past the last way in at that end, as
    [(corridor index, end 0 or 1, area m2, least width m, geometry or None)]. A way in is a door
    (buffered by G.ep.DOOR_BUF) touching the corridor and another room of the unit, the entrance
    door touching the corridor, or the corridor boundary within grade.OPEN of another room of the
    unit (an open side, at least 0.3 m long). Each way in is projected onto the axis; the dead end
    at end 0 is the corridor below the lowest projection, at end 1 above the highest. Least width:
    the short side of the dead end's minimum rotated rectangle. None when the unit has no
    corridor; a corridor with no way in is skipped."""
    import shapely
    cor = [i for i, (t, g) in enumerate(rooms) if t == "corridor" and g.area > 0]
    if not cor:
        return None
    out = []
    for i in cor:
        g = rooms[i][1]
        a, u, w = G._axis(g)

        def proj(geom):
            return [(x - a[0]) * u[0] + (y - a[1]) * u[1] for x, y in shapely.get_coordinates(geom)]
        ways = []
        for d in list(doors) + [entrance]:
            db = d.buffer(G.ep.DOOR_BUF)
            if not db.intersects(g):
                continue
            if d is entrance or any(db.intersects(h) for j, (_t, h) in enumerate(rooms) if j != i and h.area > 0):
                ways.append(proj(db.intersection(g.buffer(0.3))))
        for j, (_t, h) in enumerate(rooms):
            if j != i and h.area > 0 and g.distance(h) < G.OPEN:
                side = g.boundary.intersection(h.buffer(G.OPEN))
                if side.length > 0.3:
                    ways.append(proj(side))
        ways = [p for p in ways if p]
        if not ways:
            continue
        lo, hi = min(min(p) for p in ways), max(max(p) for p in ways)
        gs = proj(g.exterior)
        for end, (s0, s1) in ((0, (min(gs) - 1.0, lo)), (1, (hi, max(gs) + 1.0))):
            q = g.intersection(_band(a, u, w, s0, s1)) if s1 > s0 else None
            if q is None or q.is_empty or q.area < 1e-6:
                out.append((i, end, 0.0, 0.0, None))
                continue
            xs = list(q.minimum_rotated_rectangle.exterior.coords)
            wd = min(math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2])) if len(xs) >= 4 else 0.0
            out.append((i, end, q.area, wd, q))
    return out


def window_lengths(rooms, outline):
    """Per living room and bedroom: (index, {measure: m}). L and its balcony credit as
    grade.check_window (L, outline length within the room buffered by WIN_TOL with mitre joins;
    the credit, the unit's balcony boundary length in the same zone, the room passing on the
    larger); tight and tight_balcony the same in tight_zone."""
    ring = outline.exterior
    balc = [g for t, g in rooms if t == "balcony" and g.area > 0]
    out = []
    for i, (t, g) in enumerate(rooms):
        if t not in G.HABITABLE or g.area <= 0:
            continue
        zone = g.buffer(G.WIN_TOL, join_style="mitre")
        tz = G.tight_zone(g)
        L = ring.intersection(zone).length
        Lb = sum(b.exterior.intersection(zone).length for b in balc)
        T = ring.intersection(tz).length
        Tb = sum(b.exterior.intersection(tz).length for b in balc)
        out.append((i, {"L": L, "L_balcony": max(L, Lb), "tight": T, "tight_balcony": max(T, Tb)}))
    return out


# ---------------------------------------------------------------- rules 6 and 7


def balcony_door(g, doors, balconies, tol=WINDOW_GT):
    """True when some door lies within tol of the room and within tol of a balcony: a glazed
    balcony door, which MSD records as a DOOR opening, not a WINDOW."""
    import shapely
    if not doors or not balconies:
        return False
    near = [d for d in doors if shapely.dwithin(d, g, tol)]
    return any(shapely.dwithin(d, b, tol) for d in near for b in balconies)


def has_window(g, windows, tol=WINDOW_GT):
    """True when some MSD WINDOW opening lies within tol of the room's boundary."""
    import shapely
    return bool(windows) and bool(shapely.dwithin(windows, g.boundary, tol).any())


def daylight(rooms, outline, floor=None, doors=()):
    """Per living room and bedroom: (index, {"area", "facade" (F1, outline only, m), "facade_b"
    (F2, with the unit's balconies, m), "facade_f3" (F3, m), "reach" and "reach_f3" ({D: lit
    share} from the F2 and F3 facade), "convex", "window" (an MSD WINDOW row at the room, None
    without floor data), "f3" (the F3 segments), and "facade_f4", "reach_f4", "f4" the same for
    F4 (F3 and every access gallery, see is_gallery), and "facade_f5", "reach_f5", "f5" for F5
    (round 3: F4 and every public staircase on the outline)}). floor: floor_geometry's dict; without it
    F3 and F4 read as F2."""
    balc = [g.exterior for t, g in rooms if t == "balcony" and g.area > 0]
    extra = ([b.exterior for b in floor["balconies"]] + [q.boundary for q in floor["gaps"]]
             if floor else [])
    gall = [q.exterior for q in floor.get("galleries", [])] if floor else []
    stair = [q.exterior for q in floor.get("stairs", [])] if floor else []

    def L(segs):
        return sum(math.dist(a, b) for a, b in segs)
    out = []
    for i, (t, g) in enumerate(rooms):
        if t not in G.HABITABLE or g.area <= 0:
            continue
        fo, fb, f3, f4, f5 = G.facade_variants(g, [[outline.exterior], balc, extra, gall, stair])
        rc, cv = G.reach(g, fb, REACH_D)
        rc3 = rc if abs(L(f3) - L(fb)) < 1e-9 else G.reach(g, f3, REACH_D)[0]
        rc4 = rc3 if abs(L(f4) - L(f3)) < 1e-9 else G.reach(g, f4, REACH_D)[0]
        rc5 = rc4 if abs(L(f5) - L(f4)) < 1e-9 else G.reach(g, f5, REACH_D)[0]
        out.append((i, {"area": g.area, "facade": L(fo), "facade_b": L(fb), "facade_f3": L(f3),
                        "facade_f4": L(f4), "facade_f5": L(f5), "reach": rc, "reach_f3": rc3,
                        "reach_f4": rc4, "reach_f5": rc5, "convex": cv, "f3": f3, "f4": f4, "f5": f5,
                        "window": has_window(g, floor["windows"]) if floor else None,
                        "balcony_door": balcony_door(g, doors, floor["balconies"]) if floor else None}))
    return out


# ---------------------------------------------------------------- rule 3

def area_order(rooms):
    """The five area-order sub-rules of one unit, each True (passes), False (refused) or None
    (skipped: the unit lacks a room the sub-rule names). Balconies never count.
    a, the largest living room is at least as large as every other room;
    b, every kitchen is between 0.25 and 0.67 of the largest living room;
    c, every bedroom is larger than the largest kitchen;
    d, every bathroom is smaller than the largest kitchen and than the smallest bedroom, each
       comparison made where its rooms exist, skipped only without a bathroom or without both;
    e, every storeroom is at most 1.25 times the largest bathroom."""
    A = {}
    for t, g in rooms:
        if t != "balcony" and g.area > 0:
            A.setdefault(t, []).append(g.area)
    liv, kit, bed = A.get("living"), A.get("kitchen"), A.get("bedroom")
    bath, store = A.get("bathroom"), A.get("storeroom")
    r = {}
    r["a"] = G.living_largest(rooms)
    r["b"] = (all(KITCHEN_LIVING[0] * max(liv) <= k <= KITCHEN_LIVING[1] * max(liv) for k in kit)
              if liv and kit else None)
    r["c"] = all(b > max(kit) for b in bed) if bed and kit else None
    if bath and (kit or bed):
        r["d"] = all((not kit or b < max(kit)) and (not bed or b < min(bed)) for b in bath)
    else:
        r["d"] = None
    r["e"] = all(s <= STORE_BATH * max(bath) for s in store) if store and bath else None
    return r


# ---------------------------------------------------------------- rule 8 (round 2)

def shape_ratios(g, step=SHAPE_STEP):
    """(R1, R2) of one room. R1, area over the area of its minimum rotated rectangle. R2, the
    largest rectangle inscribed in the room and aligned with the long side of that rectangle,
    over the room area: the room is turned onto that axis and sampled on a step grid of cell
    centres, and the rectangle is the largest block of cells whose centres lie in the room (the
    histogram stack search), at step squared per cell."""
    import numpy as np
    import shapely
    from shapely import affinity
    mrr = g.minimum_rotated_rectangle
    r1 = G.shape_r1(g)
    xs = list(mrr.exterior.coords)
    a, b = (xs[0], xs[1]) if math.dist(xs[0], xs[1]) >= math.dist(xs[1], xs[2]) else (xs[1], xs[2])
    q = affinity.rotate(g, -math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), origin=(0, 0))
    x0, y0, x1, y1 = q.bounds
    X, Y = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    M = shapely.contains_xy(q, X.ravel(), Y.ravel()).reshape(X.shape)
    best, h = 0, np.zeros(M.shape[1], dtype=int)
    for row in M:
        h = np.where(row, h + 1, 0)
        stack = []
        for j in range(len(h) + 1):
            cur = int(h[j]) if j < len(h) else 0
            start = j
            while stack and stack[-1][1] >= cur:
                s, hh = stack.pop()
                best = max(best, hh * (j - s))
                start = s
            stack.append((start, cur))
    return r1, min(1.0, best * step * step / g.area)


# ---------------------------------------------------------------- rules 4 and 5

def reached(rooms, doors, entrance):
    """(circ_graph tuple, the set of room indices reached from the entrance room along paths
    whose interior rooms are hubs), as grade.circulation walks them."""
    typ, adj, hub, entry = G.circ_graph(rooms, doors, entrance)
    if entry is None:
        return (typ, adj, hub, entry), set()
    seen, todo = {entry}, [entry]
    while todo:
        x = todo.pop()
        if x != entry and not hub[x]:
            continue
        for y in adj[x] - seen:
            seen.add(y)
            todo.append(y)
    return (typ, adj, hub, entry), seen


def cut_end(g, end, length=HALL_CUT):
    """g with a strip of the given length cut from one end (0 or 1) of the long axis of its
    minimum rotated rectangle; None when the long side is not longer than the strip."""
    from shapely.geometry import Polygon
    xs = list(g.minimum_rotated_rectangle.exterior.coords)
    s1, s2 = (xs[0], xs[1]), (xs[1], xs[2])
    a, b = s1 if math.dist(*s1) >= math.dist(*s2) else s2
    u = G._unit((b[0] - a[0], b[1] - a[1]))
    w = (-u[1], u[0])
    proj = [(p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1] for p in g.exterior.coords]
    lo, hi = min(proj), max(proj)
    if hi - lo <= length:
        return None
    s0, s1_ = (lo - 1.0, lo + length) if end == 0 else (hi - length, hi + 1.0)
    big = 1e3

    def pt(s, t):
        return (a[0] + s * u[0] + t * w[0], a[1] + s * u[1] + t * w[1])
    strip = Polygon([pt(s0, -big), pt(s1_, -big), pt(s1_, big), pt(s0, big)])
    return g.difference(strip)


def hall_slack(rooms, doors, entrance):
    """Per in-unit corridor: (index, [end 0 slack, end 1 slack], [end 0 exempt, end 1 exempt]),
    an end slack when the corridor cut by HALL_CUT there still leaves every room reached that the
    uncut graph reached and still opens onto every room it opened onto (round 3: on floor 50611
    unit 0 a bedroom whose door lies in the strip stayed reached through the living room), None
    when the corridor is too short to cut. An end is exempt (round 2,
    the owner's ruling: the corridor end at the entrance door is the foyer, which MSD never draws
    as a room of its own) when the strip the cut removes meets the entrance door grown by
    ENTRY_EXEMPT."""
    (_, A0, _, _), R0 = reached(rooms, doors, entrance)
    out = []
    for i, (t, g) in enumerate(rooms):
        if t != "corridor" or g.area <= 0:
            continue
        ends, exempt = [], []
        for end in (0, 1):
            c = cut_end(g, end)
            if c is None or c.is_empty:
                ends.append(None)
                exempt.append(None)
                continue
            exempt.append(bool(g.difference(c).intersects(entrance.buffer(ENTRY_EXEMPT))))
            rs = list(rooms)
            rs[i] = ("corridor", c)
            (_, adj1, _, _), R1 = reached(rs, doors, entrance)
            ends.append(R0 <= R1 and adj1[i] >= A0[i])
        out.append((i, ends, exempt))
    return out


def neck_width(g, step=NECK_STEP, cap=NECK_MAX, part=NECK_PART):
    """Round 3, rule 8 neck: the least width d (on a step grid) at which g eroded by d / 2 falls
    into two or more parts that each grow back (dilated by d / 2) to at least part m2; None when
    there is no such d up to cap (no neck). An arm that erodes away without splitting the room is
    not a neck."""
    k = 1
    while k * step <= cap + 1e-9:
        d = round(k * step, 3)
        e = g.buffer(-d / 2, join_style="mitre")
        if e.is_empty:
            return None
        big = [q for q in G.parts(e) if q.buffer(d / 2, join_style="mitre").area >= part]
        if len(big) >= 2:
            return d
        k += 1
    return None


def bath_via_kitchen(rooms, doors, entrance):
    """Round 3, the owner's mark on floor 13444 unit 1, landed as graded on 2026-11-07 inside
    grade.circulation: the bathrooms with a rule 2 break that a kitchen opened as a through route
    reaches. {"baths": those bathrooms, "only": True when there is one, "fails": True when the
    unit has any circulation break (no levels since 2026-11-14)}; None without a bathroom or
    without an entrance room."""
    typ, _adj, _pub, entry = G.circ_graph(rooms, doors, entrance)
    if entry is None or "bathroom" not in typ:
        return None
    br = G.circulation(rooms, doors, entrance)
    via = [e["index"] for e in br
           if e["rule"] == 2 and e["room"] == "bathroom" and "kitchen" in e["via"]]
    return {"baths": via, "only": bool(via), "fails": bool(br)}


# ---------------------------------------------------------------- rule 11

def _joins(rooms, doors, a, b):
    """Where rooms a and b join: the centroid of each door whose ep.DOOR_BUF buffer meets both,
    and the nearest point of b to a when they are one open space (closer than grade.OPEN)."""
    from shapely.ops import nearest_points
    ga, gb = rooms[a][1], rooms[b][1]
    out = []
    for d in doors:
        db = d.buffer(G.ep.DOOR_BUF)
        if db.intersects(ga) and db.intersects(gb):
            out.append((d.centroid.x, d.centroid.y))
    if ga.distance(gb) < G.OPEN:
        p = nearest_points(ga, gb)[1]
        out.append((p.x, p.y))
    return out


def _walk_in(g, src, step=ZONE_STEP):
    """Distance from point src to any point inside polygon g, walking an 8-neighbour grid of
    pitch step over the cells whose centres lie in g, plus the straight legs to and from the
    nearest cells."""
    import heapq
    import numpy as np
    import shapely
    x0, y0, x1, y1 = g.bounds
    X, Y = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    ins = shapely.contains_xy(g, X, Y)
    if not ins.any():
        return lambda p: math.dist(src, p)

    def near(p):
        d = np.where(ins, (X - p[0]) ** 2 + (Y - p[1]) ** 2, np.inf)
        k = np.unravel_index(np.argmin(d), d.shape)
        return k, math.sqrt(d[k])
    s, ds = near(src)
    dist = {s: ds}
    pq = [(ds, s)]
    R, C = ins.shape
    while pq:
        d0, (r, c) = heapq.heappop(pq)
        if d0 > dist[(r, c)]:
            continue
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                rr, cc = r + dr, c + dc
                if (dr or dc) and 0 <= rr < R and 0 <= cc < C and ins[rr, cc]:
                    nd = d0 + step * math.hypot(dr, dc)
                    if nd < dist.get((rr, cc), math.inf):
                        dist[(rr, cc)] = nd
                        heapq.heappush(pq, (nd, (rr, cc)))

    def f(p):
        k, dk = near(p)
        return dist.get(k, math.inf) + dk
    return f


def zone_division(rooms, doors, entrance):
    """Candidate rule 11 (round 4), the owner's notes on floors 6737 unit 4 and 7474 unit 2: a
    guest reaches the living room only through the corridor that serves the bedrooms. Walks
    grade.circ_graph from the entrance room as grade.circulation does (interior rooms are hubs).
    (i) refused when every route to a living room passes through a corridor with a door to a
    bedroom (the entrance room counts: it is passed through); (ii) the same with a corridor with
    doors to every bedroom of the unit; (iii) a corridor is passed through from where the route
    enters it (the entrance door, or the door from the previous room) to where it leaves it, and
    it blocks the route only when a bedroom door of that corridor lies more than ZONE_PASS nearer
    the way in than the way on, walking inside the corridor (_walk_in): the living room door
    comes before the bedroom doors. A unit with no living room or no corridor passes; None
    without an entrance room, or when no living room is reached at all (grade.circulation's
    matter). Returns {"i", "ii", "iii": verdicts, "corridors": indices of corridors with a
    bedroom door} or None."""
    typ, adj, hub, entry = G.circ_graph(rooms, doors, entrance)
    if entry is None:
        return None
    liv = {a for a in range(len(rooms)) if typ[a] == "living"}
    cor = [a for a in range(len(rooms)) if typ[a] == "corridor"]
    beds = {a for a in range(len(rooms)) if typ[a] == "bedroom"}
    if not liv or not cor:
        return {"i": True, "ii": True, "iii": True, "corridors": []}
    bi = {c for c in cor if adj[c] & beds}
    bii = {c for c in cor if beds and beds <= adj[c]}

    def reaches(blocked):
        if entry in liv:
            return True
        if entry in blocked:
            return False
        seen, todo = {entry}, [entry]
        while todo:
            x = todo.pop()
            if x != entry and (not hub[x] or x in blocked):
                continue
            for y in adj[x] - seen:
                seen.add(y)
                todo.append(y)
        return bool(seen & liv)
    if not reaches(set()):
        return None

    def reaches_iii():
        e = entrance.centroid
        start = (entry, (round(e.x, 2), round(e.y, 2)))
        seen, todo = {start}, [start]
        while todo:
            x, p = todo.pop()
            if x in liv:
                return True
            if x != entry and not hub[x]:
                continue
            if x in bi:
                f = _walk_in(rooms[x][1], p)
                bd = min((f(q) for b in adj[x] & beds for q in _joins(rooms, doors, x, b)),
                         default=math.inf)
            for y in adj[x]:
                for q in _joins(rooms, doors, x, y):
                    if x in bi and bd + ZONE_PASS < f(q):
                        continue
                    s = (y, (round(q[0], 2), round(q[1], 2)))
                    if s not in seen:
                        seen.add(s)
                        todo.append(s)
        return False
    return {"i": reaches(bi), "ii": reaches(bii), "iii": reaches_iii(), "corridors": sorted(bi)}


def foyer(rooms, doors, entrance):
    """The foyer rule of one unit: None when the entrance room is not a corridor, else
    {"ratio": entrance area over the largest bathroom area (None without a bathroom),
    "size": ratio <= FOYER_BATH (None without a bathroom), "link": the entrance room is adjacent
    to a living room or to another corridor adjacent to one (None without a living room)}."""
    (typ, adj, hub, entry), _ = reached(rooms, doors, entrance)
    if entry is None or typ[entry] != "corridor":
        return None
    baths = [g.area for t, g in rooms if t == "bathroom" and g.area > 0]
    ratio = rooms[entry][1].area / max(baths) if baths else None
    liv = {i for i, t in enumerate(typ) if t == "living"}
    link = None
    if liv:
        link = bool(adj[entry] & liv) or any(
            typ[c] == "corridor" and c != entry and adj[c] & liv for c in adj[entry])
    return {"ratio": ratio, "size": ratio <= FOYER_BATH if ratio is not None else None,
            "link": link}


# ---------------------------------------------------------------- one unit

def room_as_living(rooms, subtypes):
    """The MSD ROOM relabel: in a unit with no room typed living, the largest room typed bedroom
    whose MSD subtype is ROOM is read as living. Returns (rooms, index relabelled or None);
    rooms is unchanged when the unit has a living room or no such bedroom."""
    if any(t == "living" for t, _ in rooms):
        return rooms, None
    cand = [i for i, (t, _) in enumerate(rooms) if t == "bedroom" and subtypes[i] == "ROOM"]
    if not cand:
        return rooms, None
    j = max(cand, key=lambda i: rooms[i][1].area)
    return [("living", g) if i == j else (t, g) for i, (t, g) in enumerate(rooms)], j


def unit_candidates(rooms, doors, entrance, outline, floor=None):
    """Every rule and variant on one unit. rooms: [(type, geometry)]; doors: every door geometry
    of the floor; entrance: the unit's one entrance door geometry (None skips rules 4 and 5);
    outline: the floor outline polygon; floor: floor_geometry's dict (None: F3 reads as F2 and
    no window ground truth). Each verdict is True (passes), False (refused) or None (skipped)."""
    r = {}
    cs = G.exposed_corners(rooms, outline)
    ctypes = [rooms[i][0] for _, _, i, _, _ in cs]
    r["corners"] = [{"xy": [round(x, 3), round(y, 3)], "room": rooms[i][0], "index": i, "by": by,
                     "ang": round(a, 1)} for x, y, i, by, a in cs]
    for v, ok in CORNER_ROOMS.items():
        r[f"r1_{v}"] = all(t in ok for t in ctypes)
    okc, csc, rsc, merged = G.corners_c(rooms, outline)
    r["r1_C"] = okc
    r["r1_C_merged"] = merged
    for me in MERGE_EDGES:
        r[f"r1_C_{me:g}"] = G.corners_c(rooms, outline, merge_edge=me)[0]
    r["corners_c"] = [{"xy": [round(x, 3), round(y, 3)], "room": rsc[i][0], "index": i,
                       "ang": round(a, 1), "counts": abs(a - 90) <= G.CORNER_OBLIQUE}
                      for x, y, i, _, a in csc]
    big = {t: max((g.area for tt, g in rooms if tt == t), default=0.0) for t in ("corridor", "living")}
    r["largest"] = {t: round(a, 2) for t, a in big.items()}
    okd, csd, rsd, _m = G.corners_c(rooms, outline, true=True)
    r["r1_D"] = okd
    r["corners_d"] = [{"xy": [round(x, 3), round(y, 3)], "room": rsd[i][0], "index": i,
                       "ang": round(a, 1), "true": t} for x, y, i, _, a, t in csd]
    wl = window_lengths(rooms, outline)
    r["window_min"] = {m: (round(min(d[m] for _, d in wl), 3) if wl else None) for m in WIN_MEASURES}
    for m in WIN_MEASURES:
        for T in WIN_THRESHOLDS:
            v = r["window_min"][m]
            r[f"r2_{m}_{T}"] = None if v is None else v >= T
    dl = daylight(rooms, outline, floor, doors)
    seg = lambda s: [[round(x, 3) for x in s[0]], [round(x, 3) for x in s[1]]]  # noqa: E731
    r["hab"] = [dict({"index": i, "type": rooms[i][0], "area": round(d["area"], 3),
                      "f1": round(d["facade"], 3), "f2": round(d["facade_b"], 3),
                      "window": d["window"], "balcony_door": d["balcony_door"]},
                     **{v: round(d["facade_" + v], 3) for v in ("f3", "f4", "f5")},
                     **{f"reach_{v}": {f"{D:g}": round(d["reach_" + v][D], 4) for D in REACH_D}
                        for v in ("f3", "f4", "f5")},
                     **{f"{v}_segs": [seg(s) for s in d[v]] for v in ("f3", "f4")})
                for i, d in dl]
    wmap = dict(wl)
    gl = {}
    for m, f in (("credit", lambda i, d: d["facade_b"]), ("none", lambda i, d: d["facade"]),
                 ("reuse", lambda i, d: wmap[i]["tight_balcony"]),
                 ("f3", lambda i, d: d["facade_f3"]), ("f4", lambda i, d: d["facade_f4"]),
                 ("f5", lambda i, d: d["facade_f5"])):
        vals = [(f(i, d) / d["area"], i) for i, d in dl]
        gl[m] = {"min": round(min(vals)[0], 4), "room": min(vals)[1]} if vals else None
    r["glazing"] = gl
    for h in GLAZE_H:
        r[f"r6_{h}"] = None if gl["credit"] is None else gl["credit"]["min"] * h >= G.GLAZE_RATIO
    r["r6_1.4_none"] = None if gl["none"] is None else gl["none"]["min"] * 1.4 >= G.GLAZE_RATIO
    r["r6_1.4_reuse"] = None if gl["reuse"] is None else gl["reuse"]["min"] * 1.4 >= G.GLAZE_RATIO
    for h in GLAZE_H:
        for v in ("f3", "f4", "f5"):
            r[f"r6{v.upper()}_{h}"] = None if gl[v] is None else gl[v]["min"] * h >= G.GLAZE_RATIO
    for name in ("reach", "reach_f3", "reach_f4", "reach_f5"):
        r[name] = {f"{D:g}": ({"min": round(min(d[name][D] for _, d in dl), 4),
                               "room": min(dl, key=lambda x: x[1][name][D])[0]} if dl else None)
                   for D in REACH_D}
    r["reach_rooms"] = len(dl)
    r["reach_grid"] = sum(not d["convex"] for _, d in dl)
    for D in REACH_D:
        for c in REACH_C:
            for name, pre in (("reach", "r7"), ("reach_f3", "r7F3"), ("reach_f4", "r7F4"),
                              ("reach_f5", "r7F5")):
                v = r[name][f"{D:g}"]
                r[f"{pre}_{D:g}_{c:g}"] = None if v is None else v["min"] >= c
    ao = area_order(rooms)
    for k, v in ao.items():
        r[f"r3_{k}"] = v
    app = [v for v in ao.values() if v is not None]
    r["r3_joint"] = all(app) if app else None
    ad = [ao[k] for k in "ad" if ao[k] is not None]
    r["r3_ad"] = all(ad) if ad else None
    r["r3_d2"] = G.bath_under_bed(rooms)
    ad2 = [v for v in (ao["a"], r["r3_d2"]) if v is not None]
    r["r3_ad2"] = all(ad2) if ad2 else None
    r["living_shape"] = []
    for i, (t, g) in enumerate(rooms):
        if t == "living" and g.area > 0:
            r1, r2 = shape_ratios(g)
            r["living_shape"].append({"index": i, "r1": round(r1, 4), "r2": round(r2, 4),
                                      "neck": neck_width(g)})
    necks = [x["neck"] for x in r["living_shape"]]
    for th in NECK_T:
        r[f"r8_neck_{th:g}"] = (all(n is None or n >= th - 1e-9 for n in necks) if necks else None)
    kl = G.kitchen_living(rooms, doors)
    r["kitchen_living"] = kl
    for L_ in KL_L:
        r[f"r9_{L_:g}"] = None if kl is None else all(k["door"] or k["open"] >= L_ for k in kl)
    for k in ("r1", "r2"):
        for th in SHAPE_T:
            r[f"r8_{k}_{th:g}"] = (min(x[k] for x in r["living_shape"]) >= th
                                   if r["living_shape"] else None)
    if entrance is None:
        r["halls"], r["r4"], r["r4b"], r["foyer"] = None, None, None, None
        r["r5_size"] = r["r5_link"] = r["r5_joint"] = None
        r["dead_ends"] = r["bath_kitchen"] = r["r10"] = None
        r["zone"] = r["r11_i"] = r["r11_ii"] = r["r11_iii"] = None
        for A in DEAD_A:
            r[f"r4c_{A:g}"] = None
        return r
    hs = hall_slack(rooms, doors, entrance)
    r["halls"] = [{"index": i, "ends": e, "exempt": x} for i, e, x in hs]
    r["r4"] = (not any(True in e for _, e, _ in hs)) if hs else None
    r["r4b"] = (not any(s and not x for _, e, ex in hs for s, x in zip(e, ex))) if hs else None
    de = dead_ends(rooms, doors, entrance)
    r["dead_ends"] = [{"index": i, "end": e, "area": round(a, 3), "width": round(w, 3)}
                      for i, e, a, w, _g in de] if de is not None else None
    for A in DEAD_A:
        r[f"r4c_{A:g}"] = None if de is None else all(a <= A for _i, _e, a, _w, _g in de)
    bk = bath_via_kitchen(rooms, doors, entrance)
    r["bath_kitchen"] = bk
    r["r10"] = None if bk is None else not bk["only"]
    zd = zone_division(rooms, doors, entrance)
    r["zone"] = zd
    for v in ("i", "ii", "iii"):
        r[f"r11_{v}"] = None if zd is None else zd[v]
    fo = foyer(rooms, doors, entrance)
    r["foyer"] = None if fo is None else {
        "ratio": round(fo["ratio"], 3) if fo["ratio"] is not None else None,
        "size": fo["size"], "link": fo["link"]}
    r["r5_size"] = fo["size"] if fo else None
    r["r5_link"] = fo["link"] if fo else None
    parts = [v for v in (r["r5_size"], r["r5_link"]) if v is not None]
    r["r5_joint"] = all(parts) if parts else None
    return r


VERDICTS = (["r1_A", "r1_B", "r1_C"] + [f"r2_{m}_{T}" for m in WIN_MEASURES for T in WIN_THRESHOLDS]
            + [f"r3_{k}" for k in "abcde"] + ["r3_joint", "r3_ad", "r4", "r4b", "r5_size", "r5_link", "r5_joint"])
LABEL = {"r1_A": ("1 exposed corner", "A: living"),
         "r1_B": ("1 exposed corner", "B: living or bedroom"),
         "r1_C": ("1 exposed corner", "C: living holds one, balcony merged, oblique out"),
         "r3_a": ("3 area order", "a: living largest"),
         "r3_b": ("3 area order", "b: kitchen 0.25 to 0.67 of living"),
         "r3_c": ("3 area order", "c: bedrooms larger than kitchen"),
         "r3_d": ("3 area order", "d: bathrooms smaller than kitchen and bedrooms"),
         "r3_e": ("3 area order", "e: storeroom at most 1.25 largest bathroom"),
         "r3_joint": ("3 area order", "joint a to e"),
         "r3_ad": ("3 area order", "joint a and d"),
         "r4": ("4 hall slack", "0.9 m cut at either end"),
         "r4b": ("4 hall slack", "0.9 m cut, entrance end exempt"),
         "r5_size": ("5 foyer", "size: at most 1.25 largest bathroom"),
         "r5_link": ("5 foyer", "link: living direct or via one corridor"),
         "r5_joint": ("5 foyer", "joint")}
for _m in WIN_MEASURES:
    for _T in WIN_THRESHOLDS:
        LABEL[f"r2_{_m}_{_T}"] = ("2 window edge", f"{_m}, {_T} m")
R6_KEYS = [f"r6_{h}" for h in GLAZE_H] + ["r6_1.4_none", "r6_1.4_reuse"]
for _h in GLAZE_H:
    LABEL[f"r6_{_h}"] = ("6 glazing area", f"h {_h} m, balcony credit")
LABEL["r6_1.4_none"] = ("6 glazing area", "h 1.4 m, no balcony credit")
LABEL["r6_1.4_reuse"] = ("6 glazing area", "h 1.4 m, rule 2 tight_balcony length (comparison)")
R7_KEYS = [f"r7_{D:g}_{c:g}" for D in REACH_D for c in REACH_C]
for _D in REACH_D:
    for _c in REACH_C:
        LABEL[f"r7_{_D:g}_{_c:g}"] = ("7 daylight reach", f"D {_D:g} m, c {_c:g}")
for _F in ("F3", "F4"):
    for _h in GLAZE_H:
        LABEL[f"r6{_F}_{_h}"] = ("6 glazing area", f"h {_h} m, {_F}")
    for _D in REACH_D:
        for _c in REACH_C:
            LABEL[f"r7{_F}_{_D:g}_{_c:g}"] = ("7 daylight reach", f"{_F}, D {_D:g} m, c {_c:g}")
# the variant each rule's eye-reading sample is drawn from
SAMPLE_KEYS = ["r1_A", "r2_L_balcony_3.2", "r3_joint", "r4", "r5_joint"]
SAMPLE_67 = ["r6_1.4", "r7_6_0.9"]


# ---------------------------------------------------------------- the built set

def floor_geometry(B, rows):
    """Floor-level geometry the unit rooms do not carry, in the instance frame (build_instances'
    translation and snap): {"parts": the outline parts in the builder's order, "outline": the
    largest (build_instances.main_part), "balconies": every BALCONY or TERRACE area row of the floor, any unit
    and any usage, "gaps": the unlabelled regions, "windows": every MSD WINDOW opening}. An
    unlabelled region is a part above G.GAP_MIN of the outline minus the union of every area row and
    every separator row (walls, columns). Separators are subtracted as well as areas, since the
    walls alone would otherwise form one region touching every room."""
    import shapely
    from shapely import affinity
    p = B.ep.parse_floor(rows)
    out = B.v0.outline_of(p)
    dx, dy = out.bounds[0], out.bounds[1]

    def S(g):
        return B.v0.snap(g, dx, dy)
    parts = S(out)
    outline = B.v0.main_part(parts)
    geoms = shapely.from_wkt([r[5] for r in rows], on_invalid="ignore")
    balc, win = [], []
    for (_u, _usage, et, st, _rt, _w), g in zip(rows, geoms):
        if g is None or g.is_empty:
            continue
        if not g.is_valid:
            g = g.buffer(0)
        if et == "area" and st in ("BALCONY", "TERRACE"):
            balc += S(g)
        elif et == "opening" and st == "WINDOW":
            win += S(g)
    # MSD repeats WINDOW rows (one per unit side); keep one per geometry, as parse_floor does
    # for entrance doors
    seen, wins = set(), []
    for w in win:
        k = shapely.set_precision(w, 0.001).normalize().wkt
        if k not in seen:
            seen.add(k)
            wins.append(w)
    # translated without the snap: set_precision fails on some floors' unions (floor 87)
    labelled = [affinity.translate(g, -dx, -dy) for g in p["areas"] + p["seps"]]
    corr = [q for st, _rt, g in p["public"] if st in B.ep.CORRIDOR_SUBTYPES for q in S(g)]
    stair = [q for st, _rt, g in p["public"] if st == "STAIRCASE" for q in S(g)]
    return {"parts": parts, "outline": outline, "balconies": balc,
            "gaps": unlabelled(outline, labelled), "windows": wins,
            "galleries": [q for q in corr if G.is_gallery(q, outline)],
            "stairs": [q for q in stair if G.tight_zone(q).intersects(outline.exterior)]}


def unlabelled(outline, labelled, min_area=G.GAP_MIN):
    """The parts above min_area of the outline minus the union of the labelled geometries. GEOS
    fails on a few floors' unions (3039, 50814); each fallback snaps harder, and a floor where all
    fail gets no unlabelled region."""
    import shapely
    from shapely.errors import GEOSException

    def exact():
        lab = shapely.union_all([shapely.make_valid(g) for g in labelled])
        return shapely.difference(outline, lab, grid_size=0.01)

    def snapped():
        lab = shapely.union_all([shapely.set_precision(shapely.make_valid(g), 0.01) for g in labelled],
                                grid_size=0.01)
        return shapely.difference(outline, lab.buffer(0), grid_size=0.01)

    def grown():
        lab = shapely.union_all([shapely.make_valid(g).buffer(0.005) for g in labelled])
        return outline.difference(lab.buffer(-0.005))
    for f in (exact, snapped, grown):
        try:
            return [q for q in G.parts(f()) if q.area > min_area]
        except GEOSException:
            continue
    return []


def floor_units(B, fid, rows):
    """(given instance, parsed submission, {unit_index: (MSD unit id, MSD room subtypes in room
    order)}, floor_geometry) of one built floor, through the corpus builder."""
    given, ans = B.build(fid, rows)
    sub, _ = G.check_parse(json.dumps(G.answer_to_output(ans, "given")), given)
    return given, sub, {u["unit_index"]: (u["unit_id"], [r["subtype"] for r in u["rooms"]])
                        for u in ans["units"]}, floor_geometry(B, rows)


def check_record(rec, sub, cand_circ):
    """Mismatches between a rebuilt floor and its corpus record."""
    bad = []
    pu = rec["practice_values"]["units"]
    if len(sub["units"]) != rec["units"] or len(pu) != rec["units"]:
        bad.append(f"units {len(sub['units'])} against {rec['units']}")
    for u in sub["units"]:
        ru = pu.get(str(u["unit_index"]))
        if ru is None:
            bad.append(f"unit {u['unit_index']} not recorded")
            continue
        rs = [(r["type"], r["_g"]) for r in u["rooms"] if r["_g"].area > 0]
        kit = [g.area for t, g in rs if t == "kitchen"]
        bath = [g.area for t, g in rs if t == "bathroom"]
        k = round(min(kit), 2) if kit else None
        b = round(min(bath), 2) if bath else None
        if k != ru["kitchen"] or b != ru["bath"]:
            bad.append(f"unit {u['unit_index']} kitchen {k}/{ru['kitchen']} bath {b}/{ru['bath']}")
        if cand_circ.get(u["unit_index"]) != ru["circulation"]:
            bad.append(f"unit {u['unit_index']} circulation differs")
    return bad


def run(data, run_name, limit=None, relabel=False, floors=None):
    sys.path.insert(0, str(HERE / "corpus"))
    import os
    import run_corpus as rc
    os.environ[rc.DATA_ENV] = str(data)
    B = rc.bi()
    recs = {}
    for line in (Path(data) / "corpus_out" / run_name / "records.jsonl").read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if r["status"] == "ok":
                recs[r["floor_id"]] = r
    fids = sorted(recs)[:limit] if limit else sorted(recs)
    if floors:
        fids = [f for f in fids if f in set(floors)]
    import egress_probe as ep
    t0 = time.perf_counter()
    rows, _ = ep.load(limit_floors=set(fids))
    print(f"loaded {len(rows)} of {len(fids)} floors in {time.perf_counter() - t0:.0f} s", flush=True)
    from shapely.geometry import Polygon
    units, mism, errors, outl = [], [], [], []
    t1 = time.perf_counter()
    for k, fid in enumerate(fids, 1):
        try:
            given, sub, uid, fl = floor_units(B, fid, rows[fid])
            parts = fl["parts"]
            # the instance outline: the builder reads the largest part (build_instances.main_part)
            outline = Polygon(given["outline"])
            outl.append({"floor_id": fid, "parts": len(parts),
                         "areas": [round(q.area, 3) for q in parts],
                         "given_is_first": Polygon(given["outline"]).symmetric_difference(parts[0]).area < 0.01,
                         "balconies": len(fl["balconies"]), "windows": len(fl["windows"]),
                         "gaps": [round(q.area, 2) for q in fl["gaps"]],
                         "galleries": len(fl["galleries"])})
            emap, _ = G.entrance_map(sub)
            doors = [d["_g"] for d in sub["doors"]]
            circ = {}
            for u in sub["units"]:
                rooms = [(r["type"], r["_g"]) for r in u["rooms"]]
                ents = emap.get(u["unit_index"], [])
                ent = ents[0]["_g"] if len(ents) == 1 else None
                circ[u["unit_index"]] = G.circulation(rooms, doors, ent) if ent is not None and rooms else None
                msd_id, subtypes = uid[u["unit_index"]]
                rel = None
                if relabel:
                    rooms, rel = room_as_living(rooms, subtypes)
                c = unit_candidates(rooms, doors, ent, outline, fl)
                c["relabelled"] = rel
                for cn in c["corners"]:
                    cn["subtype"] = subtypes[cn["index"]]
                units.append(dict({"floor_id": fid, "unit_index": u["unit_index"],
                                   "unit_id": msd_id,
                                   "types": sorted(t for t, _ in rooms),
                                   "room_types": [t for t, _ in rooms]}, **c))
            bad = check_record(recs[fid], sub, circ)
            if bad:
                mism.append({"floor_id": fid, "mismatch": bad})
        except Exception as e:  # noqa: BLE001
            errors.append({"floor_id": fid, "error": f"{type(e).__name__}: {e}"})
        if k % 250 == 0 or k == len(fids):
            el = time.perf_counter() - t1
            print(f"{k}/{len(fids)} in {el:.0f} s, projected {el / k * len(fids) / 60:.1f} min", flush=True)
    return {"run": run_name, "floors": len(fids), "relabel": relabel, "units": units,
            "outline": outl, "mismatches": mism, "errors": errors}


# ---------------------------------------------------------------- summary

def pct(xs, q):
    """The value at index floor(q n) of the ascending values (the calibration's rule)."""
    s = sorted(xs)
    return s[min(len(s) - 1, int(math.floor(q * len(s))))]


def table(res, keys=VERDICTS):
    U = res["units"]
    nf = len({u["floor_id"] for u in U})
    rows = []
    for key in keys:
        vals = [u[key] for u in U]
        refused = [u for u in U if u[key] is False]
        n = sum(v is not None for v in vals)
        fl = len({u["floor_id"] for u in refused})
        rows.append({"key": key, "rule": LABEL[key][0], "variant": LABEL[key][1], "n": n,
                     "refused": len(refused), "floors": fl,
                     "unit_pct": 100 * len(refused) / n if n else 0.0,
                     "floor_pct": 100 * fl / nf if nf else 0.0, "skips": len(U) - n})
    return rows, nf


QS = (0.0, 0.02, 0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95, 0.98, 1.0)


def dist_line(name, xs, fmt=".2f"):
    return (f"| {name} | {len(xs)} | " + " | ".join(f"{pct(xs, q):{fmt}}" for q in QS) + " |")


def summary_md(res, seed=SEED):
    U = res["units"]
    rows, nf = table(res)
    out = [f"Built set: corpus {res['run']}, {res['floors']} floors read, {nf} with units, "
           f"{len(U)} units. Record mismatches: {len(res['mismatches'])} floors; build or rule "
           f"errors: {len(res['errors'])} floors.", ""]
    if res.get("relabel"):
        out += [f"MSD ROOM read as living: {sum(u['relabelled'] is not None for u in U)} units "
                "relabelled (no living room; the largest bedroom of MSD subtype ROOM read as living).", ""]
    out += [
           "Per cent of units is over the units the variant applies to (units minus skips); "
           f"per cent of floors is over the {nf} floors.", "",
           "| Rule | Variant | Units refused | Floors refused | % units | % floors | Skips |",
           "|---|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        out.append(f"| {r['rule']} | {r['variant']} | {r['refused']} | {r['floors']} | "
                   f"{r['unit_pct']:.2f} | {r['floor_pct']:.2f} | {r['skips']} |")
    head = "| Measure | n | " + " | ".join(f"q{q:g}" for q in QS) + " |"
    sep = "|---|---:|" + "---:|" * len(QS)
    out += ["", "Quantiles are the value at index floor(q n) of the ascending values.", "",
            "Rule 1: units with at least one exposed corner: "
            f"{sum(1 for u in U if u['corners'])} of {len(U)}; corners "
            f"{sum(len(u['corners']) for u in U)}, held by room type: "
            + ", ".join(f"{t} {c}" for t, c in sorted(
                _count(c["room"] for u in U for c in u["corners"]).items(), key=lambda x: -x[1]))
            + "; the bedrooms by MSD subtype (ROOM, an untyped room, maps to bedroom): "
            + ", ".join(f"{t} {c}" for t, c in sorted(_count(
                c.get("subtype") for u in U for c in u["corners"] if c["room"] == "bedroom").items(),
                key=lambda x: -x[1]))
            + "; assigned to the nearest room (inward point in no room): "
            f"{sum(1 for u in U for c in u['corners'] if c['by'] == 'near')}.",
            "", "Rule 2: per unit minimum over its living rooms and bedrooms (m).", "", head, sep]
    for m in WIN_MEASURES:
        out.append(dist_line(m, [u["window_min"][m] for u in U if u["window_min"][m] is not None]))
    fo = [u["foyer"] for u in U if u["foyer"] is not None]
    with_corr = [u for u in U if u["halls"]]
    out += ["", f"Rule 4: units with at least one in-unit corridor: {len(with_corr)} of {len(U)} "
            f"({100 * len(with_corr) / len(U):.1f} %); without: {len(U) - len(with_corr)} "
            f"({100 * (len(U) - len(with_corr)) / len(U):.1f} %). Corridors tested: "
            f"{sum(len(u['halls']) for u in with_corr)}; with slack at an end: "
            f"{sum(1 for u in with_corr for h in u['halls'] if any(h['ends']))}; too short to cut "
            f"at both ends: {sum(1 for u in with_corr for h in u['halls'] if h['ends'] == [None, None])}.",
            "", f"Rule 5: units whose entrance room is a corridor: {len(fo)} of {len(U)} "
            f"({100 * len(fo) / len(U):.1f} %); of these without a bathroom {sum(f['ratio'] is None for f in fo)}, "
            f"without a living room {sum(f['link'] is None for f in fo)}.", "",
            "Ratio of entrance corridor area over largest bathroom area:", "", head, sep,
            dist_line("ratio", [f["ratio"] for f in fo if f["ratio"] is not None]), ""]
    rng = random.Random(seed)
    out += [f"Refused units to read by eye, ten per rule at random (seed {seed}), as floor id:unit "
            "index (unit id):", ""]
    for key in SAMPLE_KEYS:
        ref = [u for u in U if u[key] is False]
        pick = sorted(rng.sample(ref, min(10, len(ref))), key=lambda u: (u["floor_id"], u["unit_index"]))
        out.append(f"- {LABEL[key][0]}, {LABEL[key][1]}: " + ", ".join(
            f"{u['floor_id']}:{u['unit_index']} ({u['unit_id']})" for u in pick))
    return "\n".join(out) + "\n"


def summary_67(res, seed=SEED):
    """The rules 6 and 7 section of the summary."""
    U = res["units"]
    rows, nf = table(res, R6_KEYS)
    out = ["Rule 6, glazing area: refused when facade length times h is below 0.1 times the "
           "area of any living room or bedroom.", "",
           "| Variant | Units refused | Floors refused | % units | % floors | Skips |",
           "|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        out.append(f"| {r['variant']} | {r['refused']} | {r['floors']} | {r['unit_pct']:.2f} | "
                   f"{r['floor_pct']:.2f} | {r['skips']} |")
    head = "| Measure | n | " + " | ".join(f"q{q:g}" for q in QS) + " |"
    sep = "|---|---:|" + "---:|" * len(QS)
    out += ["", "Per unit minimum over its living rooms and bedrooms of facade length over room "
            "area (m per m2); h passes a unit when this is at least 0.1 / h (1.2: 0.0833, "
            "1.4: 0.0714, 1.6: 0.0625).", "", head, sep]
    for m, name in (("credit", "with balcony credit"), ("none", "no balcony credit"),
                    ("reuse", "rule 2 tight_balcony")):
        out.append(dist_line(name, [u["glazing"][m]["min"] for u in U if u["glazing"][m]], ".3f"))
    rows7 = {r["key"]: r for r in table(res, R7_KEYS)[0]}
    out += ["", "Rule 7, daylight reach: refused when any living room or bedroom has less than c "
            "of its area lit within D of its facade edge. Cells are per cent of units refused "
            "(units refused), then per cent of floors refused; skips "
            f"{rows7[R7_KEYS[0]]['skips']}.", "",
            "| D | " + " | ".join(f"c {c:g}" for c in REACH_C) + " |",
            "|---|" + "---:|" * len(REACH_C)]
    for D in REACH_D:
        cells = []
        for c in REACH_C:
            r = rows7[f"r7_{D:g}_{c:g}"]
            cells.append(f"{r['unit_pct']:.2f} ({r['refused']}), {r['floor_pct']:.2f}")
        out.append(f"| {D:g} m | " + " | ".join(cells) + " |")
    nr = sum(u["reach_rooms"] for u in U)
    ng = sum(u["reach_grid"] for u in U)
    out += ["", f"Living rooms and bedrooms measured: {nr}; on the non-convex (grid) path: {ng} "
            f"({100 * ng / max(nr, 1):.1f} %), grid pitch {G.REACH_STEP} m.", "",
            "Per unit minimum lit share over its living rooms and bedrooms:", "", head, sep]
    for D in REACH_D:
        out.append(dist_line(f"D {D:g} m", [u["reach"][f"{D:g}"]["min"] for u in U
                                           if u["reach"][f"{D:g}"]], ".3f"))
    rng = random.Random(seed)
    out += ["", f"Refused units to read by eye, ten per rule at random (seed {seed}), as floor "
            "id:unit index (unit id), failing room type and index, value:", ""]
    for key in SAMPLE_67:
        ref = [u for u in U if u[key] is False]
        pick = sorted(rng.sample(ref, min(10, len(ref))), key=lambda u: (u["floor_id"], u["unit_index"]))
        g_of = (lambda u: u["glazing"]["credit"]) if key.startswith("r6") else (lambda u: u["reach"]["6"])
        unit = "m per m2" if key.startswith("r6") else "lit"
        out.append(f"- {LABEL[key][0]}, {LABEL[key][1]}: " + "; ".join(
            f"{u['floor_id']}:{u['unit_index']} ({u['unit_id']}) {u['room_types'][g_of(u)['room']]} "
            f"{g_of(u)['room']}, {g_of(u)['min']:.3f} {unit}" for u in pick))
    return "\n".join(out) + "\n"


def summary_outline(res):
    """Slice 1 of round 2: floors whose snapped outline has more than one part, and of these the
    floors whose first part (the one build_instances takes) is not the largest."""
    O = res.get("outline", [])
    multi = [o for o in O if o["parts"] > 1]
    first_small = [o for o in multi if o["areas"][0] < max(o["areas"])]
    not_given = [o["floor_id"] for o in O if not o["given_is_first"]]
    return "\n".join([
        f"Outline parts after build_instances' snap: {len(O)} floors read, {len(multi)} with more "
        f"than one part, {len(first_small)} of these with the first part (the instance outline) "
        "not the largest. The rules below read the largest part.", "",
        "Floors whose first part is not the largest (floor id: first part m2, largest m2): "
        + (", ".join(f"{o['floor_id']}: {o['areas'][0]:.2f}, {max(o['areas']):.2f}"
                     for o in first_small) or "none") + ".", "",
        f"Floors whose instance outline is not the first part (a consistency check, expected 0): "
        f"{len(not_given)}" + (f" ({', '.join(map(str, not_given))})" if not_given else "") + "."]) + "\n"


SEED2 = 20261107


def _sample(U, key, seed=SEED2, n=10):
    ref = [u for u in U if u[key] is False]
    return sorted(random.Random(seed).sample(ref, min(n, len(ref))),
                  key=lambda u: (u["floor_id"], u["unit_index"]))


def _rule_table(res, keys):
    rows, _ = table(res, keys)
    return (["| Variant | Units refused | Floors refused | % units | % floors | Skips |",
             "|---|---:|---:|---:|---:|---:|"]
            + [f"| {r['variant']} | {r['refused']} | {r['floors']} | {r['unit_pct']:.2f} | "
               f"{r['floor_pct']:.2f} | {r['skips']} |" for r in rows])


def _reach_matrix(res, prefix):
    rows = {r["key"]: r for r in table(res, [f"{prefix}_{D:g}_{c:g}" for D in REACH_D
                                             for c in REACH_C])[0]}
    out = ["| D | " + " | ".join(f"c {c:g}" for c in REACH_C) + " |", "|---|" + "---:|" * len(REACH_C)]
    for D in REACH_D:
        out.append(f"| {D:g} m | " + " | ".join(
            f"{rows[f'{prefix}_{D:g}_{c:g}']['unit_pct']:.2f} ({rows[f'{prefix}_{D:g}_{c:g}']['refused']}), "
            f"{rows[f'{prefix}_{D:g}_{c:g}']['floor_pct']:.2f}" for c in REACH_C) + " |")
    return out


def summary_facade(res, seed=SEED2):
    """Slice 2 of round 2: the facade variants against the MSD WINDOW rows, and rules 6 and 7
    on F3 and F4."""
    U = res["units"]
    H = [h for u in U for h in u["hab"]]
    O = res.get("outline", [])
    out = [f"Floor data: {sum(o['balconies'] for o in O)} balcony or terrace polygons, "
           f"{sum(o['windows'] for o in O)} WINDOW openings (after dropping repeated rows), "
           f"{sum(len(o['gaps']) for o in O)} unlabelled regions above {G.GAP_MIN:g} m2 on "
           f"{sum(1 for o in O if o['gaps'])} floors, {sum(o['galleries'] for o in O)} public "
           f"corridors read as access galleries on {sum(1 for o in O if o['galleries'])} floors; "
           f"floors with no WINDOW row: {sum(1 for o in O if not o['windows'])}.", "",
           "Ground truth: a living room or bedroom has a window when an MSD WINDOW opening lies "
           f"within {WINDOW_GT} m of its boundary. Proxy false refusal: a window and 0.00 m of "
           "facade; proxy miss: no window and facade above 0.", ""]
    hdr = ["| Facade | Rooms | With window | Without | Window, facade 0 | No window, facade > 0 |",
           "|---|---:|---:|---:|---:|---:|"]
    for typ in (None, "living", "bedroom"):
        hs = [h for h in H if typ is None or h["type"] == typ]
        out += [f"{'Living rooms and bedrooms' if typ is None else typ.capitalize() + ' only'}:", ""] + hdr
        w = [h for h in hs if h["window"]]
        nw = [h for h in hs if h["window"] is False]
        for f, name in FACADES:
            out.append(f"| {name} | {len(hs)} | {len(w)} | {len(nw)} | "
                       f"{sum(1 for h in w if h[f] <= 1e-9)} | {sum(1 for h in nw if h[f] > 1e-9)} |")
        out.append("")
    gz = lambda h: bool(h["window"] or h["balcony_door"])  # noqa: E731
    w = [h for h in H if gz(h)]
    nw = [h for h in H if h["window"] is False and h["balcony_door"] is False]
    out += ["MSD records a glazed balcony door as a DOOR opening, not a WINDOW. With the ground "
            "truth widened to a WINDOW row or a door within 0.3 m of both the room and a balcony "
            "(living rooms and bedrooms):", ""] + hdr
    for f, name in FACADES:
        out.append(f"| {name} | {len(H)} | {len(w)} | {len(nw)} | "
                   f"{sum(1 for h in w if h[f] <= 1e-9)} | {sum(1 for h in nw if h[f] > 1e-9)} |")
    out += ["", "Rule 6, glazing area, on F3 and F4 (the round 1 F2 row for comparison):", ""]
    out += _rule_table(res, [f"r6F{k}_{h}" for k in (3, 4, 5) for h in GLAZE_H] + ["r6_1.4"])
    lim = G.GLAZE_RATIO / 1.4
    for f in ("f3", "f4", "f5"):
        fail = [h for h in H if h[f] / h["area"] < lim]
        out += ["", f"Rooms failing at h 1.4 m on {f.upper()}: {len(fail)}; of these with no WINDOW "
                f"row (true positives): {sum(1 for h in fail if h['window'] is False)}, and with "
                f"neither a WINDOW row nor a balcony door: {sum(1 for h in fail if not gz(h))}; with "
                f"a WINDOW row: {sum(1 for h in fail if h['window'])}."]
    for F in ("F3", "F4", "F5"):
        out += ["", f"Rule 7, daylight reach on {F}. Cells are per cent of units refused (units "
                "refused), then per cent of floors refused.", ""] + _reach_matrix(res, f"r7{F}")
    out += ["", "The same matrix on F2 (the round 1 facade):", ""] + _reach_matrix(res, "r7")
    out += ["", f"Refused units to read by eye, ten per rule at random (seed {seed}), as floor "
            "id:unit index (unit id), failing room type and index, value, window row:", ""]
    for key, g_of, unit in (("r6F3_1.4", lambda u: u["glazing"]["f3"], "m per m2"),
                            ("r7F3_6_0.5", lambda u: u["reach_f3"]["6"], "lit"),
                            ("r6F4_1.4", lambda u: u["glazing"]["f4"], "m per m2"),
                            ("r7F4_6_0.5", lambda u: u["reach_f4"]["6"], "lit")):
        def win(u, i):
            return next((h["window"] for h in u["hab"] if h["index"] == i), None)
        out.append(f"- {LABEL[key][0]}, {LABEL[key][1]}: " + "; ".join(
            f"{u['floor_id']}:{u['unit_index']} ({u['unit_id']}) {u['room_types'][g_of(u)['room']]} "
            f"{g_of(u)['room']}, {g_of(u)['min']:.3f} {unit}, window {win(u, g_of(u)['room'])}"
            for u in _sample(U, key, seed)))
    return "\n".join(out) + "\n"


FACADES = (("f1", "F1 outline only"), ("f2", "F2 own balconies"),
           ("f3", "F3 every balcony and unlabelled region"), ("f4", "F4 F3 and access galleries"),
           ("f5", "F5 F4 and public staircases on the outline"))


def _units_line(name, us, extra=lambda u: ""):
    return f"- {name}: " + "; ".join(
        f"{u['floor_id']}:{u['unit_index']} ({u['unit_id']}){extra(u)}" for u in us)


def summary_corner(res, seed=SEED2):
    """Slice 3 of round 2: rule 1 variant C against A and B."""
    U = res["units"]
    cc = [c for u in U for c in u["corners_c"]]
    out = ["Rule 1, exposed corner, variants A and B (round 1) and C (the owner's amendment):", ""]
    out += _rule_table(res, ["r1_A", "r1_B", "r1_C"])
    out += ["", f"Variant C: units with a balcony merged into the living room "
            f"{sum(1 for u in U if u['r1_C_merged'])} ({sum(len(u['r1_C_merged']) for u in U)} "
            f"balconies); exposed corners on the merged rooms {len(cc)}, of these oblique (interior "
            f"angle outside 90 plus or minus {G.CORNER_OBLIQUE:g} degrees) "
            f"{sum(1 for c in cc if not c['counts'])}; units with no counting corner (pass) "
            f"{sum(1 for u in U if not any(c['counts'] for c in u['corners_c']))}; units refused "
            f"with no living room "
            f"{sum(1 for u in U if u['r1_C'] is False and 'living' not in u['types'])}.", "",
            f"Refused units, ten at random (seed {seed}), as floor id:unit index (unit id), "
            "counting corners by room:", "",
            _units_line("1 exposed corner, C", _sample(U, "r1_C", seed), lambda u: " " + ", ".join(
                f"{t} {n}" for t, n in sorted(_count(
                    c["room"] for c in u["corners_c"] if c["counts"]).items())))]
    return "\n".join(out) + "\n"


FINE_R3 = [(154, 1), (2149, 3), (2320, 0), (30373, 0), (45658, 1), (45750, 2), (47526, 0)]


def summary_area(res, seed=SEED2):
    """Slice 4 of round 2: the area order sub-rules alone, the joint of a and d, and the round 1
    cards the owner marked as fine."""
    U = res["units"]
    idx = {(u["floor_id"], u["unit_index"]): u for u in U}

    def cell(v):
        return "refused" if v is False else ("passes" if v else "skipped")
    out = ["Rule 3, area order, each sub-rule alone, the round 1 joint and the joint of a and d:", ""]
    out += _rule_table(res, [f"r3_{k}" for k in "abcde"] + ["r3_joint", "r3_ad"])
    out += ["", "The seven round 1 cards the owner marked \"the flat is fine\", with each sub-rule's "
            "verdict:", "",
            "| Floor:unit | a | b | c | d | e | Joint a and d |", "|---|---|---|---|---|---|---|"]
    for f, i in FINE_R3:
        u = idx.get((f, i))
        if u is None:
            out.append(f"| {f}:{i} | not in the run | | | | | |")
            continue
        out.append(f"| {f}:{i} | " + " | ".join(cell(u[f"r3_{k}"]) for k in "abcde")
                   + f" | {cell(u['r3_ad'])} |")
    out += ["", f"Refused units, ten at random (seed {seed}), joint of a and d, as floor id:unit "
            "index (unit id), failing sub-rules:", "",
            _units_line("3 area order, joint a and d", _sample(U, "r3_ad", seed),
                        lambda u: " " + "".join(k for k in "ad" if u[f"r3_{k}"] is False))]
    return "\n".join(out) + "\n"


CARDS_R4 = {"entry misread": [(10128, 6), (49987, 5), (8515, 2), (1851, 2)],
            "slender end stub": [(3163, 3), (14764, 0), (46980, 1), (47852, 5), (49935, 2)]}


def summary_hall(res, seed=SEED2):
    """Slice 5 of round 2: rule 4 with the entrance end exempt, and the round 1 cards."""
    U = res["units"]
    idx = {(u["floor_id"], u["unit_index"]): u for u in U}
    H = [h for u in U if u["halls"] for h in u["halls"]]
    slack = [(s, x) for h in H for s, x in zip(h["ends"], h["exempt"]) if s]
    out = ["Rule 4, hall slack, before (round 1) and after the entrance end is exempt:", ""]
    out += _rule_table(res, ["r4", "r4b"])
    out += ["", f"Corridors tested {len(H)}; ends with slack {len(slack)}, of these exempt as the "
            f"entrance end {sum(1 for _, x in slack if x)}.", "",
            "The round 1 cards the owner named, with each corridor's ends (slack, exempt):", "",
            "| Owner's reading | Floor:unit | Round 1 | Round 2 | Corridor ends |",
            "|---|---|---|---|---|"]
    v = {True: "passes", False: "refused", None: "skipped"}
    for name, cards in CARDS_R4.items():
        for f, i in cards:
            u = idx.get((f, i))
            if u is None:
                out.append(f"| {name} | {f}:{i} | not in the run | | |")
                continue
            ends = "; ".join(f"{h['index']}: " + ", ".join(
                f"{'slack' if s else ('none' if s is False else 'short')}"
                f"{' exempt' if x else ''}" for s, x in zip(h["ends"], h["exempt"]))
                for h in u["halls"] or [])
            out.append(f"| {name} | {f}:{i} | {v[u['r4']]} | {v[u['r4b']]} | {ends} |")
    out += ["", "Rule 5, foyer, is dropped on the owner's ruling: MSD never draws the foyer as a "
            "room of its own, it is the corridor's entrance end, which rule 4 now exempts.", "",
            f"Refused units, ten at random (seed {seed}), entrance end exempt, as floor id:unit "
            "index (unit id), corridors with a non-exempt slack end:", "",
            _units_line("4 hall slack, entrance end exempt", _sample(U, "r4b", seed), lambda u: " " + ", ".join(
                f"corridor {h['index']}" for h in u["halls"]
                if any(s and not x for s, x in zip(h["ends"], h["exempt"]))))]
    return "\n".join(out) + "\n"


CARDS_R8 = [(13204, 3), (9205, 1), (50831, 1), (6233, 2), (7838, 1)]
for _k, _n in (("r1", "R1 area over minimum rotated rectangle"),
               ("r2", "R2 largest inscribed rectangle over area")):
    for _t in SHAPE_T:
        LABEL[f"r8_{_k}_{_t:g}"] = ("8 living room shape", f"{_n}, at least {_t:g}")


def shape_threshold(U, k, target=0.02):
    """The threshold on 0.30 to 0.95 (step 0.01) whose unit refusal is nearest target, with its
    refused units (a unit is refused when a living room's ratio is below the threshold)."""
    us = [u for u in U if u["living_shape"]]
    best = None
    for n in range(30, 96):
        t = n / 100
        ref = [u for u in us if min(x[k] for x in u["living_shape"]) < t]
        if best is None or abs(len(ref) / len(us) - target) < abs(len(best[1]) / len(us) - target):
            best = (t, ref)
    return best[0], best[1], len(us)


def summary_shape(res, seed=SEED2):
    """Slice 6 of round 2: candidate rule 8, the living room shape."""
    U = res["units"]
    idx = {(u["floor_id"], u["unit_index"]): u for u in U}
    L = {k: sorted(x[k] for u in U for x in u["living_shape"]) for k in ("r1", "r2")}
    out = ["Rule 8, living room shape (new candidate): R1 is the living room area over the area of "
           "its minimum rotated rectangle; R2 is the largest rectangle inscribed in the room and "
           f"aligned with that rectangle's long side ({SHAPE_STEP} m grid) over the room area. A "
           "unit is refused when any living room's ratio is below the threshold.", "",
           f"Percentiles over the {len(L['r1'])} living rooms (value at index floor(q n)):", "",
           "| Ratio | q0.05 | q0.10 | q0.25 | q0.50 |", "|---|---:|---:|---:|---:|"]
    for k in ("r1", "r2"):
        out.append(f"| {k.upper()} | " + " | ".join(f"{pct(L[k], q):.3f}" for q in (0.05, 0.10, 0.25, 0.50)) + " |")
    out += [""] + _rule_table(res, [f"r8_{k}_{t:g}" for k in ("r1", "r2") for t in SHAPE_T])
    out += ["", "The five cards the owner called a shape defect, with each living room's ratios and "
            "their percentile among all living rooms (share of living rooms below):", "",
            "| Floor:unit | Living room | R1 | R1 percentile | R2 | R2 percentile |",
            "|---|---|---:|---:|---:|---:|"]
    import bisect
    for f, i in CARDS_R8:
        u = idx.get((f, i))
        if u is None or not u["living_shape"]:
            out.append(f"| {f}:{i} | none | | | | |")
            continue
        for x in u["living_shape"]:
            out.append(f"| {f}:{i} | {x['index']} | {x['r1']:.3f} | "
                       f"{100 * bisect.bisect_left(L['r1'], x['r1']) / len(L['r1']):.1f} | {x['r2']:.3f} | "
                       f"{100 * bisect.bisect_left(L['r2'], x['r2']) / len(L['r2']):.1f} |")
    for k in ("r1", "r2"):
        t, ref, n = shape_threshold(U, k)
        pick = sorted(random.Random(seed).sample(ref, min(10, len(ref))),
                      key=lambda u: (u["floor_id"], u["unit_index"]))
        named = sum(1 for f, i in CARDS_R8 if idx.get((f, i)) in ref)
        out += ["", f"{k.upper()} at {t:.2f} refuses {len(ref)} of {n} units with a living room "
                f"({100 * len(ref) / n:.2f} per cent), {named} of the five named cards among them. "
                f"Refused units, ten at random (seed {seed}), with the lowest ratio:", "",
                _units_line(f"8 living room shape, {k.upper()} below {t:.2f}", pick,
                            lambda u: f" {min(x[k] for x in u['living_shape']):.3f}")]
    return "\n".join(out) + "\n"


def _count(it):
    c = {}
    for x in it:
        c[x] = c.get(x, 0) + 1
    return c


# ---------------------------------------------------------------- round 3 summary

CARDS_R3_CORNER = {"false refusal": [(23769, 0), (7358, 4)], "retaining wall": [(8025, 1)],
                   "studio, kitchen corner": [(49895, 2)]}
CARDS_R3_DEAD = {"closet, under the line": [(6599, 2), (9691, 1), (3163, 3)],
                 "squarish place, over": [(7693, 3), (22740, 1)],
                 "circulation, passes": [(50611, 0), (1373, 0)]}
CARDS_R3_SHAPE = {"bad plan": [(11444, 3), (15292, 1), (1869, 2), (2999, 1), (4621, 2)],
                  "corridor arm, unsure": [(26157, 1), (47715, 2), (50826, 2), (50944, 3), (7633, 0)]}
CARDS_R3_KITCHEN = {"round 1": [(770, 1), (7838, 1), (6233, 2)],
                    "round 2": [(10064, 3), (13855, 0), (2323, 1)]}
for _me in MERGE_EDGES:
    LABEL[f"r1_C_{_me:g}"] = ("1 exposed corner", f"C, balcony merged at {_me:g} m of shared edge")
LABEL["r3_d2"] = ("3 area order", "d amended: bathrooms smaller than the smallest bedroom")
LABEL["r3_ad2"] = ("3 area order", "joint of a and d amended")
for _A in DEAD_A:
    LABEL[f"r4c_{_A:g}"] = ("4 dead end", f"corridor end past its last way in at most {_A:g} m2")
for _t in NECK_T:
    LABEL[f"r8_neck_{_t:g}"] = ("8 living room shape", f"neck at least {_t:g} m")
for _L in KL_L:
    LABEL[f"r9_{_L:g}"] = ("9 kitchen attached", f"open boundary {_L:g} m or a door to the living room")
LABEL["r10"] = ("10 bathroom through the kitchen", "no unit whose bathrooms are reached only through a kitchen")
LABEL["r1_D"] = ("1 exposed corner", "D: true corner, both sides of the room on the outline")
LABEL["r11_i"] = ("11 zone division", "i: living room reached without a corridor with a bedroom door")
LABEL["r11_ii"] = ("11 zone division", "ii: without a corridor with doors to every bedroom")
LABEL["r11_iii"] = ("11 zone division", "iii: without passing a bedroom door inside a corridor")
for _k in (3, 5):
    for _h in GLAZE_H:
        LABEL.setdefault(f"r6F{_k}_{_h}", ("6 glazing area", f"h {_h} m, F{_k}"))
for _D in REACH_D:
    for _c in REACH_C:
        LABEL.setdefault(f"r7F5_{_D:g}_{_c:g}", ("7 daylight reach", f"F5, D {_D:g} m, c {_c:g}"))


def _qs(xs):
    return ", ".join(f"{q:g}: {pct(xs, q):.2f}" for q in (0.02, 0.05, 0.25, 0.5, 0.75, 0.95)) if xs else "none"


def _rank(xs, v):
    """Per cent of xs below v."""
    return 100.0 * sum(1 for x in xs if x < v) / len(xs) if xs else float("nan")


def summary_round3(res, seed=SEED2):
    """Round 3, after the owner's marks of 2026-11-06, evening."""
    U = res["units"]
    idx = {(u["floor_id"], u["unit_index"]): u for u in U}
    v = {True: "passes", False: "refused", None: "skipped"}
    out = ["### Rule 1, exposed corner, corner detection fixed", "",
           f"Corners are now two walls on the outline with wall jogs, steps and chamfers up to "
           f"{G.JOG_MAX:g} m between them; a balcony merges across a wall up to {G.MERGE_TOL:g} m and "
           "the wall strip merges with it; a unit with no living room passes.", ""]
    out += _rule_table(res, ["r1_A", "r1_B", "r1_C"] + [f"r1_C_{me:g}" for me in MERGE_EDGES])
    nl = [u for u in U if "living" not in u["room_types"]]
    out += ["", f"Units with no living room: {len(nl)}, refused by C: {sum(1 for u in nl if u['r1_C'] is False)}.",
            "", "| Owner's reading | Floor:unit | C |", "|---|---|---|"]
    for name, cards in CARDS_R3_CORNER.items():
        for f, i in cards:
            u = idx.get((f, i))
            out.append(f"| {name} | {f}:{i} | {v[u['r1_C']] if u else 'not in the run'} |")
    out += ["", _units_line("1 exposed corner, C round 3", _sample(U, "r1_C", seed)), "",
            "### Rule 3, area order, d amended", ""]
    out += _rule_table(res, ["r3_a", "r3_d", "r3_d2", "r3_ad", "r3_ad2"])
    u = idx.get((3583, 2))
    if u:
        out += ["", f"Floor 3583 unit 2: a {v[u['r3_a']]}, d {v[u['r3_d']]}, d amended {v[u['r3_d2']]}, "
                f"joint amended {v[u['r3_ad2']]}."]
    out += ["", _units_line("3 area order, a and d amended", _sample(U, "r3_ad2", seed)), "",
            "### Rule 4, hall slack fixed and the dead end", ""]
    out += _rule_table(res, ["r4b"] + [f"r4c_{A:g}" for A in DEAD_A])
    D = [d for u in U if u["dead_ends"] for d in u["dead_ends"]]
    Dp = [d["area"] for d in D if d["area"] > 0]
    out += ["", f"Corridor ends measured {len(D)}, with a dead end past the last way in {len(Dp)}; "
            "dead end area quantiles " + _qs(Dp) + " m2.", "",
            "| Owner's reading | Floor:unit | Largest dead end m2 | Its least width m | Percentile | r4b |",
            "|---|---|---:|---:|---:|---|"]
    allmax = [max((d["area"] for d in u["dead_ends"]), default=0.0) for u in U if u["dead_ends"] is not None]
    for name, cards in CARDS_R3_DEAD.items():
        for f, i in cards:
            u = idx.get((f, i))
            if u is None or u["dead_ends"] is None:
                out.append(f"| {name} | {f}:{i} | n/a | | | |")
                continue
            m = max(u["dead_ends"], key=lambda d: d["area"], default={"area": 0.0, "width": 0.0})
            out.append(f"| {name} | {f}:{i} | {m['area']:.2f} | {m['width']:.2f} | "
                       f"{_rank(allmax, m['area']):.1f} | {v[u['r4b']]} |")
    rates = {A: next(r for r in table(res, [f"r4c_{A:g}"])[0])["unit_pct"] for A in DEAD_A}
    pick = min(DEAD_A, key=lambda A: (abs(rates[A] - 5.0)))
    out += ["", f"Line nearest 5 per cent: {pick:g} m2 ({rates[pick]:.2f} per cent).", "",
            _units_line(f"4 dead end, {pick:g} m2", _sample(U, f"r4c_{pick:g}", seed), lambda u: " " + ", ".join(
                f"corridor {d['index']} end {d['end']} {d['area']:.2f} m2 width {d['width']:.2f}"
                for d in u["dead_ends"] if d["area"] > pick)), "",
            "### Rule 8, living room shape, the ten marked cards and the neck", ""]
    out += _rule_table(res, ["r8_r1_0.6"] + [f"r8_neck_{t:g}" for t in NECK_T])
    L8 = [x for u in U for x in u["living_shape"]]
    r1s, r2s = [x["r1"] for x in L8], [x["r2"] for x in L8]
    nk = [x["neck"] for x in L8 if x["neck"] is not None]
    out += ["", f"Living rooms {len(L8)}, with a neck up to {NECK_MAX:g} m {len(nk)}; neck quantiles "
            + _qs(nk) + " m.", "", "| Owner's reading | Floor:unit | R1 | pct | R2 | pct | Neck m |",
            "|---|---|---:|---:|---:|---:|---:|"]
    for name, cards in CARDS_R3_SHAPE.items():
        for f, i in cards:
            u = idx.get((f, i))
            if u is None or not u["living_shape"]:
                out.append(f"| {name} | {f}:{i} | n/a | | | | |")
                continue
            x = min(u["living_shape"], key=lambda e: e["r1"])
            out.append(f"| {name} | {f}:{i} | {x['r1']:.3f} | {_rank(r1s, x['r1']):.1f} | {x['r2']:.3f} | "
                       f"{_rank(r2s, x['r2']):.1f} | {x['neck'] if x['neck'] is not None else 'none'} |")
    out += ["", "### Rule 9, kitchen attached to the living room", ""]
    out += _rule_table(res, [f"r9_{L:g}" for L in KL_L])
    out += ["", "| Owner's mark | Floor:unit | Open boundary m | Door | At 1.5 m |", "|---|---|---:|---|---|"]
    for name, cards in CARDS_R3_KITCHEN.items():
        for f, i in cards:
            u = idx.get((f, i))
            if u is None or not u["kitchen_living"]:
                out.append(f"| {name} | {f}:{i} | n/a | | |")
                continue
            k = min(u["kitchen_living"], key=lambda e: (e["door"], e["open"]))
            out.append(f"| {name} | {f}:{i} | {k['open']:.2f} | {'yes' if k['door'] else 'no'} | {v[u['r9_1.5']]} |")
    out += ["", _units_line("9 kitchen attached, 1.5 m", _sample(U, "r9_1.5", seed)), "",
            "### Rule 10, bathroom reached only through the kitchen", ""]
    out += _rule_table(res, ["r10"])
    BK = [u for u in U if u["bath_kitchen"] and u["bath_kitchen"]["baths"]]
    only = [u for u in BK if u["bath_kitchen"]["only"]]
    nf = sum(1 for u in only if u["bath_kitchen"]["fails"])
    out += ["", f"Units with a bathroom reached only through a kitchen: {len(BK)}; with no other "
            f"bathroom reached (r10 refused): {len(only)}; of these failed by the circulation check "
            f"today: {nf}."]
    u = idx.get((13444, 1))
    if u:
        bk = u["bath_kitchen"]
        out.append(f"Floor 13444 unit 1: r10 {v[u['r10']]}, circulation check "
                   f"{'fails' if bk and bk['fails'] else 'passes'}.")
    out += ["", _units_line("10 bathroom through the kitchen", _sample(U, "r10", seed)), "",
            "### Units with no kitchen and no bathroom", ""]
    nkb = [u for u in U if "kitchen" not in u["room_types"] and "bathroom" not in u["room_types"]]
    out.append(f"{len(nkb)} units on {len({u['floor_id'] for u in nkb})} floors (floor 5757 unit 1 is "
               "one); not excluded. First twenty: " + ", ".join(
                   f"{u['floor_id']}:{u['unit_index']} ({'+'.join(u['room_types'])})" for u in nkb[:20]))
    return "\n".join(out) + "\n"


CARDS_RD4_CORNER = {"true corner, passes (2174:3)": (2174, 3), "living plus balcony, passes (5389:0)": (5389, 0),
            "bad plan (1025:0)": (1025, 0)}
CARDS_RD4_ZONE = {"zone division (6737:4)": (6737, 4), "zone division (7474:2)": (7474, 2)}
LENIENT = 5.0  # per cent of units, the band a candidate variant is read against


def summary_round4(res, seed=SEED2):
    """Round 4, after the owner's marks of 2026-11-07."""
    U = res["units"]
    idx = {(u["floor_id"], u["unit_index"]): u for u in U}
    v = {True: "passes", False: "refused", None: "skipped"}
    out = ["### Rule 1, true corner (variant D)", "",
           "D counts a corner only when both sides of the room holding it face the outline along "
           f"their whole length, at most {G.TRUE_TOL:g} m excepted; gap edges along either wall no "
           "longer count toward the jog limit (this also changes C).", ""]
    out += _rule_table(res, ["r1_C", "r1_D"])
    cd = sum(1 for u in U if u["r1_C"] is False and u["r1_D"] is True)
    dc = sum(1 for u in U if u["r1_C"] is True and u["r1_D"] is False)
    out += ["", f"Refused by C and passed by D: {cd}; passed by C and refused by D: {dc}.", "",
            "| Owner's reading | Floor:unit | C | D |", "|---|---|---|---|"]
    for name, k in CARDS_RD4_CORNER.items():
        u = idx.get(k)
        out.append(f"| {name} | {k[0]}:{k[1]} | {v[u['r1_C']] if u else 'n/a'} | {v[u['r1_D']] if u else 'n/a'} |")
    out += ["", _units_line("1 true corner, D", _sample(U, "r1_D", seed), lambda u: " " + ", ".join(
        f"{c['room']} {'true' if c['true'] else 'partial'}" for c in u["corners_d"])), "",
        "### Rule 11, zone division", ""]
    keys = ["r11_i", "r11_ii", "r11_iii"]
    out += _rule_table(res, keys)
    out += ["", "| Owner's note | Floor:unit | i | ii | iii |", "|---|---|---|---|---|"]
    for name, k in CARDS_RD4_ZONE.items():
        u = idx.get(k)
        out.append(f"| {name} | {k[0]}:{k[1]} | " + " | ".join(v[u[x]] if u else "n/a" for x in keys) + " |")
    rates = {x: table(res, [x])[0][0]["unit_pct"] for x in keys}
    pick = min(keys, key=lambda x: abs(rates[x] - LENIENT))
    out += ["", f"Variant nearest {LENIENT:g} per cent: {pick} ({rates[pick]:.2f} per cent).", ""]
    for x in keys:
        out += [_units_line(f"11 zone division, {x}", _sample(U, x, seed)), ""]
    out += ["### Rule 4, dead end, line of record", ""]
    out += _rule_table(res, [f"r4c_{A:g}" for A in DEAD_A])
    u = idx.get((3163, 3))
    if u and u["dead_ends"]:
        m = max(u["dead_ends"], key=lambda d: d["area"])
        out += ["", f"Line of record {DEAD_LINE:g} m2. Floor 3163 unit 3 (borderline pass): largest dead end "
                f"{m['area']:.2f} m2, least width {m['width']:.2f} m, {v[u[f'r4c_{DEAD_LINE:g}']]} at the line."]
    out += ["", _units_line(f"4 dead end, {DEAD_LINE:g} m2 (line of record)", _sample(U, f"r4c_{DEAD_LINE:g}", seed)),
            "", "### Rule 10, bathroom through the kitchen (unchanged)", ""]
    out += _rule_table(res, ["r10"])
    out += ["", "### Dataset labels: corridor against living room", ""]
    both = [u for u in U if u["largest"]["corridor"] > 0 and u["largest"]["living"] > 0]
    big = [u for u in both if u["largest"]["corridor"] > u["largest"]["living"]]
    c15 = [u for u in U if u["largest"]["corridor"] > 15.0]
    out.append(f"Units {len(U)}; with a corridor and a living room {len(both)}; of these, largest "
               f"corridor larger than the largest living room {len(big)} "
               f"({100.0 * len(big) / max(1, len(both)):.2f} per cent; {100.0 * len(big) / max(1, len(U)):.2f} "
               f"per cent of all units). Units whose largest corridor exceeds 15 m2: {len(c15)} "
               f"({100.0 * len(c15) / max(1, len(U)):.2f} per cent). Living rooms include the room-as-living "
               "relabel.")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(DATA_DEFAULT))
    ap.add_argument("--run", default="run9")
    ap.add_argument("--out", help="output folder (default <data>/corpus_out/<run>/practice_candidates)")
    ap.add_argument("--limit", type=int, help="first N floors only (timing trial)")
    ap.add_argument("--floors", type=int, nargs="+", help="these floor ids only (spot checks)")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--room-as-living", action="store_true",
                    help="in a unit with no living room, read the largest bedroom of MSD subtype "
                         "ROOM as living (output default <data>/corpus_out/<run>/"
                         "practice_candidates_room_as_living)")
    a = ap.parse_args()
    sub_dir = "practice_candidates_room_as_living" if a.room_as_living else "practice_candidates"
    od = Path(a.out) if a.out else Path(a.data) / "corpus_out" / a.run / sub_dir
    od.mkdir(parents=True, exist_ok=True)
    res = run(a.data, a.run, a.limit, a.room_as_living, a.floors)
    (od / "practice_candidates.json").write_text(json.dumps(res), encoding="utf-8")
    md = (summary_md(res, a.seed) + "\n" + summary_67(res, a.seed)
          + "\n## Round 2\n\n" + summary_outline(res) + "\n" + summary_facade(res)
          + "\n" + summary_corner(res) + "\n" + summary_area(res)
          + "\n" + summary_hall(res) + "\n" + summary_shape(res)
          + "\n## Round 3\n\n" + summary_round3(res)
          + "\n## Round 4\n\n" + summary_round4(res))
    (od / "summary.md").write_text(md, encoding="utf-8")
    print(md)
    for m in res["mismatches"][:10]:
        print("mismatch", m)
    for e in res["errors"][:10]:
        print("error", e)


if __name__ == "__main__":
    main()
