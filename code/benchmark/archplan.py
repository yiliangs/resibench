"""Plan-level measures of the architects' rules (tier 4 of benchmark/clauses.toml), on archgeo.UnitGeo.

Each rule is one function rule(ug, v) -> int | None: the number of breaks (0: the unit meets the rule) or
None where the rule does not apply. v holds the values of the rule's clause: a key ending in _m is a length
in metres, _m2 an area in square metres, a key with no unit suffix a ratio or share. v["open_min_m"] is the
connection definition (a door, or an open boundary of that length or more; None reads any contact, corner
included); the grader passes its own connection value. The module constants below are geometric
tolerances of the reading, not rule limits; each carries its basis. Intermediates shared by several rules
are kept in ug.cache.

Import: benchmark/ on sys.path, then `import archplan` (it imports archgeo the same way).
"""
from __future__ import annotations

from shapely.geometry import Polygon
from shapely.ops import unary_union

from archgeo import OPEN, polys

MITRE = "mitre"
ISLAND_CLOSE = 0.25  # m, closes the wall gaps between corridor rooms before holes are read (agent judgment: half of one 0.45 m wall cap plus margin)
WALLBUF = 0.50       # m, a room shares a boundary with another across a wall of up to this (agent judgment: the 0.45 m wall cap plus margin)
LEG_REACH = 1.0      # m, the corridor area within this of the hull of its links serves them (agent judgment: one door leaf of reach)
WIN_TOL = 0.50       # no clause: facade reading tolerance; m, exterior wall allowance of a facade reading: grade.WIN_TOL
ENT_TOUCH = 0.05     # no clause: contact tolerance; m, the entrance door touches a room within this: grade.TOUCH
EPS_A = 1e-6         # no clause: float noise; m2, area comparisons ignore differences below this (float noise of polygon areas)
EPS = 1e-9           # no clause: float noise; length comparisons at a limit count as meeting it (float noise)


def _conn(ug, i, j, v):
    return ug.conn(i, j, v["open_min_m"])


# ------------------------------------------------------------------ dining room

def dining_private(ug, v):
    """No bedroom or bathroom connects to a dining room (FINAL-3 'S3 dining 0.80'). Breaks: connected
    (private room, dining room) pairs; None without a dining room."""
    din = ug.idx("dining")
    if not din:
        return None
    priv = ug.idx("bedroom", "bathroom")
    return sum(1 for p in priv for q in din if _conn(ug, p, q, v))


DINING_ONLY_BAN = ("bedroom", "bathroom", "storeroom", "balcony", "dining")  # the rule's own room list (rules-v2 cell dining.only)


def dining_only(ug, v):
    """A dining room connects only to a living room, a kitchen or a corridor (FINAL-3 'dining.only').
    Breaks: connected (dining, banned) room pairs; None when the unit has no dining room or no room of a
    banned type (a second dining room for the dining-dining case)."""
    din = ug.idx("dining")
    if not din:
        return None
    n = 0
    app = False
    for b in DINING_ONLY_BAN:
        bi = ug.idx(b)
        if len(bi) < (2 if b == "dining" else 1):
            continue
        app = True
        n += sum(1 for p in din for q in bi if p != q and (b != "dining" or p < q) and _conn(ug, p, q, v))
    return n if app else None


# ------------------------------------------------------------------ corridor groups and links

def corridor_groups(ug):
    """Corridor rooms closer than OPEN merged into groups: [[room index]] (cached)."""
    if "cgroups" not in ug.cache:
        ci = ug.idx("corridor")
        groups = []
        if ci:
            m = unary_union([ug.geoms[i].buffer(OPEN / 2, join_style=MITRE) for i in ci])
            for c in (list(m.geoms) if hasattr(m, "geoms") else [m]):
                mem = [i for i in ci if c.intersects(ug.geoms[i])]
                if mem:
                    groups.append(mem)
        ug.cache["cgroups"] = groups
    return ug.cache["cgroups"]


def _links(ug, mem, v):
    """Rooms connected to a corridor group, and whether the entrance door touches the group."""
    key = ("clinks", tuple(mem), v["open_min_m"])
    if key not in ug.cache:
        rooms = [j for j in range(len(ug.types)) if j not in mem and any(_conn(ug, i, j, v) for i in mem)]
        ug.cache[key] = (rooms, any(ug.ent_touch[i] for i in mem))
    return ug.cache[key]


def corridor_island(ug, v):
    """No room is ringed by corridor (FINAL-3 'S4 island'). Breaks: rooms inside a hole of the closed
    corridor union; None without a corridor."""
    ci = ug.idx("corridor")
    if not ci:
        return None
    un = unary_union([ug.geoms[i] for i in ci])
    closed = un.buffer(ISLAND_CLOSE, join_style=MITRE).buffer(-ISLAND_CLOSE, join_style=MITRE)
    pts = [(i, ug.geoms[i].representative_point()) for i in range(len(ug.types)) if i not in ci]
    inside = set()
    for p in polys(closed):
        for ring in p.interiors:
            h = Polygon(ring)
            inside |= {i for i, pt in pts if h.contains(pt)}
    return len(inside)


