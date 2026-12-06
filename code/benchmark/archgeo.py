"""Unit geometry for the architects' rules (tier 4 of benchmark/clauses.toml).

One view of a unit, UnitGeo, built from a graded unit (tables.Unit) by from_unit(), and the measures of
the architects' rules that read it. A measure takes the view and the values of its clause, and returns
the number of breaks (0: the unit meets the rule) or None where the rule does not apply. Every limit
comes from the clause values; the constants below are geometric tolerances of the reading, each with
its basis.
"""
from __future__ import annotations

from shapely.geometry import Polygon

OPEN = 0.05       # no clause: contact tolerance, not a rule; two rooms closer than this share a boundary: grade.OPEN, the grader's own contact tolerance
DOOR_BUF = 0.02   # no clause: door buffer, not a rule; a door touches a room within this distance: the grader's door buffer (egress reading)


def open_len(a, b):
    """Open boundary between two room polygons (as tables.open_len); 0 when a wall separates them."""
    if a.distance(b) >= OPEN:
        return 0.0
    return max(0.0, a.boundary.intersection(b.buffer(OPEN)).length - 2 * OPEN)


class UnitGeo:
    """Rooms, the pairwise connection facts (cached) and the entrance contacts of one unit.

    u is a dict {"key", "rooms": [(type, polygon)], "doors": [(kind, polygon, width)],
    "ent": [entrance door polygons], "outline": floor outline polygon or None, "cores": [core polygons]
    (optional)}."""

    def __init__(self, u):
        self.u = u
        self.key = u.get("key")
        self.rooms = u["rooms"]
        self.types = [t for t, _g in self.rooms]
        self.geoms = [g for _t, g in self.rooms]
        self.outline = u.get("outline")
        dbuf = [(k, g, w, g.buffer(DOOR_BUF)) for k, g, w in u["doors"]]
        self.dbuf = dbuf
        n = len(self.rooms)
        self.door = {}
        self.dist = {}
        self.ol = {}
        touch = [[db.intersects(g) for g in self.geoms] for _k, _g, _w, db in dbuf]
        for i in range(n):
            for j in range(i + 1, n):
                a, b = self.geoms[i], self.geoms[j]
                d = a.distance(b)
                self.dist[i, j] = d
                self.door[i, j] = any(t[i] and t[j] for t in touch)
                self.ol[i, j] = open_len(a, b) if d < OPEN else 0.0
        self.entbuf = [e.buffer(DOOR_BUF) for e in u["ent"]]
        self.ent_touch = [any(e.intersects(g) for e in self.entbuf) for g in self.geoms]
        self.cache = {}

    def _k(self, i, j):
        return (i, j) if i < j else (j, i)

    def conn(self, i, j, open_min):
        """A connection between rooms i and j: a door, or an opening of open_min or more ('door': a door
        only; None: any boundary contact)."""
        k = self._k(i, j)
        if self.door[k]:
            return True
        if open_min == "door":
            return False
        if open_min is None:
            return self.dist[k] < OPEN
        return self.ol[k] >= open_min - 1e-9

    def openl(self, i, j):
        return self.ol[self._k(i, j)]

    def hasdoor(self, i, j):
        return self.door[self._k(i, j)]

    def idx(self, *types):
        return [i for i, t in enumerate(self.types) if t in types]

    def area(self, i):
        return self.geoms[i].area


def unit_dict(sub, F, unit_index, entrance_map):
    """The UnitGeo input of one unit of a parsed submission: rooms of positive area, the doors that touch
    them (kind, polygon, stated width), the unit's entrance doors and the floor outline."""
    doors = [(d["kind"], d["_g"], d["_w"]) for d in sub["doors"]]
    for u in sub["units"]:
        if u["unit_index"] != unit_index:
            continue
        rs = [(r["type"], r["_g"]) for r in u["rooms"] if r["_g"].area > 0]
        ud = [d for d in doors if any(d[1].buffer(DOOR_BUF).intersects(g) for _t, g in rs)]
        return {"key": unit_index, "rooms": rs, "doors": ud,
                "ent": [d["_g"] for d in entrance_map.get(unit_index, [])],
                "outline": (F or {}).get("outline"), "cores": list((F or {}).get("core_g") or [])}
    raise KeyError(unit_index)


def from_unit(G, u):
    """The UnitGeo of a graded unit (tables.Unit), cached on the unit."""
    if "geo" not in u.cache:
        fl = u.floor
        if "emap" not in fl:
            fl["emap"] = G.entrance_map(fl["sub"])[0]
        u.cache["geo"] = UnitGeo(unit_dict(fl["sub"], fl["F"], u.index, fl["emap"]))
    return u.cache["geo"]