def _public_reach(ug, removed, v):
    pas = ("corridor", "living", "dining")
    n = len(ug.types)
    reach = {i for i in range(n) if i not in removed and ug.ent_touch[i]}
    front = [i for i in reach if ug.types[i] in pas]
    seen = set(front)
    while front:
        i = front.pop()
        for j in range(n):
            if j in removed or j == i or not _conn(ug, i, j, v):
                continue
            reach.add(j)
            if ug.types[j] in pas and j not in seen:
                seen.add(j)
                front.append(j)
    return reach


def _shared(a, b):
    return max(0.0, a.boundary.intersection(b.buffer(WALLBUF)).length - 2 * WALLBUF)


def unneeded_corridor(ug, v):
    """No second corridor the unit does not need (FINAL-3 'D1a 0.80'): with two or more corridor groups,
    a group is unneeded when, with it removed, the entrance is still reached and every room it links is
    either still reached through public rooms or shares at least v["redoor_m"] of boundary (across a wall)
    with another reachable corridor group. Breaks: unneeded groups; None without a corridor."""
    gs = corridor_groups(ug)
    if not gs:
        return None
    if len(gs) < 2:
        return 0
    ugs = [unary_union([ug.geoms[i] for i in m]) for m in gs]
    n = 0
    for k, mem in enumerate(gs):
        A = set(mem)
        linked, entA = _links(ug, mem, v)
        if entA and not any(ug.ent_touch[j] for j in range(len(ug.types)) if j not in A):
            continue
        reach = _public_reach(ug, A, v)
        targets = [ugs[b] for b in range(len(gs)) if b != k and any(i in reach for i in gs[b])]
        ok = True
        for j in linked:
            if j in reach:
                continue
            best = max((_shared(ug.geoms[j], g) for g in targets if not g.equals(ug.geoms[j])), default=0.0)
            if best < v["redoor_m"] - EPS:
                ok = False
                break
        n += ok
    return n


def leg_areas(ug, v):
    """[(leg area, group area)] per corridor group: the group's area farther than LEG_REACH from the hull
    of its links (doors, open boundaries, entrance door) (cached)."""
    key = ("legs", v["open_min_m"])
    if key in ug.cache:
        return ug.cache[key]
    om = v["open_min_m"]
    out = []
    for mem in corridor_groups(ug):
        corr = unary_union([ug.geoms[i] for i in mem])
        rooms, _ent = _links(ug, mem, v)
        geo = []
        for j in rooms:
            b = ug.geoms[j]
            for i in mem:
                for _k, g, _w, db in ug.dbuf:
                    if db.intersects(ug.geoms[i]) and db.intersects(b):
                        geo.append(g)
                if om is not None and ug.openl(i, j) >= om - EPS:
                    geo.append(ug.geoms[i].boundary.intersection(b.buffer(OPEN)))
        for e, eb in zip(ug.u["ent"], ug.entbuf):
            if eb.intersects(corr):
                geo.append(e)
        if geo:
            hull = unary_union(geo).convex_hull.intersection(corr.buffer(OPEN, join_style=MITRE))
            rest = corr.difference(hull.buffer(LEG_REACH))
        else:
            rest = corr
        out.append((rest.area, corr.area))
    ug.cache[key] = out
    return out


def corridor_leg(ug, v):
    """No corridor leg of v["leg_m2"] or more beyond its links (FINAL-3 'leg 1.5'). Breaks: groups with
    such a leg; None without a corridor."""
    legs = leg_areas(ug, v)
    if not legs:
        return None
    return sum(1 for r, _c in legs if r >= v["leg_m2"] - EPS)


# ------------------------------------------------------------------ living room

def _pinched(g, r, amin):
    parts = [p for p in polys(g.buffer(-r)) if p.area > 0]
    if len(parts) < 2:
        return False
    return sum(1 for p in parts if p.buffer(r).intersection(g).area >= amin) >= 2


def living_pinch(ug, v):
    """No living room is pinched (FINAL-3 'S5 pinch 2.13'): eroded by half of v["width_m"], it falls into
    two or more parts that grow back to v["part_m2"] or more. Breaks: pinched living rooms; None without
    a living room."""
    li = ug.idx("living")
    if not li:
        return None
    return sum(1 for i in li if _pinched(ug.geoms[i], v["width_m"] / 2, v["part_m2"]))


def living_fill(ug, v):
    """Every living room fills at least v["fill_min"] of its minimum rotated rectangle (FINAL-3 'fill <
    0.75'). Breaks: living rooms below; None without a living room of positive rectangle area."""
    fs = [g.area / g.minimum_rotated_rectangle.area for t, g in ug.rooms
          if t == "living" and g.minimum_rotated_rectangle.area > 0]
    if not fs:
        return None
    return sum(1 for f in fs if f < v["fill_min"])


# ------------------------------------------------------------------ area order