def polys(g):
    if g is None or g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    return [p for p in getattr(g, "geoms", []) if isinstance(p, Polygon) and not p.is_empty]


def lines(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "LineString":
        return [g]
    return [x for x in getattr(g, "geoms", []) if x.geom_type == "LineString"]


# ---------------------------------------------------------------- measures (filled below by section)
#
# Geometry of the architects' rules. Each rule is rule(ug, v) -> int | None: the number of breaks (rooms,
# pairs or kitchens that break it; 0 when the unit meets it) or None where the rule does not apply. v holds the
# clause values; a key ends in its unit (_m, _m2, _deg) or carries none for a ratio or share. Every function that
# reads a connection or an opening length takes it from v["open_min_m"] (clause T-CONNECT).

import heapq  # noqa: E402
import math  # noqa: E402

import shapely  # noqa: E402
from shapely.geometry import LineString  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

W_TOL = 0.005        # no clause: numeric tolerance; width tolerance of a square opening: the grader's width tolerance (grade.py, round 3 method)
MITRE_LIMIT = 5.0    # no clause: shapely parameter; mitre limit of every square opening: shapely's default, kept explicit so the reading is fixed
DISC_TOL = 0.005     # no clause: numeric tolerance; tolerance of shapely.maximum_inscribed_circle: 5 mm, below any limit read from it
FAC_D = 0.50         # no clause: facade reading tolerance, not a rule; a room edge lies on a wall line within this distance: the grader's facade ring tolerance (grade.WIN_TOL); walls are at most 0.45 m
PAR_DEG = 20.0       # no clause: parallel tolerance of the grader, not a rule; a room edge lies on a wall line only when parallel within this angle (grade.KITCHEN_EDGE_PARALLEL)
RUN_SAME_DEG = 30.0  # agent judgment: facade pieces within 30 deg of each other run in one direction (one facade)
RUN_CROSS_DEG = 60.0  # agent judgment: facade pieces 60 deg or more off the main direction form the second facade
TRAV = ("corridor", "living", "dining", "kitchen")   # agent judgment: a walk from the entrance crosses the public
#                                                       rooms and the kitchen only; private rooms are not crossed
EPS = 1e-9   # no clause: float noise


def _memo(ug, key, fn):
    if key not in ug.cache:
        ug.cache[key] = fn()
    return ug.cache[key]


def mrr(g):
    """(short, long, angle of the long side in deg) of the minimum rotated rectangle."""
    r = g.minimum_rotated_rectangle
    xs = list(r.exterior.coords)
    a = math.dist(xs[0], xs[1])
    b = math.dist(xs[1], xs[2])
    p, q = (xs[0], xs[1]) if a >= b else (xs[1], xs[2])
    return min(a, b), max(a, b), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))


def room_mrr(ug, i):
    return _memo(ug, ("mrr", i), lambda: mrr(ug.geoms[i]))


def adiff(a, b):
    d = abs(a - b) % 180.0
    return min(d, 180.0 - d)


def residue(g, w):
    """Square (mitre) opening of width w -> (whole room narrower than w, [residue parts])."""
    r = (w - W_TOL) / 2
    op = g.buffer(-r, join_style="mitre", mitre_limit=MITRE_LIMIT)
    if op.is_empty:
        return True, [g]
    op = op.buffer(r, join_style="mitre", mitre_limit=MITRE_LIMIT).intersection(g)
    return False, [p for p in polys(g.difference(op)) if p.area > 1e-6]


def disc_w(g):
    """Diameter of the largest inscribed disc; None when shapely cannot compute it."""
    try:
        return 2 * shapely.maximum_inscribed_circle(g, DISC_TOL).length
    except Exception:  # noqa: BLE001
        return None


# ------------------------------------------------------------------ wall lines (facade, shared walls)

def wall_pieces(g, ring, rb):
    """[(angle deg, length)]: parts of the room boundary within FAC_D of the ring and parallel to it there. A room
    sits one wall thickness from the ring, so its boundary runs inside the band; a wall end meeting the ring at a
    right angle is not counted."""
    out = []
    for p in polys(g.simplify(0.02)):
        cs = list(p.exterior.coords)
        for a, b in zip(cs, cs[1:]):
            if math.dist(a, b) < 1e-6:
                continue
            s = LineString([a, b])
            if s.distance(ring) > FAC_D:
                continue
            ds = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for q in lines(s.intersection(rb)):
                if q.length < 1e-4:
                    continue
                m = q.interpolate(0.5, normalized=True)
                t = ring.project(m)
                L = ring.length
                t1, t2 = (t - 0.05) % L, (t + 0.05) % L
                p1, p2 = ring.interpolate(t1), ring.interpolate(t2)
                if t2 < t1:   # wraps over the ring's start point
                    p1, p2 = ring.interpolate(max(0.0, t - 0.05)), ring.interpolate(min(L, t + 0.05))
                dr = math.degrees(math.atan2(p2.y - p1.y, p2.x - p1.x))
                if adiff(dr, ds) <= PAR_DEG:
                    out.append((ds, q.length))
    return out


def facade(ug):
    """[per room: [(angle, length)] of its facade pieces], or None without a floor outline."""
    def f():
        ol = ug.outline
        if ol is None or ol.is_empty:
            return None
        ring = LineString(ol.exterior.coords)
        rb = ring.buffer(FAC_D)
        return [wall_pieces(g, ring, rb) for g in ug.geoms]
    return _memo(ug, "facade", f)


def corner_runs(pieces):
    """(A, B): facade length along the main direction and across it."""
    if not pieces:
        return 0.0, 0.0
    best, th = -1.0, 0.0
    for ang, _l in pieces:
        A = sum(l for a, l in pieces if adiff(a, ang) <= RUN_SAME_DEG)
        if A > best:
            best, th = A, ang
    return best, sum(l for a, l in pieces if adiff(a, th) >= RUN_CROSS_DEG)


def shared_wall(ug, i, j):
    """Wall length room i shares with room j: i's edges within FAC_D of j's outline and parallel to it."""
    def f():
        m = 0.0
        for p in polys(ug.geoms[j]):
            ring = LineString(p.exterior.coords)
            m = max(m, sum(l for _a, l in wall_pieces(ug.geoms[i], ring, ring.buffer(FAC_D))))
        return m
    return _memo(ug, ("wall", i, j), f)


# ------------------------------------------------------------------ walks over door and opening nodes

def walk_nodes(ug, open_min):
    """[(x, y, rooms, kind)]: every door (centroid; kind 'entrance' or 'door') and every opening of open_min or
    more (centroid of the shared boundary; kind 'open')."""
    def f():
        nodes = []
        for k, g, _w, db in ug.dbuf:
            rs = frozenset(i for i, G in enumerate(ug.geoms) if db.intersects(G))
            if rs:
                c = g.centroid
                nodes.append((c.x, c.y, rs, "entrance" if k == "entrance" else "door"))
        for (i, j), ol in ug.ol.items():
            if ol >= open_min - EPS:
                c = ug.geoms[i].boundary.intersection(ug.geoms[j].buffer(OPEN)).centroid
                nodes.append((c.x, c.y, frozenset((i, j)), "open"))
        return nodes
    return _memo(ug, ("nodes", open_min), f)


def _byroom(nodes):
    br = {}
    for n, x in enumerate(nodes):
        for r in x[2]:
            br.setdefault(r, []).append(n)
    return br


def entrance_walk(ug, open_min):
    """Shortest walk from the entrance to a living room node, through TRAV rooms (any room when none reaches it).
    None without a living room, without an entrance node or without a route."""
    def f():
        liv = set(ug.idx("living"))
        if not liv:
            return None
        nodes = walk_nodes(ug, open_min)
        br = _byroom(nodes)

        def dij(trav):
            start = [n for n, x in enumerate(nodes) if x[3] == "entrance"]
            dist = {n: 0.0 for n in start}
            pq = [(0.0, n) for n in start]
            heapq.heapify(pq)
            done = set()
            while pq:
                d, n = heapq.heappop(pq)
                if n in done:
                    continue
                done.add(n)
                x, y, rs, _k = nodes[n]
                for r in rs:
                    if trav is not None and ug.types[r] not in trav:
                        continue
                    for m in br[r]:
                        if m in done:
                            continue
                        nd = d + math.hypot(nodes[m][0] - x, nodes[m][1] - y)
                        if nd < dist.get(m, math.inf) - 1e-12:
                            dist[m] = nd
                            heapq.heappush(pq, (nd, m))
            return start, dist
        start, dist = dij(TRAV)
        if not start:
            return None
        ln = [dist[n] for n, x in enumerate(nodes) if x[2] & liv and n in dist]
        if not ln:
            _s, dist = dij(None)
            ln = [dist[n] for n, x in enumerate(nodes) if x[2] & liv and n in dist]
        return min(ln) if ln else None
    return _memo(ug, ("entwalk", open_min), f)