def _area_parts(ug):
    """(a) a room larger than the largest living room, (b) a bathroom not smaller than the smallest
    bedroom, (c) a storeroom larger than the smallest bathroom: each True / False / None."""
    A = [ug.area(i) for i in range(len(ug.types))]
    liv, bath, bed, sto = ug.idx("living"), ug.idx("bathroom"), ug.idx("bedroom"), ug.idx("storeroom")
    nb = [i for i, t in enumerate(ug.types) if t != "balcony"]
    a = b = c = None
    if liv and len(nb) > 1:
        top = max(liv, key=lambda i: A[i])
        a = any(A[i] > A[top] + EPS_A for i in nb if i != top)
    if bath and bed:
        mb = min(A[i] for i in bed)
        b = any(A[i] >= mb - EPS_A for i in bath)
    if sto and bath:
        mba = min(A[i] for i in bath)
        c = any(A[i] > mba + EPS_A for i in sto)
    return a, b, c


def area_order(ug, v):
    """Area order (FINAL-3 'area order'): one break when all three parts of the area order are broken
    (living room largest, bathroom below the smallest bedroom, storeroom not over the smallest bathroom),
    one when the corridors together are larger than the largest living room plus every dining room.
    None when neither reading applies."""
    p = _area_parts(ug)
    s6 = None if any(x is None for x in p) else all(p)
    A = [ug.area(i) for i in range(len(ug.types))]
    liv = ug.idx("living")
    nb = [i for i, t in enumerate(ug.types) if t != "balcony"]
    oc = None
    if liv and len(nb) >= 2:
        base = max(A[i] for i in liv) + sum(A[i] for i in ug.idx("dining"))
        oc = sum(A[i] for i in ug.idx("corridor")) > base + EPS_A
    if s6 is None and oc is None:
        return None
    return int(bool(s6)) + int(bool(oc))


# ------------------------------------------------------------------ facade and entrance

def facade_ring(ug, i):
    """Length of the floor outline's exterior ring within WIN_TOL of room i (cached); None without an outline."""
    if ug.outline is None:
        return None
    fr = ug.cache.setdefault("fring", {})
    if i not in fr:
        zone = ug.geoms[i].buffer(WIN_TOL, join_style=MITRE)
        fr[i] = ug.outline.exterior.intersection(zone).length
    return fr[i]


def bathroom_facade(ug, v):
    """A bathroom takes facade only when the living room and every bedroom have it (FINAL-3
    'facade.bathroom'): breaks are bathrooms with v["facade_min_m"] or more of outline while a bedroom or
    living room has less. None without a bathroom or an outline."""
    bi = ug.idx("bathroom")
    if not bi or ug.outline is None:
        return None
    lim = v["facade_min_m"] - EPS
    if not any(facade_ring(ug, i) < lim for i in ug.idx("living", "bedroom")):
        return 0
    return sum(1 for i in bi if facade_ring(ug, i) >= lim)


def entrance_dining(ug, v):
    """The entrance door does not open into a dining room (FINAL-3 'entrance.opens_into', stored reading):
    the entrance room is the room the door touches, a corridor first, then a living room, then another
    public room, then the first. Breaks: 1 when that room is a dining room; None unless the unit has one
    entrance door touching a room."""
    if len(ug.u["ent"]) != 1:
        return None
    eb = ug.u["ent"][0].buffer(ENT_TOUCH)
    at = [i for i, g in enumerate(ug.geoms) if eb.intersects(g)]
    if not at:
        return None
    pub = ("corridor", "living", "dining")
    entry = next((i for t in ("corridor", "living") for i in at if ug.types[i] == t),
                 next((i for i in at if ug.types[i] in pub), at[0]))
    return int(ug.types[entry] == "dining")


# ------------------------------------------------------------------ room counts

def _one(ug, t):
    return max(0, len(ug.idx(t)) - 1)


def one_kitchen(ug, v):
    """A unit has only one kitchen (FINAL-3 'unit.one_kitchen'). Breaks: kitchens beyond the first."""
    return _one(ug, "kitchen")


def one_living(ug, v):
    """A unit has only one living room (FINAL-3 'unit.one_living'). Breaks: living rooms beyond the first."""
    return _one(ug, "living")


def one_dining(ug, v):
    """A unit has only one dining room (FINAL-3 'unit.one_dining'). Breaks: dining rooms beyond the first."""
    return _one(ug, "dining")


RULES = {
    "S3 dining 0.80": dining_private,
    "S4 island": corridor_island,
    "S5 pinch 2.13": living_pinch,
    "D1a 0.80": unneeded_corridor,
    "fill < 0.75": living_fill,
    "area order": area_order,
    "leg 1.5": corridor_leg,
    "facade.bathroom": bathroom_facade,
    "dining.only": dining_only,
    "entrance.opens_into": entrance_dining,
    "unit.one_kitchen": one_kitchen,
    "unit.one_living": one_living,
    "unit.one_dining": one_dining,
}
"""FINAL-3 rule id -> measure."""