def room_walk(ug, nodes, k, targets):
    """Shortest walk from any node of room k to any node of a target room, through any room but k and the
    targets; None when no route."""
    tg = set(targets)
    start = [n for n, x in enumerate(nodes) if k in x[2]]
    end = {n for n, x in enumerate(nodes) if x[2] & tg}
    if not start or not end:
        return None
    br = _byroom(nodes)
    dist = {n: 0.0 for n in start}
    pq = [(0.0, n) for n in start]
    heapq.heapify(pq)
    done = set()
    while pq:
        d, n = heapq.heappop(pq)
        if n in done:
            continue
        done.add(n)
        if n in end:
            return d
        x, y, rs, _k = nodes[n]
        for r in rs:
            if r == k or r in tg:
                continue
            for m in br[r]:
                if m == n or m in done:
                    continue
                nd = d + math.hypot(nodes[m][0] - x, nodes[m][1] - y)
                if nd < dist.get(m, math.inf) - 1e-12:
                    dist[m] = nd
                    heapq.heappush(pq, (nd, m))
    return None


# ------------------------------------------------------------------ the rules

def narrow_piece(ug, v):
    """Rooms (balcony excepted) narrower than v["width_m"] as a whole or holding a residue piece of
    v["piece_area_min_m2"] or more after a square opening of that width."""
    idx = [i for i, t in enumerate(ug.types) if t != "balcony"]
    if not idx:
        return None
    from shapely import affinity

    def res(i):
        # turned to the axis of the minimum rotated rectangle first (the round 6 reading); the mitre opening is an
        # edge offset, so the turn changes the result by rounding only
        g = ug.geoms[i]
        return residue(affinity.rotate(g, -room_mrr(ug, i)[2], origin=g.centroid), v["width_m"])
    n = 0
    for i in idx:
        whole, ps = _memo(ug, ("residue", i, v["width_m"]), lambda i=i: res(i))
        if whole or any(p.area >= v["piece_area_min_m2"] - EPS for p in ps):
            n += 1
    return n


def _ratio_breaks(ug, idx, lim):
    n = 0
    for i in idx:
        s, lo, _a = room_mrr(ug, i)
        if s > 0 and lo / s > lim + EPS:
            n += 1
    return n


def living_proportion(ug, v):
    """Living rooms whose minimum rotated rectangle is longer than v["ratio_max"] times its short side."""
    idx = ug.idx("living")
    return _ratio_breaks(ug, idx, v["ratio_max"]) if idx else None


def bathroom_proportion(ug, v):
    """The largest bathroom, when its minimum rotated rectangle is longer than v["ratio_max"] times its short side."""
    idx = ug.idx("bathroom")
    if not idx:
        return None
    return _ratio_breaks(ug, [max(idx, key=ug.area)], v["ratio_max"])


def kitchen_proportion(ug, v, G=None):
    """Kitchens of grade.kitchen_proportions (G: the grader module, passed by the caller) that break: open to the
    living room along v["attach_share_min"] or more of the long side and shorter than v["open_short_min_m"]
    across, or else longer than v["ratio_max"] times the short side."""
    if G is None:
        raise ValueError("kitchen_proportion needs the grader module G")
    kp = _memo(ug, "kprop", lambda: G.kitchen_proportions(ug.rooms))
    if not kp:
        return None
    n = 0
    for k in kp:
        if k["attach"] >= v["attach_share_min"]:
            n += k["short"] < v["open_short_min_m"]
        else:
            n += k["short"] <= 0 or k["long"] / k["short"] > v["ratio_max"] + EPS
    return n


def corridor_facade_contact(ug, v):
    """Corridors whose boundary runs along the exterior facade for v["contact_min_m"] or more."""
    fc = facade(ug)
    ci = ug.idx("corridor")
    if fc is None or not ci:
        return None
    return sum(1 for i in ci if sum(l for _a, l in fc[i]) >= v["contact_min_m"] - EPS)


def boxy_corridor(ug, v):
    """1 when the union of the corridors, closed by v["close_m"], holds a disc of v["disc_min_m"] or more."""
    ci = ug.idx("corridor")
    if not ci:
        return None
    g = v["close_m"]
    un = unary_union([ug.geoms[i] for i in ci])
    cl = un.buffer(g / 2, join_style="mitre", mitre_limit=MITRE_LIMIT).buffer(-g / 2, join_style="mitre",
                                                                               mitre_limit=MITRE_LIMIT)
    ds = [2 * shapely.maximum_inscribed_circle(p, DISC_TOL).length for p in polys(cl)]
    if not ds:
        return None
    return int(max(ds) >= v["disc_min_m"] - EPS)


def bathrooms_side_by_side(ug, v):
    """Pairs of bathrooms that both connect (v["open_min_m"]) to one common room and either lie side by side
    (gap v["gap_max_m"] or less along v["shared_min_m"] or more) or have their doors onto that room
    v["door_dist_max_m"] or less apart."""
    bt = ug.idx("bathroom")
    if len(bt) < 2:
        return None
    om = v["open_min_m"]
    nodes = walk_nodes(ug, om)
    nb = {b: {j for j in range(len(ug.types)) if j != b and ug.types[j] != "bathroom" and ug.conn(b, j, om)}
          for b in bt}
    n = 0
    for x, a in enumerate(bt):
        for b in bt[x + 1:]:
            common = nb[a] & nb[b]
            if not common:
                continue
            ga, gb = ug.geoms[a], ug.geoms[b]
            if ga.distance(gb) <= v["gap_max_m"] and \
                    ga.boundary.intersection(gb.buffer(v["gap_max_m"])).length >= v["shared_min_m"]:
                n += 1
                continue
            dd = math.inf
            for c in common:
                pa = [(q[0], q[1]) for q in nodes if a in q[2] and c in q[2]]
                pb = [(q[0], q[1]) for q in nodes if b in q[2] and c in q[2]]
                dd = min([dd] + [math.dist(p, q) for p in pa for q in pb])
            n += dd <= v["door_dist_max_m"] + EPS
    return n


def corridor_waste(ug, v):
    """1 when the corridors take more than v["share_max"] of the net room area (every room but balconies)."""
    net = sum(ug.area(i) for i, t in enumerate(ug.types) if t != "balcony")
    if net <= 0:
        return None
    return int(sum(ug.area(i) for i in ug.idx("corridor")) / net > v["share_max"] + EPS)


def storeroom_unusable(ug, v):
    """Storerooms whose inscribed disc is below v["disc_min_m"] or whose minimum rotated rectangle is longer
    than v["ratio_max"] times its short side."""
    si = ug.idx("storeroom")
    if not si:
        return None
    n = 0
    for i in si:
        s, lo, _a = room_mrr(ug, i)
        d = disc_w(ug.geoms[i]) or 0.0
        n += d < v["disc_min_m"] or (lo / s if s > 0 else 0.0) > v["ratio_max"]
    return n


def kitchen_link(ug, v):
    """None when the unit has no kitchen, no living room, or a dining room (there clause V2-ARCH-KITCHEN-DINING
    decides); else one dict per kitchen with no door or opening of v["open_min_m"] to a living room: S = longest
    wall it shares with a living room, W = shortest walk from it to a living room (None: no route)."""
    def f():
        kit, din, liv = ug.idx("kitchen"), ug.idx("dining"), ug.idx("living")
        if not kit or din or not liv:
            return None
        om = v["open_min_m"]
        out = []
        for k in kit:
            if any(ug.conn(k, t, om) for t in liv):
                continue
            out.append({"S": max([0.0] + [shared_wall(ug, k, t) for t in liv]),
                        "W": room_walk(ug, walk_nodes(ug, om), k, liv)})
        return out
    return _memo(ug, ("klink", v["open_min_m"]), f)


def _khard(x, v):
    return x["S"] < v["attach_min_m"] - EPS or x["W"] is None or x["W"] > v["walk_max_m"] + EPS


def kitchen_link_hard(ug, v):
    """Unlinked kitchens of a unit with no dining room sharing less than v["attach_min_m"] of wall with a living
    room, or with no walk of v["walk_max_m"] or less to one."""
    kl = kitchen_link(ug, v)
    return None if kl is None else sum(_khard(x, v) for x in kl)


def kitchen_link_soft(ug, v):
    """Unlinked kitchens that kitchen_link_hard does not count."""
    kl = kitchen_link(ug, v)
    return None if kl is None else sum(not _khard(x, v) for x in kl)


def living_far(ug, v):
    """1 when the walk from the entrance to the living room is longer than v["walk_max_m"]; corner units (facade
    runs of v["corner_run_min_m"] or more in two directions) are exempt."""
    d = entrance_walk(ug, v["open_min_m"])
    if d is None:
        return None
    fc = facade(ug)
    if fc is not None:
        A, B = corner_runs([p for ps in fc for p in ps])
        if A >= v["corner_run_min_m"] - EPS and B >= v["corner_run_min_m"] - EPS:
            return 0
    return int(d > v["walk_max_m"] + EPS)


def _axis_deg(g):
    xs = list(g.exterior.coords)
    k = max(range(len(xs) - 1), key=lambda i: math.dist(xs[i], xs[i + 1]))
    (x0, y0), (x1, y1) = xs[k], xs[k + 1]
    return math.degrees(math.atan2(y1 - y0, x1 - x0)) % 90.0


def opening_width(g, w):
    """Short side of the minimum rotated rectangle of the largest piece left by a square opening of width w, on
    the room turned to its own axis (its longest edge); 0.0 when the whole room is narrower than w."""
    from shapely import affinity
    a = _axis_deg(g)
    r = affinity.rotate(g, -a, origin=g.centroid) if 0.5 < a < 89.5 else g
    rr = (w - W_TOL) / 2
    op = r.buffer(-rr, join_style="mitre", mitre_limit=MITRE_LIMIT)
    if op.is_empty:
        return 0.0
    ps = polys(op.buffer(rr, join_style="mitre", mitre_limit=MITRE_LIMIT).intersection(r))
    return mrr(max(ps, key=lambda p: p.area))[0] if ps else 0.0


def bedroom_opening(ug, v):
    """Bedrooms whose usable width (opening_width at v["opening_m"]) is below v["width_min_m"]."""
    bi = ug.idx("bedroom")
    if not bi:
        return None
    return sum(1 for i in bi if opening_width(ug.geoms[i], v["opening_m"]) < v["width_min_m"] - EPS)


def balcony_kitchen(ug, v):
    """1 when the balconies together are larger than v["ratio_max"] times the kitchens together."""
    ka = sum(ug.area(i) for i in ug.idx("kitchen"))
    ba = sum(ug.area(i) for i in ug.idx("balcony"))
    if ka <= 0 or ba <= 0:
        return None
    return int(ba / ka > v["ratio_max"] + EPS)


NOTRANSIT = ("balcony",)   # agent judgment: a walk inside the unit does not cross a balcony


def _reach(ug, starts, banned, om):
    """Rooms reachable from the start rooms over connections, never entering a banned room or a balcony."""
    seen = {s for s in starts if s not in banned}
    st = list(seen)
    while st:
        i = st.pop()
        if ug.types[i] in NOTRANSIT:
            continue
        for j in range(len(ug.types)):
            if j != i and j not in seen and j not in banned and ug.conn(i, j, om):
                seen.add(j)
                st.append(j)
    return seen


def living_access(ug, v):
    """1 when every route from the entrance to the living room crosses a dining room. A living room the
    entrance door opens into, one joined to a corridor, or one whose open space (a dining room or kitchen
    open to it by v["open_min_m"]) the entrance door opens into is reached directly; a living room the
    entrance cannot reach at all is left to the circulation rules. None without a living room."""
    liv, din, kit, cor = ug.idx("living"), ug.idx("dining"), ug.idx("kitchen"), ug.idx("corridor")
    if not liv:
        return None
    if not din:
        return 0
    om = v["open_min_m"]
    osp = set(liv) | {i for i in din + kit if any(ug.openl(i, j) >= om - 1e-9 for j in liv)}
    if any(ug.ent_touch[i] for i in osp) or any(ug.conn(j, c, om) for j in liv for c in cor):
        return 0
    starts = [i for i in range(len(ug.types)) if ug.ent_touch[i]]
    r_all, r_nod = _reach(ug, starts, set(), om), _reach(ug, starts, set(din), om)
    return int(any(j in r_all for j in liv) and not any(j in r_nod for j in liv))


def balcony_access(ug, v):
    """1 when the kitchen is the only kind of room with a door or opening (v["open_min_m"]) to the unit's
    balconies. None without a balcony."""
    bal = ug.idx("balcony")
    if not bal:
        return None
    om = v["open_min_m"]
    reach = {ug.types[i] for b in bal for i in range(len(ug.types))
             if i != b and ug.types[i] != "balcony" and ug.conn(i, b, om)}
    return int(reach == {"kitchen"})


def kitchen_size(ug, v):
    """1 when the largest kitchen is more than v["ratio_max"] times the area of the largest living room.
    None without both."""
    kit, liv = ug.idx("kitchen"), ug.idx("living")
    if not kit or not liv:
        return None
    return int(max(ug.area(i) for i in kit) > v["ratio_max"] * max(ug.area(i) for i in liv) + EPS)


def living_size(ug, v):
    """1 when the largest living room is less than v["ratio_min"] times the area of the largest bedroom.
    None without both."""
    liv, bed = ug.idx("living"), ug.idx("bedroom")
    if not liv or not bed:
        return None
    return int(max(ug.area(i) for i in liv) < v["ratio_min"] * max(ug.area(i) for i in bed) - EPS)


def living_corner(ug, v, G):
    """1 when the unit holds an exposed corner of the building (the grader's reading, grade.corners_c,
    with a balcony merged into the living room that reaches it; corners within grade.CORNER_OBLIQUE of 90
    degrees) and no living room holds one. None for a unit with no such corner or no living room."""
    if ug.outline is None or not ug.idx("living"):
        return None
    _ok, cs, rs, _merged = G.corners_c(list(zip(ug.types, ug.geoms)), ug.outline)
    q = [c for c in cs if abs(c[4] - 90) <= G.CORNER_OBLIQUE]
    if not q:
        return None
    return int(not any(rs[c[2]][0] == "living" for c in q))


def entrance_view(ug, v, G):
    """Bathroom doors whose centre lies straight ahead of the entrance door, inside a strip exactly as wide as
    the entrance door, at any depth, with the line between the two door centres inside the unit's rooms and
    door leaves to within grade.FACE_SIGHT_GAP (the frame of grade.bathroom_facing). None without a single
    entrance door or a bathroom door."""
    ent = ug.u["ent"]
    bath = [ug.geoms[i] for i in ug.idx("bathroom")]
    if len(ent) != 1 or not bath:
        return None
    bds = [g for k, g, _w, db in ug.dbuf if k == "room" and any(db.intersects(b) for b in bath)]
    if not bds:
        return None
    U = unary_union(ug.geoms)
    free = U.union(unary_union([db for _k, _g, _w, db in ug.dbuf])) if ug.dbuf else U
    c, u, n, w, dd = G._mrr_frame(ent[0])
    k = dd / 2 + 0.2
    pa = shapely.Point(c[0] + n[0] * k, c[1] + n[1] * k)
    pb = shapely.Point(c[0] - n[0] * k, c[1] - n[1] * k)
    if U.distance(pb) < U.distance(pa):
        n = (-n[0], -n[1])
    out = 0
    for bd in bds:
        bc = G._mrr_frame(bd)[0]
        dx, dy = bc[0] - c[0], bc[1] - c[1]
        if dx * n[0] + dy * n[1] <= 0 or abs(dx * u[0] + dy * u[1]) > w / 2:
            continue
        out += LineString([c, bc]).difference(free).length <= G.FACE_SIGHT_GAP
    return out


# ------------------------------------------------------------------ the corridor's far end (V2-ARCH-CORRIDOR-END)
#
# The reading parameters of the end edge are clause T-ARCH-CORRIDOR-END (agent judgment, kept as they were in
# the corridor end count on the first author's ratings of 2026-11-30).
END_SHARE = 0.5      # an end lies on the unit boundary when at least this share of its end edge does
END_SLAB = 0.15      # m, the end edge: the corridor boundary within this of the line end, back along the line
END_ANGLE_DEG = 45.0  # deg, an end edge piece runs within this of square to the line
END_BACK = 0.6       # m, the end direction is read over this last stretch of the centre line
END_SAMPLE = 0.05    # m, sample pitch of the end edge
END_MARGIN = 0.2     # m, the end slab reaches this beyond the corridor's half width on either side
END_AHEAD = 0.05     # no clause: numeric tolerance; the end slab reaches this past the line end, which the centre line already extends to the boundary
RAY_START = 0.01     # no clause: numeric tolerance; a probe starts this beyond the end edge, clear of the corridor's own boundary


def _line_graph(P, E):
    """(sparse distance matrix, neighbour sets) of a centre line of grade.hall_centreline."""
    from scipy.sparse import coo_matrix
    n = len(P)
    a = [e[0] for e in E] + [e[1] for e in E]
    b = [e[1] for e in E] + [e[0] for e in E]
    nb = {}
    for x, y, _w in E:
        if x != y:
            nb.setdefault(x, set()).add(y)
            nb.setdefault(y, set()).add(x)
    return coo_matrix(([e[2] for e in E] * 2, (a, b)), shape=(n, n)).tocsr(), nb


def _end_edge(ug, part, P, pred, leaf, mem):
    """(length, length on the unit boundary) of the corridor's end edge at the line end leaf, or None when the
    end has no direction. The end direction runs from the point END_BACK back along pred to the leaf; the end
    edge is the corridor boundary within END_SLAB of the leaf and within END_ANGLE_DEG of square to it; a sample
    of it lies on the unit boundary when no room of the unit other than the corridor system's own lies within
    FAC_D (the grader's wall band) beyond it."""
    import numpy as np
    x, acc = leaf, 0.0
    while acc < END_BACK:
        y = pred[x]
        if y < 0:
            break
        acc += math.dist(P[x], P[y])
        x = y
    q, pb = np.array(P[leaf], float), np.array(P[x], float)
    d = q - pb
    if np.linalg.norm(d) < 1e-6:
        return None
    d = d / np.linalg.norm(d)
    nrm = np.array([-d[1], d[0]])
    lat = part.exterior.distance(shapely.Point(pb)) + END_MARGIN
    slab = Polygon([tuple(c) for c in (q - END_SLAB * d - lat * nrm, q + END_AHEAD * d - lat * nrm,
                                       q + END_AHEAD * d + lat * nrm, q - END_SLAB * d + lat * nrm)])
    cmax = math.cos(math.radians(END_ANGLE_DEG))
    rooms = [g for k, g in enumerate(ug.geoms) if k not in mem]
    tot = room = 0.0
    for ln in lines(part.boundary.intersection(slab)):
        cs = [np.array(c) for c in ln.coords]
        for s0, s1 in zip(cs, cs[1:]):
            L = float(np.linalg.norm(s1 - s0))
            if L < 1e-6 or abs(float((s1 - s0) @ d)) / L > cmax:
                continue
            n = max(1, int(round(L / END_SAMPLE)))
            for k in range(n):
                p = s0 + (s1 - s0) * ((k + 0.5) / n)
                ray = LineString([tuple(p + RAY_START * d), tuple(p + FAC_D * d)])
                tot += L / n
                room += L / n if any(ray.intersects(g) for g in rooms) else 0.0
    return tot, max(0.0, tot - room)


def corridor_end(ug, v, G):
    """1 when the unit's corridor ends at the unit boundary: the corridor system (the corridor rooms closer than
    OPEN, as grade.hall_waste unites them) with the longest end-to-end path on its centre line (grade.
    hall_centreline), when that path is v["length_min_m"] or more, has at its line end farthest by path from
    the entrance door an end edge whose share on the unit boundary is END_SHARE or more and whose length on it
    is v["end_contact_min_m"] or more. A ring with no line end is not flagged. None without a corridor or a
    single entrance door."""
    import numpy as np
    from scipy.sparse.csgraph import dijkstra
    cor = ug.idx("corridor")
    if not cor or len(ug.u["ent"]) != 1:
        return None
    un = unary_union([ug.geoms[i].buffer(OPEN / 2, join_style="mitre") for i in cor]).buffer(
        -OPEN / 2, join_style="mitre")
    best = None
    for part in polys(un):
        P, E = G.hall_centreline(part)
        P = np.asarray(P, float)
        if len(P) < 2 or not E:
            continue
        M, nb = _line_graph(P, E)
        leaves = sorted(i for i, s in nb.items() if len(s) == 1)
        if len(leaves) < 2:
            continue
        D = dijkstra(M, indices=leaves)
        far = [D[x, lj] for x, li in enumerate(leaves) for lj in leaves if lj != li and np.isfinite(D[x, lj])]
        if not far:
            continue
        m1 = round(float(max(far)), 2)
        if best is None or m1 > best[0]:
            best = (m1, part, P, M, leaves)
    if best is None or best[0] < v["length_min_m"] - EPS:
        return 0
    m1, part, P, M, leaves = best
    mem = {i for i in cor if ug.geoms[i].representative_point().within(part)
           or ug.geoms[i].intersection(part).area > 0.5 * ug.geoms[i].area}
    e = ug.u["ent"][0].centroid
    De, pe = dijkstra(M, indices=int(np.argmin(((P - np.array([e.x, e.y])) ** 2).sum(1))), return_predecessors=True)
    end = _end_edge(ug, part, P, pe, max(leaves, key=lambda i: (De[i], -i)), mem)
    if end is None or end[0] <= 0:
        return 0
    tot, bound = end
    return int(round(bound / tot, 3) >= END_SHARE and round(bound, 2) >= v["end_contact_min_m"] - EPS)


RULES = {"narrow_piece": narrow_piece, "living_proportion": living_proportion,
         "bathroom_proportion": bathroom_proportion, "kitchen_proportion": kitchen_proportion,
         "corridor_facade_contact": corridor_facade_contact, "boxy_corridor": boxy_corridor,
         "bathrooms_side_by_side": bathrooms_side_by_side, "corridor_waste": corridor_waste,
         "storeroom_unusable": storeroom_unusable, "kitchen_link_hard": kitchen_link_hard,
         "kitchen_link_soft": kitchen_link_soft, "living_far": living_far, "bedroom_opening": bedroom_opening,
         "balcony_kitchen": balcony_kitchen, "living_access": living_access, "balcony_access": balcony_access,
         "kitchen_size": kitchen_size, "living_size": living_size, "living_corner": living_corner,
         "entrance_view": entrance_view, "corridor_end": corridor_end}
