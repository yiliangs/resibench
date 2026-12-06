"""The table-driven rule sets: clause selection by rule set, the registries of generic room, unit and
link tests, the cell evaluators, the verdicts of a table rule set, the totality of its tables and its
prompt section.

A rule set is a name in the `ruleset` list of a clause (RULESETS). Rule set f13 is graded by the
hand-written tiers of grade.py alone and this module never changes it: grade.evaluate calls
`verdicts` only for another rule set, after the f13 tables are made, and reads the floor rules and
the named checks from those tables by check name. A table rule set adds room cells (table 1), link
cells (table 2) and unit cells and named checks (table 3).

No room type is named in this module: a test reads the room types its clause names (the cell's
room, its `types`, or the role fields a test declares). grade.py passes itself as G, so the module
needs no import of the grader and holds no threshold of its own.

A connection in a table rule set is a door, or open boundary of at least G.CONNECT_OPEN (clause
T-CONNECT): `units_of` drops the other edges of grade.typed_room_graph, so two rooms that touch at
a corner or share a wall are not joined. The architects' rules (tier 4) read the same length. f13
keeps its own graph (grade.unit_room_graph).

The measures of the architects' rules live in benchmark/archgeo.py and benchmark/archplan.py
(ARCH_TESTS); this module wraps each as a unit count test.
"""
from __future__ import annotations

import heapq
import math
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLAUSES = HERE / "clauses.toml"

# the rule sets a clause may join: f13 the 31 rules of freeze 13, v2 the table rule set, v2-example
# the example cells of the test suite (agent judgment, 2026-11-26: f13 stays the default until a
# freeze names another, so that every existing caller keeps its behaviour)
RULESETS = ("f13", "v2", "v2-example")
ATTRIBUTES = ("size", "width", "proportion", "shape", "facade")
ATTRIBUTE_LABELS = {"size": "Size", "width": "Width", "proportion": "Proportion", "shape": "Shape",
                    "facade": "Daylight and facade"}
LINK_VALUES = ("required", "allowed", "own", "forbidden")
LINK_LETTERS = {"required": "R", "allowed": "A", "own": "O", "forbidden": "F"}
STATEMENT_TYPES = ("rule", "preference")
APPLIES = ("every", "largest", "others", "any_one")
ENCLOSURES = ("enclosed", "open")
CONDITION_KEYS = {"room", "count_min", "count_max", "zimmer_min", "zimmer_max"}
TIERS = (1, 2, 3, 4)   # the four verdicts of clause:C-THREE-VERDICTS
TIER_NAMES = {1: "law", 2: "practice", 3: "standard", 4: "architects"}
ENTRANCE = "entrance"
ANY = "*"          # the room pair of the link cell that states every connection no other cell states
# the tier of a named check of grade.py in a table rule set is its clause kind's tier
KIND_TIER = {"code-rule": 1, "practice-rule": 2, "preference-rule": 3}  # no clause: tier numbers name the verdicts of clause:C-THREE-VERDICTS
CELL_KINDS = ("room-cell", "link-cell", "unit-cell")
NAMED_KINDS = tuple(KIND_TIER)


# ---------------------------------------------------------------- the plan, unit by unit

@dataclass
class Unit:
    index: int
    rooms: list           # [(type, geometry)]
    doors: list           # every door geometry of the floor
    entrances: list       # the unit's entrance door geometries
    edges: dict           # the connections: grade.typed_room_graph edges with a door or CONNECT_OPEN open
    facade: list          # grade.facade_of
    items: list = field(default_factory=list)    # (geometry, clear width m, kind) of every door of the floor
    entry: int | None = None                     # the room the one entrance door opens into
    floor: dict = field(default_factory=dict)    # {"sub", "F"}, shared by the units of the floor
    cache: dict = field(default_factory=dict)

    @property
    def types(self):
        return [t for t, _ in self.rooms]

    @property
    def nbr(self):
        if "nbr" not in self.cache:
            m = {k: {} for k in range(len(self.rooms))}
            for (a, b), e in self.edges.items():
                m[a][b] = e
                m[b][a] = e
            self.cache["nbr"] = m
        return self.cache["nbr"]


def open_len(G, e):
    """The open boundary of an edge less the OPEN reach of the buffer at both of its ends (a corner
    contact measures about 2 OPEN in grade.typed_room_graph)."""
    return max(0.0, e["open"] - 2 * G.OPEN)


def connected(G, e):
    return e["door"] or open_len(G, e) >= G.CONNECT_OPEN - 1e-9


def units_of(G, sub, F):
    emap, _ = G.entrance_map(sub)
    doors = [d["_g"] for d in sub["doors"]]
    items = [(d["_g"], G.clear(d), d.get("kind")) for d in sub["doors"]]
    lines = G.facade_of(sub, F)
    floor = {"sub": sub, "F": F}
    out = []
    for u in sub["units"]:
        rooms = [(r["type"], r["_g"]) for r in u["rooms"]]
        ents = [d["_g"] for d in emap.get(u["unit_index"], [])]
        edges = {k: e for k, e in G.typed_room_graph([g for _, g in rooms], doors).items() if connected(G, e)}
        entry = G.circ_graph(rooms, doors, ents[0])[3] if len(ents) == 1 and rooms else None
        out.append(Unit(u["unit_index"], rooms, doors, ents, edges, lines, items, entry, floor))
    return out


def _unit_doors(G, u, k=None):
    """(geometry, clear width, kind) of each door that touches a room of the unit (room k alone when
    given), as unit_room_graph reads a door."""
    gs = [u.rooms[k][1]] if k is not None else [g for _, g in u.rooms]
    out = []
    for d in u.items:
        db = d[0].buffer(G.ep.DOOR_BUF)
        if any(db.intersects(g) for g in gs):
            out.append(d)
    return out


def _reach(u, start, removed=()):
    """The rooms reached from room start over the connections, never entering a removed room."""
    if start is None or start in removed:
        return set()
    seen, todo = {start}, [start]
    while todo:
        a = todo.pop()
        for b in u.nbr[a]:
            if b not in seen and b not in removed:
                seen.add(b)
                todo.append(b)
    return seen


def _name(u, k):
    t = u.types[k]
    return f"{t} {u.types[:k].count(t) + 1}"


# ---------------------------------------------------------------- room and unit tests

@dataclass(frozen=True)
class Test:
    """A generic test: the value names it reads, the field names it reads besides values (each a room
    type or a list of room types), the value it compares with (limit; None for a count test, whose
    measure is the number of breaks and passes at 0), the sense (">=" passes at or above the limit,
    "<=" at or below), how its measure prints, and its scope: "room" (measured on each room the cell
    selects), "unit" (once per unit) or "floor" (once per floor). measure(G, unit, g, values, clause)
    is the measured value, or None where the test does not apply."""
    values: tuple
    limit: str | None
    sense: str
    what: str
    unit: str
    measure: object
    fields: tuple = ()
    length: bool = False      # compared with the width tolerance G.W_TOL, as every width rule is
    scope: str = "room"


def _short_long(G, g):
    return G.mrr_sides(g)


def _disc_share(g, d):
    """The share of the room's area that a disc of diameter d moving inside it covers."""
    if g.area <= 0:
        return 0.0
    opened = g.buffer(-d / 2).buffer(d / 2)
    return opened.intersection(g).area / g.area


def _grid_max(G, ok, top):
    """The largest w on the G.W_STEP grid, up to top, for which ok(w) holds; 0.0 when none does.
    The search of grade.route_width, on a bound read from the room."""
    hi = max(1, int(math.ceil(top / G.W_STEP)))
    if not ok(G.W_STEP):
        return 0.0
    lo = 1
    if ok(hi * G.W_STEP):
        return round(hi * G.W_STEP, 2)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid * G.W_STEP):
            lo = mid
        else:
            hi = mid
    return round(lo * G.W_STEP, 2)


def _index(u, g):
    return next(i for i, (_, h) in enumerate(u.rooms) if h is g)


def _max_area_ratio(G, u, g, v, c, pick=max):
    others = [h.area for t, h in u.rooms if t == c["other"] and h is not g]
    if not others or pick(others) <= 0:
        return None
    return g.area / pick(others)


def _min_dimension(G, u, g, v, c):
    short = _short_long(G, g)[0]
    return _grid_max(G, lambda w: _disc_share(g, w - G.W_TOL) >= v["share_min"], short)


def _portals(G, u, k):
    """The doors and open connections of room k of the unit: each door that touches it (buffered by
    the grader's door buffer, as unit_room_graph reads a door) and each stretch of its boundary
    open to another room of the unit."""
    g = u.rooms[k][1]
    out = [d for d in u.doors if d.buffer(G.ep.DOOR_BUF).intersects(g)]
    for b, e in u.nbr[k].items():
        if e["open"] > 0:
            out.append(g.boundary.intersection(u.rooms[b][1].buffer(G.OPEN)))
    return out


def _corridor_clear_width(G, u, g, v, c):
    """The largest disc diameter (G.W_STEP grid) with one part of the room eroded by its radius
    within reach of every door and open connection of the room: the erosion and reach of rule 9
    (grade.route_width), applied inside one room. None for a room with no door and no opening."""
    ports = _portals(G, u, _index(u, g))
    if not ports:
        return None

    def ok(w):
        r = w / 2 - G.W_TOL / 2
        parts = G.parts(g.buffer(-r, join_style="round")) if r > 0 else G.parts(g)
        reach = r + G.TOUCH
        return any(all(p.distance(q) <= reach for q in ports) for p in parts)
    return _grid_max(G, ok, _short_long(G, g)[0])


def _window_wall(G, u, g, v, c):
    """Rule 13 on one room: the longest of the outline ring within WIN_TOL (mitre) of the room, the
    boundary of the unit's own outdoor rooms within that zone and the room's F5 facade length."""
    zone = g.buffer(G.WIN_TOL, join_style="mitre")
    L = u.floor["F"]["outline"].exterior.intersection(zone).length
    Lb = sum(h.exterior.intersection(zone).length for t, h in u.rooms if t == c["outdoor"])
    return max(L, Lb, G.facade_segments(g, u.facade)[1])


def _glazing(G, u, g, v, c):
    """Rule 21 on one room: the F5 facade length times the glazing height over the floor area."""
    return G.facade_segments(g, u.facade)[1] * v["height_m"] / g.area if g.area > 0 else 0.0


def _daylight_reach(G, u, g, v, c):
    """Rule 22 on one room: the share of the room lit within depth_m of its F5 facade segments."""
    segs, _ = G.facade_segments(g, u.facade)
    return G.reach(g, segs, (v["depth_m"],))[0][v["depth_m"]]


def _joins_other(G, u, g, v, c):
    """A count test: 0 when the room is connected to a room of another type of the unit, else 1."""
    k = _index(u, g)
    return 0 if any(u.types[j] != u.types[k] for j in u.nbr[k]) else 1


def _unit_share(G, u, g, v, c):
    """The area of the unit's rooms of the cell's types over the area of its rooms not of the types
    in net_excludes. None when the unit has no room of the cell's types."""
    mine = [h.area for t, h in u.rooms if t in cell_types(c)]
    net = sum(h.area for t, h in u.rooms if t not in c["net_excludes"])
    return sum(mine) / net if mine and net > 0 else None


def _hall(G, u):
    if "hall" not in u.cache:
        ent = u.entrances[0] if len(u.entrances) == 1 else None
        h = G.hall_safe(u.rooms, u.doors, ent) if ent is not None else None
        u.cache["hall"] = h if h and "error" not in h else None
        if h and "error" in h:
            raise RuntimeError(h["error"])
    return u.cache["hall"]


def _hall_key(key):
    def m(G, u, g, v, c):
        # a room cell (or a unit cell with types) applies where the unit has a room of its types;
        # a unit cell without types applies to every unit (hall_waste is 0 without a corridor)
        ts = c.get("types") or c.get("room")
        if ts is not None and not any(t in _as_list(ts) for t in u.types):
            return None
        h = _hall(G, u)
        return None if h is None or h.get(key) is None else h[key]
    return m


def _turning(G, u, g, v, c):
    """A count test: the doors of the unit (its entrance door and every door between two of its
    rooms) without a clear square of side_m on the side the door is entered from, which is the room
    nearer the entrance room in connections (the entrance room for the entrance door). The square
    is a mitre erosion of that room by half the side; it lies before the door when it comes within
    half the side, and G.TOUCH, of the door. None for a unit with no entrance room."""
    if u.entry is None:
        return None
    depth = {u.entry: 0}
    todo = [u.entry]
    while todo:
        a = todo.pop(0)
        for b in u.nbr[a]:
            if b not in depth:
                depth[b] = depth[a] + 1
                todo.append(b)
    r = v["side_m"] / 2 - G.W_TOL / 2
    eroded = {}
    bad = 0
    pairs = [(u.entrances[0], u.entry)]
    for d, _, kind in _unit_doors(G, u):
        if kind == "entrance":
            continue
        db = d.buffer(G.ep.DOOR_BUF)
        hit = [k for k, (_, h) in enumerate(u.rooms) if db.intersects(h)]
        if len(hit) < 2:
            continue
        pairs.append((d, min(hit, key=lambda k: depth.get(k, 1 << 20))))
    for d, k in pairs:
        if k not in eroded:
            eroded[k] = u.rooms[k][1].buffer(-r, join_style="mitre")
        e = eroded[k]
        if e.is_empty or d.distance(e) > r + G.TOUCH + G.ep.DOOR_BUF:
            bad += 1
    return bad


def _outline_fill(G, u, g, v, c):
    """The unit's rooms not of the types in excludes, closed over wall gaps up to G.WALL_MAX, over
    the area of their convex hull."""
    import shapely
    gs = [h for t, h in u.rooms if t not in c["excludes"]]
    if not gs:
        return None
    d = G.WALL_MAX / 2 + G.W_TOL
    shape = shapely.union_all([h.buffer(d, join_style="mitre") for h in gs]).buffer(-d, join_style="mitre")
    hull = shape.convex_hull.area
    return shape.area / hull if hull > 0 else None


def _alignment(G, u, g, v, c):
    """Rule 17's edge alignment share of the floor (grade.alignment, share within ALIGN_NEAR)."""
    sub, F = u.floor["sub"], u.floor["F"]
    if "align" not in u.floor:
        al = G.alignment([r["_g"] for x in sub["units"] for r in x["rooms"]], G.dominant_dirs(F["outline"]))
        u.floor["align"] = al["share_within_2"]
    return u.floor["align"]


def _arch_module(name):
    """benchmark/<name>.py (archgeo, archplan, archshape: the measures of the architects' rules; unitscore: the
    architects' unit score), loaded by path
    once under its own name, as grade.py loads this module."""
    import importlib.util
    import sys
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def _arch(module, fn, grader=False):
    """A count test of the architects' rules (tier 4): the measure fn of benchmark/<module>.py on the
    unit's archgeo view, with the clause values and the one connection length of clause:T-CONNECT
    (and the grader, for a measure that reads grade.py's own geometry)."""
    def measure(G, u, g, v, c):
        geo = _arch_module("archgeo")
        f = getattr(_arch_module(module), fn)
        vv = {**v, "open_min_m": G.CONNECT_OPEN}
        return f(geo.from_unit(G, u), vv, G) if grader else f(geo.from_unit(G, u), vv)
    return measure


def _arch_test(module, fn, values, what, grader=False):
    return Test(values, None, "<=", what, "", _arch(module, fn, grader), scope="unit")


# the architects' rules (tier 4): test name -> (module, the clause value names, what a break is)
ARCH_TESTS = {
    "narrow_piece": ("archgeo", ("width_m", "piece_area_min_m2"), "rooms with a piece narrower than {width_m} m"),
    "living_proportion": ("archgeo", ("ratio_max",), "living rooms longer than {ratio_max} by 1"),
    "bathroom_proportion": ("archgeo", ("ratio_max",), "largest bathroom longer than {ratio_max} by 1"),
    "kitchen_proportion": ("archgeo", ("ratio_max", "attach_share_min", "open_short_min_m"),
                           "kitchens out of proportion"),
    "corridor_facade_contact": ("archgeo", ("contact_min_m",), "corridors on the facade"),
    "boxy_corridor": ("archgeo", ("close_m", "disc_min_m"), "corridors holding a {disc_min_m} m disc"),
    "bathrooms_side_by_side": ("archgeo", ("gap_max_m", "shared_min_m", "door_dist_max_m"),
                               "bathroom pairs side by side"),
    "corridor_waste": ("archgeo", ("share_max",), "corridor share of net area above {share_max}"),
    "storeroom_unusable": ("archgeo", ("disc_min_m", "ratio_max"), "unusable storerooms"),
    "kitchen_link_hard": ("archgeo", ("attach_min_m", "walk_max_m"), "kitchens far from the eat room"),
    "kitchen_link_soft": ("archgeo", ("attach_min_m", "walk_max_m"), "attached kitchens entered from a hall"),
    "living_far": ("archgeo", ("walk_max_m", "corner_run_min_m"), "walk to the living room above {walk_max_m} m"),
    "bedroom_opening": ("archgeo", ("opening_m", "width_min_m"), "bedrooms narrower than {width_min_m} m"),
    "balcony_kitchen": ("archgeo", ("ratio_max",), "balconies above {ratio_max} times the kitchen"),
    "living_access": ("archgeo", (), "living rooms reached only through a dining room"),
    "balcony_access": ("archgeo", (), "balconies reached from the kitchen only"),
    "facade_niche": ("archshape", ("area_min_m2", "depth_share_min", "fill_min"),
                     "rooms with a niche of {area_min_m2} m2 or more at a step of the outline"),
    "room_niche": ("archshape", ("area_min_m2", "depth_share_min", "fill_min"),
                   "rooms with a niche of {area_min_m2} m2 or more behind their own walls"),
    "kitchen_size": ("archgeo", ("ratio_max",), "kitchens above {ratio_max} times the living room"),
    "living_size": ("archgeo", ("ratio_min",), "living rooms below {ratio_min} times the largest bedroom"),
    "living_corner": ("archgeo", (), "corner units whose living room holds no exposed corner"),
    "entrance_view": ("archgeo", (), "bathroom doors in straight view of the entrance door"),
    "corridor_end": ("archgeo", ("length_min_m", "end_contact_min_m"),
                     "corridors of {length_min_m} m or more that end at the unit boundary"),
    "dining_private": ("archplan", (), "bedroom or bathroom connections of a dining room"),
    "dining_only": ("archplan", (), "dining room connections to rooms other than living, kitchen, corridor"),
    "corridor_island": ("archplan", (), "rooms ringed by corridor"),
    "unneeded_corridor": ("archplan", ("redoor_m",), "corridors the unit does not need"),
    "corridor_leg": ("archplan", ("leg_m2",), "corridor legs of {leg_m2} m2 or more"),
    "living_pinch": ("archplan", ("width_m", "part_m2"), "pinched living rooms"),
    "living_fill": ("archplan", ("fill_min",), "living rooms filling less than {fill_min} of their rectangle"),
    "area_order": ("archplan", (), "area order broken"),
    "bathroom_facade": ("archplan", ("facade_min_m",), "bathrooms on the facade before the rooms that need it"),
    "entrance_dining": ("archplan", (), "entrance opening into a dining room"),
    "one_kitchen": ("archplan", (), "kitchens beyond one"),
    "one_living": ("archplan", (), "living rooms beyond one"),
    "one_dining": ("archplan", (), "dining rooms beyond one"),
}
# the architects' tests whose measure also reads grade.py's own geometry (it gets the grader as a third argument)
ARCH_GRADER_TESTS = ("kitchen_proportion", "living_corner", "entrance_view", "corridor_end")


TESTS = {
    "min_area": Test(("area_min_m2",), "area_min_m2", ">=", "area", "m2",
                     lambda G, u, g, v, c: g.area),
    "max_area_ratio": Test(("ratio_max",), "ratio_max", "<=", "area over the largest {other}", "",
                           _max_area_ratio, fields=("other",)),
    "max_area_ratio_smallest": Test(("ratio_max",), "ratio_max", "<=", "area over the smallest {other}", "",
                                    lambda G, u, g, v, c: _max_area_ratio(G, u, g, v, c, min),
                                    fields=("other",)),
    "min_short_side": Test(("short_min_m",), "short_min_m", ">=", "short side", "m",
                           lambda G, u, g, v, c: _short_long(G, g)[0], length=True),
    "min_proportion": Test(("ratio_min",), "ratio_min", ">=", "short over long side", "",
                           lambda G, u, g, v, c: (lambda s: s[0] / s[1] if s[1] > 0 else 0.0)(_short_long(G, g))),
    "min_rect_share": Test(("share_min",), "share_min", ">=", "share of its smallest rectangle", "",
                           lambda G, u, g, v, c: g.area / g.minimum_rotated_rectangle.area
                           if g.minimum_rotated_rectangle.area > 0 else 0.0),
    "min_disc_share": Test(("diameter_m", "share_min"), "share_min", ">=", "share covered by a {diameter_m} m disc",
                           "", lambda G, u, g, v, c: _disc_share(g, v["diameter_m"])),
    "min_dimension_everywhere": Test(("diameter_min_m", "share_min"), "diameter_min_m", ">=",
                                     "largest disc covering {share_min} of it", "m", _min_dimension,
                                     length=True),
    "min_angle": Test(("angle_min_deg",), "angle_min_deg", ">=", "smallest interior angle", "degrees",
                      lambda G, u, g, v, c: G.min_interior_angle(g)),
    "max_facade_len": Test(("facade_max_m",), "facade_max_m", "<=", "facade", "m",
                           lambda G, u, g, v, c: G.facade_segments(g, u.facade)[1], length=True),
    "window_wall": Test(("length_min_m",), "length_min_m", ">=", "exterior wall", "m", _window_wall,
                        fields=("outdoor",)),
    "glazing": Test(("height_m", "ratio_min"), "ratio_min", ">=", "glazing ({height_m} m high) over floor area", "",
                    _glazing),
    "daylight_reach": Test(("depth_m", "share_min"), "share_min", ">=", "share lit within {depth_m} m", "",
                           _daylight_reach),
    "corridor_clear_width": Test(("diameter_m",), "diameter_m", ">=", "clear width between its doors", "m",
                                 _corridor_clear_width, length=True),
    "joins_other": Test((), None, "<=", "connection to a room of another type", "", _joins_other),
    "unit_share": Test(("share_max",), "share_max", "<=", "share of the unit's net area", "", _unit_share,
                       fields=("net_excludes",), scope="unit"),
    "hall_overwidth": Test(("area_max_m2",), "area_max_m2", "<=", "corridor area beyond 0.75 m of its centre line",
                           "m2", _hall_key("hall_overwidth_area"), scope="unit"),
    "hall_ends": Test(("length_max_m",), "length_max_m", "<=", "longest corridor end beyond the second door", "m",
                      _hall_key("hall_end_max"), length=True, scope="unit"),    "turning_square": Test(("side_m",), None, "<=", "doors without a clear {side_m} m square before them", "",
                           _turning, scope="unit"),
    "outline_fill": Test(("share_min",), "share_min", ">=", "share of its convex hull", "", _outline_fill,
                         fields=("excludes",), scope="unit"),
    "alignment": Test(("share_min",), "share_min", ">=", "share of room edges aligned with the outline", "",
                      _alignment, scope="floor"),
    **{name: _arch_test(m, name, vals, what, grader=name in ARCH_GRADER_TESTS)
       for name, (m, vals, what) in ARCH_TESTS.items()},
}


# ---------------------------------------------------------------- link tests (graph tests of table 2)

@dataclass(frozen=True)
class LinkTest:
    """A graph test of one unit: the value names and role fields (room types, or lists of room
    types) its clause gives, and fn(G, unit, values, roles) -> None where it does not apply, else
    (problems, value): problem sentences (none: the unit meets it) and the measured value."""
    values: tuple
    roles: tuple
    fn: object


def _as_list(x):
    return list(x) if isinstance(x, (list, tuple)) else [x]


def _no_room_as_passage(G, u, v, r):
    """No room of a passage type is the only way from the entrance room to another room: removing
    it leaves that room unreached. A room of the bedroom type is excepted in a unit with fewer than
    bedroom_min bedrooms, and a room of an own type joined to that bedroom alone is its own; rooms
    of the ignore types are not counted."""
    if u.entry is None:
        return None
    typ, base = u.types, _reach(u, u.entry)
    beds = typ.count(r["bedroom"])
    probs = []
    for x, t in enumerate(typ):
        if t not in _as_list(r["passage"]) or x not in base:
            continue
        if t == r["bedroom"] and beds < v["bedroom_min"]:
            continue
        left = _reach(u, u.entry, {x})
        cut = []
        for y in sorted(base - left - {x}):
            if typ[y] in _as_list(r["ignore"]):
                continue
            if t == r["bedroom"] and typ[y] in _as_list(r["own"]) and set(u.nbr[y]) <= {x}:
                continue
            cut.append(_name(u, y))
        if cut:
            probs.append(f"unit {u.index}: {_name(u, x)} is the only way to {', '.join(cut)}")
    return probs, len(probs)


def _bedroom_to_wc(G, u, v, r):
    """Every room of the bedroom type reaches a room of a wc type without entering another bedroom."""
    typ = u.types
    beds = [k for k, t in enumerate(typ) if t == r["bedroom"]]
    if not beds:
        return None
    probs = []
    for b in beds:
        others = {k for k in beds if k != b}
        if not any(typ[k] in _as_list(r["wc"]) for k in _reach(u, b, others)):
            probs.append(f"unit {u.index}: {_name(u, b)} reaches no {'/'.join(_as_list(r['wc']))} but through another bedroom")
    return probs, len(probs)


def _every_room(G, u, v, r):
    """Every door that touches a room of the unit is at least door_clear_min_m clear (G.clear, less
    G.W_TOL), and a disc of width_m travels from the entrance door to each door and open connection
    between a room of the through types and a room of another type (not of the ignore types),
    inside the rooms of the through types: route_width's erosion and reach, with the doors between
    two through rooms (and their open connections, which the union closes) as connectors."""
    import shapely
    if len(u.entrances) != 1:
        return None
    probs = []
    narrow = [w for _, w, kind in _unit_doors(G, u) if w < v["door_clear_min_m"] - G.W_TOL]
    if narrow:
        probs.append(f"unit {u.index}: {len(narrow)} door{'s' if len(narrow) != 1 else ''} under "
                     f"{v['door_clear_min_m']:g} m clear ({', '.join(f'{w:.2f}' for w in sorted(narrow))} m)")
    typ = u.types
    thr = [k for k, t in enumerate(typ) if t in _as_list(r["through"])]
    rad = v["width_m"] / 2 - G.W_TOL / 2
    reach = rad + G.TOUCH
    targets = []    # (room index, portal geometry)
    connectors = []
    for d, _, kind in _unit_doors(G, u):
        if kind == "entrance":
            continue
        db = d.buffer(G.ep.DOOR_BUF)
        hit = [k for k, (_, h) in enumerate(u.rooms) if db.intersects(h)]
        if len([k for k in hit if k in thr]) >= 2:
            connectors.append(d)
        elif any(k in thr for k in hit):
            targets += [(k, d) for k in hit if k not in thr and typ[k] not in _as_list(r["ignore"])]
    for k in thr:
        for j, e in u.nbr[k].items():
            if j not in thr and typ[j] not in _as_list(r["ignore"]) and open_len(G, e) >= G.CONNECT_OPEN:
                targets.append((j, u.rooms[j][1].boundary.intersection(u.rooms[k][1].buffer(G.OPEN))))
    if not targets:
        return probs, len(probs)
    seen = set()
    todo = [k for k, _ in targets if k not in seen and not seen.add(k)]
    parts = []
    if thr:
        d = G.OPEN / 2
        C = shapely.union_all([u.rooms[k][1].buffer(d, join_style="mitre") for k in thr]).buffer(-d, join_style="mitre")
        parts = G.parts(C.buffer(-rad, join_style="round"))
    start = u.entrances[0]
    reached = {i for i, p in enumerate(parts) if p.distance(start) <= reach}
    grow = True
    while grow:
        grow = False
        for dg in connectors:
            near = {i for i, p in enumerate(parts) if p.distance(dg) <= reach}
            if near & reached and near - reached:
                reached |= near
                grow = True
    miss = []
    for k in todo:
        ports = [p for j, p in targets if j == k]
        if not any(parts[i].distance(p) <= reach for i in reached for p in ports):
            miss.append(_name(u, k))
    if miss:
        probs.append(f"unit {u.index}: no {v['width_m']:g} m access zone from the entrance to {', '.join(miss)}")
    return probs, len(probs)


def _off_corridor(G, u, v, r):
    """No room of the rooms types is connected to a room of the not_from types."""
    typ = u.types
    mine = [k for k, t in enumerate(typ) if t in _as_list(r["rooms"])]
    if not mine:
        return None
    probs = [f"unit {u.index}: {_name(u, k)} opens off {_name(u, j)}"
             for k in mine for j in sorted(u.nbr[k]) if typ[j] in _as_list(r["not_from"])]
    return probs, len(probs)


def _door_count(G, u, v, r):
    """Measure: the doors (the entrance door among them) that touch a room of the room type."""
    ks = [k for k, t in enumerate(u.types) if t == r["room"]]
    if not ks:
        return None
    n = sum(1 for d in u.items if any(d[0].buffer(G.ep.DOOR_BUF).intersects(u.rooms[k][1]) for k in ks))
    return [], n


def _adjoins(G, u, v, r):
    """Each room of the room type is joined to a room of the first type of `to` the unit has, by a
    door or by open boundary longer than open_min_m."""
    typ = u.types
    mine = [k for k, t in enumerate(typ) if t == r["room"]]
    to = next((t for t in _as_list(r["to"]) if t in typ), None)
    if not mine or to is None:
        return None
    probs = []
    for k in mine:
        if not any(typ[j] == to and (e["door"] or open_len(G, e) > v["open_min_m"]) for j, e in u.nbr[k].items()):
            probs.append(f"unit {u.index}: {_name(u, k)} does not adjoin the {to}")
    return probs, len(probs)


def _not_circulation(G, u, v, r):
    """The entrance does not open into a room of the room type, and no room (not of the ignore
    types) is reached from the entrance room only through one."""
    typ = u.types
    mine = [k for k, t in enumerate(typ) if t == r["room"]]
    if not mine or u.entry is None:
        return None
    probs = []
    if typ[u.entry] == r["room"]:
        probs.append(f"unit {u.index}: the entrance opens into {_name(u, u.entry)}")
    base = _reach(u, u.entry)
    for x in mine:
        if x == u.entry or x not in base:
            continue
        cut = [_name(u, y) for y in sorted(base - _reach(u, u.entry, {x}) - {x})
               if typ[y] not in _as_list(r["ignore"])]
        if cut:
            probs.append(f"unit {u.index}: {', '.join(cut)} reached only through {_name(u, x)}")
    return probs, len(probs)


def _walking_distance(G, u, v, r):
    """Measure: the shortest walk (m) from the entrance door to a room of the room type, from door
    to door and opening to opening in straight lines inside each room (agent judgment: a door
    graph, not a free path); 0 when the entrance opens into one."""
    typ = u.types
    mine = {k for k, t in enumerate(typ) if t == r["room"]}
    if not mine or u.entry is None:
        return None
    if u.entry in mine:
        return [], 0.0
    ports = [(u.entrances[0].centroid, {u.entry})]
    for d, _, kind in _unit_doors(G, u):
        if kind == "entrance":
            continue
        db = d.buffer(G.ep.DOOR_BUF)
        hit = {k for k, (_, h) in enumerate(u.rooms) if db.intersects(h)}
        if len(hit) >= 2:
            ports.append((d.centroid, hit))
    for (a, b), e in u.edges.items():
        if open_len(G, e) >= G.CONNECT_OPEN:
            ports.append((u.rooms[a][1].boundary.intersection(u.rooms[b][1].buffer(G.OPEN)).centroid, {a, b}))
    dist = {0: 0.0}
    heap = [(0.0, 0)]
    while heap:
        dd, i = heapq.heappop(heap)
        if dd > dist.get(i, math.inf):
            continue
        if i and ports[i][1] & mine:
            return [], round(dd, 2)
        for j, (p, rs) in enumerate(ports):
            if j != i and rs & ports[i][1]:
                nd = dd + ports[i][0].distance(p)
                if nd < dist.get(j, math.inf):
                    dist[j] = nd
                    heapq.heappush(heap, (nd, j))
    return [f"unit {u.index}: no walk from the entrance to the {r['room']}"], None


def _joins_to(G, u, v, r):
    """The largest room of the room type is connected to a room of the to types."""
    typ = u.types
    mine = [k for k, t in enumerate(typ) if t == r["room"]]
    if not mine:
        return None
    k = max(mine, key=lambda i: u.rooms[i][1].area)
    if any(typ[j] in _as_list(r["to"]) for j in u.nbr[k]):
        return [], 0
    return [f"unit {u.index}: {_name(u, k)} adjoins no {'/'.join(_as_list(r['to']))}"], 1


def _reached_from(G, u, v, r):
    """The rooms of the room type are together connected to at least rooms_min rooms of other types."""
    typ = u.types
    mine = [k for k, t in enumerate(typ) if t == r["room"]]
    if not mine:
        return None
    n = len({j for k in mine for j in u.nbr[k] if typ[j] != r["room"]})
    if n >= v["rooms_min"]:
        return [], n
    return [f"unit {u.index}: the {r['room']} is reached from {n} room{'s' if n != 1 else ''}"], n


LINK_TESTS = {
    "no_room_as_passage": LinkTest(("bedroom_min",), ("passage", "bedroom", "own", "ignore"), _no_room_as_passage),
    "bedroom_to_wc": LinkTest((), ("bedroom", "wc"), _bedroom_to_wc),
    "every_room": LinkTest(("door_clear_min_m", "width_m"), ("through", "ignore"), _every_room),
    "off_corridor": LinkTest((), ("rooms", "not_from"), _off_corridor),
    "door_count": LinkTest((), ("room",), _door_count),
    "adjoins": LinkTest(("open_min_m",), ("room", "to"), _adjoins),
    "not_circulation": LinkTest((), ("room", "ignore"), _not_circulation),
    "walking_distance": LinkTest((), ("room",), _walking_distance),
    "joins_to": LinkTest((), ("room", "to"), _joins_to),
    "reached_from": LinkTest(("rooms_min",), ("room",), _reached_from),
}


# ---------------------------------------------------------------- clauses and rule sets

def load_clauses(path=CLAUSES):
    return tomllib.loads(Path(path).read_text(encoding="utf-8"))["clause"]


def attributes(c):
    """The table 1 columns a room cell stands in: its attribute, or its list of attributes."""
    return _as_list(c["attribute"])


def cell_types(c):
    """The room types a room cell reads: its `types`, else its row's room type."""
    return _as_list(c.get("types") or c["room"])


def cell_tests(c):
    """[(test name, values, field holder, condition)] of a cell: its `tests` list, or its one test."""
    if "tests" in c:
        return [(t["test"], t.get("values", {}), {**c, **t}, t.get("condition")) for t in c["tests"]]
    return [(c["test"], c.get("values", {}), c, None)]


def is_matrix(c):
    return c["kind"] == "link-cell" and "test" not in c


def cell_id(c):
    """The id an agent and the grader name a statement by: room.attribute or room.name for a room
    cell, a.b or its name for a link cell, the name of a unit cell, the check name for a named check
    of grade.py."""
    if c["kind"] == "room-cell":
        return f"{c['room']}.{c.get('name') or attributes(c)[0]}"
    if c["kind"] in ("link-cell", "unit-cell"):
        return c.get("name") or ".".join(c["rooms"])
    return c["check"]


def tier_of(c):
    return c["tier"] if c["kind"] in CELL_KINDS else KIND_TIER[c["kind"]]


def type_of(c):
    return c["type"] if c["kind"] in CELL_KINDS else "rule"


def link_rows(types):
    return [ENTRANCE] + list(types)


def link_pair(c, types):
    """The unordered matrix position of a link cell: (row index, column index), row <= column."""
    rows = link_rows(types)
    i, j = (rows.index(x) for x in c["rooms"])
    return (min(i, j), max(i, j))


@dataclass
class RuleSet:
    name: str
    floor: list     # code-rule clauses, clause order (the grader's ladder order)
    cells: list     # room cells, table 1 row by row: room type order, then attribute order
    links: list     # link cells, table 2: the matrix cells (entrance row first), then graph tests
    unit: list      # unit cells and practice-rule and preference-rule clauses, clause order

    def ordered(self):
        """Every statement in verdict order: floor rules, table 1, table 2, table 3."""
        return self.floor + self.cells + self.links + self.unit


def select(clauses, ruleset, types):
    if ruleset not in RULESETS:
        raise ValueError(f"unknown rule set {ruleset!r}: one of {', '.join(RULESETS)}")
    ms = [c for c in clauses if ruleset in c.get("ruleset", ())]
    links = [c for c in ms if c["kind"] == "link-cell"]
    any_last = len(link_rows(types))
    return RuleSet(
        ruleset,
        [c for c in ms if c["kind"] == "code-rule"],
        sorted((c for c in ms if c["kind"] == "room-cell"),
               key=lambda c: (list(types).index(c["room"]), ATTRIBUTES.index(attributes(c)[0]))),
        sorted((c for c in links if is_matrix(c)),
               key=lambda c: (any_last, any_last) if ANY in c["rooms"] else link_pair(c, types))
        + [c for c in links if not is_matrix(c)],
        [c for c in ms if c["kind"] in ("practice-rule", "preference-rule", "unit-cell")])


def totality_gaps(clauses, ruleset, types, declared_only=False):
    """Every (pair, count) of the rule set's tables that no statement covers (count 0), or that holds
    two statements of one id: each (room type, attribute) of table 1 and each unordered pair of room
    types, and each entrance row, of table 2. A room cell covers each of its attributes; a link cell
    on the pair (*, *) covers every pair no other link cell does. declared_only restricts the pairs
    to those the rule set declares (the example set), so only a duplicated id is a gap."""
    rs = select(clauses, ruleset, types)
    count, ids = {}, {}
    rows = link_rows(types)
    for c in rs.cells:
        for a in attributes(c):
            k = ("room", c["room"], a)
            count[k] = count.get(k, 0) + 1
            ids.setdefault(k, []).append(cell_id(c))
    wild = False
    for c in rs.links:
        if not is_matrix(c):
            continue
        if ANY in c["rooms"]:
            wild = True
            continue
        i, j = link_pair(c, types)
        k = ("link", rows[i], rows[j])
        count[k] = count.get(k, 0) + 1
        ids.setdefault(k, []).append(cell_id(c))
    if declared_only:
        pairs = list(count)
    else:
        pairs = [("room", t, a) for t in types for a in ATTRIBUTES]
        pairs += [("link", rows[i], rows[j]) for i in range(len(rows)) for j in range(max(i, 1), len(rows))]
    out = []
    for p in pairs:
        n = count.get(p, 0)
        dup = len(ids.get(p, [])) != len(set(ids.get(p, [])))
        if dup or (n == 0 and not (wild and p[0] == "link")):
            out.append((p, n))
    return out


def _type_list_ok(x, types):
    return all(t in types for t in _as_list(x)) and _as_list(x) != []


def _cond_defects(cond, types):
    if cond is None:
        return []
    if not isinstance(cond, dict) or not cond or set(cond) - CONDITION_KEYS or (
            ("room" in cond) != bool({"count_min", "count_max"} & set(cond))) or (
            "room" in cond and cond["room"] not in types):
        return ["condition must hold room with count_min or count_max (a room type and numbers), "
                "or zimmer_min or zimmer_max"]
    return []


def _test_defects(t, vals, holder, types):
    out = []
    if t not in TESTS:
        return [f'test must be "none" or one of {", ".join(TESTS)}']
    if set(vals) != set(TESTS[t].values):
        out.append(f"test {t} reads the values {', '.join(TESTS[t].values) or 'none'}")
    for f in TESTS[t].fields:
        if not _type_list_ok(holder.get(f, []), types):
            out.append(f"test {t} needs {f}, a room type or a list of room types")
    return out


def clause_defects(c, types):
    """Shape defects of one room, link or unit cell, or the rule set membership of any clause, as
    messages (the repository check reports them, _check/repo_graph.py)."""
    out = []
    rsets = c.get("ruleset")
    if rsets is not None and (not isinstance(rsets, list) or not set(rsets) <= set(RULESETS)):
        out.append(f"ruleset must be a list of {', '.join(RULESETS)}")
    if c.get("kind") not in CELL_KINDS:
        return out
    if not rsets:
        out.append("a cell needs its ruleset list")
    if c.get("type") not in STATEMENT_TYPES:
        out.append(f"type must be one of {', '.join(STATEMENT_TYPES)}")
    blank = c.get("test") == "none" or (c["kind"] == "link-cell" and c.get("value") == "allowed")
    if c.get("tier") not in TIERS and not (blank and c.get("tier") == 0):
        out.append("tier must be 1, 2, 3 or 4 (0 only for no requirement and an allowed link)")
    if c.get("measure") and c.get("type") != "preference":
        out.append("only a preference is a measure")
    vals = c.get("values", {})
    if c["kind"] == "room-cell":
        if c.get("room") not in types:
            out.append(f"room must be one of {', '.join(types)}")
        if not all(a in ATTRIBUTES for a in _as_list(c.get("attribute", []))) or not c.get("attribute"):
            out.append(f"attribute must be one of {', '.join(ATTRIBUTES)}, or a list of them")
        if c.get("types") is not None and not _type_list_ok(c["types"], types):
            out.append("types must be a list of room types")
        if c.get("applies", "every") not in APPLIES:
            out.append(f"applies must be one of {', '.join(APPLIES)}")
        if c.get("absent", "n/a") not in ("n/a", "fail"):
            out.append('absent must be "n/a" or "fail"')
        enc = c.get("enclosure")
        if enc is not None and (set(enc) != {"state", "by"} or enc["state"] not in ENCLOSURES
                                or not _type_list_ok(enc["by"], types)):
            out.append('enclosure must be { state = "enclosed" or "open", by = [room types] }')
        ex = c.get("exempt")
        if ex is not None and (set(ex) - {"area_below_m2", "cupboard"} or (
                "cupboard" in ex and set(ex["cupboard"]) != {"short_max_m", "side_share_min"})):
            out.append("exempt holds area_below_m2 and cupboard = { short_max_m, side_share_min }")
        out += _cond_defects(c.get("condition"), types)
        if "tests" in c:
            if "test" in c or vals:
                out.append("a cell gives test and values, or a tests list, not both")
            for t in c["tests"]:
                out += _test_defects(t.get("test"), t.get("values", {}), {**c, **t}, types)
                out += _cond_defects(t.get("condition"), types)
        elif c.get("test") == "none":
            if vals:
                out.append('a cell with test "none" has no values')
        else:
            out += _test_defects(c.get("test"), vals, c, types)
    elif c["kind"] == "unit-cell":
        if not c.get("name"):
            out.append("a unit cell needs its name")
        if ("check" in c) == ("test" in c):
            out.append("a unit cell gives a check of grade.py or a test")
        elif "test" in c:
            out += _test_defects(c["test"], vals, c, types)
    elif "test" in c:
        t = c["test"]
        if t not in LINK_TESTS:
            out.append(f"a graph link test must be one of {', '.join(LINK_TESTS)}")
        else:
            if set(vals) != set(LINK_TESTS[t].values):
                out.append(f"link test {t} reads the values {', '.join(LINK_TESTS[t].values) or 'none'}")
            for f in LINK_TESTS[t].roles:
                if not _type_list_ok(c.get("roles", {}).get(f, []), types):
                    out.append(f"link test {t} needs roles.{f}, a room type or a list of room types")
        if not c.get("name"):
            out.append("a graph link cell needs its name")
    else:
        rooms = c.get("rooms")
        wild = rooms == [ANY, ANY]
        if not wild and (not isinstance(rooms, list) or len(rooms) != 2 or rooms[1] not in types
                         or rooms[0] not in [ENTRANCE] + list(types)):
            out.append("rooms must be two room types, entrance and a room type, or * and *")
        v = c.get("value")
        if v not in LINK_VALUES:
            out.append(f"value must be one of {', '.join(LINK_VALUES)}")
        if wild and v != "allowed":
            out.append("the pair * and * is only allowed")
        if isinstance(rooms, list) and rooms and rooms[0] == ENTRANCE and v == "own":
            out.append("an entrance row has no own value")
        if set(vals) - {"open_min_m"} or (vals and v != "required"):
            out.append("a link cell's only value is open_min_m, and only for a required link")
        cond = c.get("condition")
        if cond is not None and (set(cond) != {"room", "count_min"} or cond.get("room") not in types):
            out.append("condition must be { room = <room type>, count_min = <number> }")
    return out


# ---------------------------------------------------------------- evaluating the cells

def _fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if isinstance(x, float) else f"{x}"


def cond_holds(G, cond, u):
    if not cond:
        return True
    typ = u.types
    if "room" in cond:
        n = typ.count(cond["room"])
        if n < cond.get("count_min", 0) or ("count_max" in cond and n > cond["count_max"]):
            return False
    z = G.zimmer(typ)
    return z >= cond.get("zimmer_min", -math.inf) and z <= cond.get("zimmer_max", math.inf)


def _enclosed(G, u, k, by):
    return not any(u.types[j] in by and open_len(G, e) >= G.CONNECT_OPEN - 1e-9 for j, e in u.nbr[k].items())


def _exempt(G, u, k, ex):
    """Whether room k is exempt: smaller than area_below_m2, or a cupboard: its short side at most
    short_max_m and its door or open boundary to one room along at least side_share_min of its long
    side."""
    if not ex:
        return False
    g = u.rooms[k][1]
    if g.area < ex.get("area_below_m2", -math.inf):
        return True
    cb = ex.get("cupboard")
    if not cb:
        return False
    short, long_ = _short_long(G, g)
    if short > cb["short_max_m"] + G.W_TOL:
        return False
    for j, e in u.nbr[k].items():
        doors = [d for d in _unit_doors(G, u, k) if d[0].buffer(G.ep.DOOR_BUF).intersects(u.rooms[j][1])]
        if open_len(G, e) + sum(w + G.FRAME for _, w, _ in doors) >= cb["side_share_min"] * long_ - G.W_TOL:
            return True
    return False


class _Judge:
    """One test of a cell against its limit, collecting the measures it saw."""

    def __init__(self, G, name, vals, holder):
        self.G, self.T, self.v, self.holder = G, TESTS[name], vals, holder
        self.seen = []
        self.what = self.T.what.format(**{**vals, **{f: holder.get(f) for f in self.T.fields}})

    def __call__(self, u, g):
        """None where the test does not apply, else (broken, the measure shown)."""
        m = self.T.measure(self.G, u, g, self.v, self.holder)
        if m is None:
            return None
        shown = round(m, 3) if isinstance(m, float) else m
        self.seen.append(shown)
        if self.T.limit is None:
            return shown > 0, shown
        lim = self.v[self.T.limit]
        tol = self.G.W_TOL if self.T.length else 0.0
        return (shown < lim - tol if self.T.sense == ">=" else shown > lim + tol), shown

    def sentence(self, shown):
        if self.T.limit is None:
            return f"{self.what}: {_fmt(shown)}"
        lim = self.v[self.T.limit]
        return (f"{self.what} {_fmt(shown)}{(' ' + self.T.unit) if self.T.unit else ''}, "
                f"{'below' if self.T.sense == '>=' else 'above'} {_fmt(lim)}")

    def worst(self):
        if not self.seen:
            return None
        return min(self.seen) if self.T.sense == ">=" and self.T.limit is not None else max(self.seen)


def _pick(c, u, ks):
    """The rooms of the unit (indices ks, filtered) that the cell's applies selects."""
    how = c.get("applies", "every")
    if how in ("every", "any_one") or not ks:
        return ks
    big = max(ks, key=lambda k: u.rooms[k][1].area)
    return [big] if how == "largest" else [k for k in ks if k != big]


def _status(by):
    st = set(by.values())
    return "fail" if "fail" in st else "pass" if "pass" in st else "n/a"


def run_room_cell(G, c, units):
    """(status, detail, value, where, by_unit) of one room cell (or unit cell with a test). value is
    the worst measure of its first test (the lowest for a lower limit, the highest for an upper
    one); by_unit maps each unit index to pass, fail or n/a (None for a floor test)."""
    cid = cell_id(c)
    if c.get("test") == "none":
        return "n/a", f"{cid}: no requirement", None, [], {}
    judges = [(_Judge(G, t, v, h), cond) for t, v, h, cond in cell_tests(c)]
    probs, where, by = [], [], {}
    floor_done = {}
    for u in units:
        if not cond_holds(G, c.get("condition"), u):
            by[u.index] = "n/a"
            continue
        live = [(j, cond) for j, cond in judges if cond_holds(G, cond, u)]
        if not live:
            by[u.index] = "n/a"
            continue
        if c["kind"] == "unit-cell" or live[0][0].T.scope != "room":
            if c["kind"] == "room-cell" and not any(t in cell_types(c) for t in u.types) and c.get("absent") != "fail":
                by[u.index] = "n/a"
                continue
            res = []
            for j, _ in live:
                key = id(j)
                if j.T.scope == "floor" and key in floor_done:
                    r = floor_done[key]
                else:
                    r = j(u, None)
                    floor_done[key] = r
                res.append((j, r))
            res = [(j, r) for j, r in res if r is not None]
            if not res:
                by[u.index] = "n/a"
                continue
            bad = [(j, r) for j, r in res if r[0]]
            by[u.index] = "fail" if bad else "pass"
            for j, r in bad:
                probs.append(f"unit {u.index}: {j.sentence(r[1])}")
                where.append(G.at(f"unit {u.index}", u.index, None, r[1], j.v.get(j.T.limit) if j.T.limit else 0))
            continue
        ks = [k for k, t in enumerate(u.types) if t in cell_types(c)]
        enc = c.get("enclosure")
        if enc:
            ks = [k for k in ks if _enclosed(G, u, k, enc["by"]) == (enc["state"] == "enclosed")]
        ks = [k for k in ks if not _exempt(G, u, k, c.get("exempt"))]
        ks = _pick(c, u, ks)
        if not ks:
            if c.get("absent") == "fail":
                by[u.index] = "fail"
                probs.append(f"unit {u.index}: no {'/'.join(cell_types(c))}")
                where.append(G.at(f"unit {u.index}", u.index, None, None, None))
            else:
                by[u.index] = "n/a"
            continue
        rooms_bad, rooms_ok = [], 0
        for k in ks:
            g = u.rooms[k][1]
            res = [(j, j(u, g)) for j, _ in live]
            res = [(j, r) for j, r in res if r is not None]
            if not res:
                continue
            bad = [(j, r) for j, r in res if r[0]]
            if bad:
                rooms_bad.append((k, g, bad))
            else:
                rooms_ok += 1
        if not rooms_bad and not rooms_ok:
            by[u.index] = "n/a"
            continue
        if c.get("applies") == "any_one":
            by[u.index] = "pass" if rooms_ok else "fail"
            if not rooms_ok:
                k, g, bad = rooms_bad[0]
                probs.append(f"unit {u.index}: no {'/'.join(cell_types(c))} passes; best "
                             f"{_name(u, k)}: " + ", ".join(j.sentence(r[1]) for j, r in bad))
                where.append(G.at(f"unit {u.index}", u.index, g, bad[0][1][1], None))
            continue
        by[u.index] = "fail" if rooms_bad else "pass"
        for k, g, bad in rooms_bad:
            n = u.types.count(u.types[k])
            name = f"unit {u.index} {u.types[k]} {u.types[:k].count(u.types[k]) + 1} of {n}"
            probs.append(f"{name}: " + ", ".join(j.sentence(r[1]) for j, r in bad))
            j0, r0 = bad[0]
            where.append(G.at(name, u.index, g, r0[1], j0.v.get(j0.T.limit) if j0.T.limit else 0))
    j0 = judges[0][0]
    st = _status(by)
    floor_only = c["kind"] == "unit-cell" and j0.T.scope == "floor"
    if st == "n/a":
        return "n/a", f"{cid}: no {'/'.join(cell_types(c)) if c['kind'] == 'room-cell' else 'unit'} to test", None, [], by
    worst = j0.worst()
    worst = round(worst, 3) if isinstance(worst, float) else worst
    if floor_only:
        by = None
    if st == "fail":
        return "fail", f"{cid}: " + G.short(probs), worst, where, by
    if j0.T.limit is None:
        return "pass", f"{cid}: met in every unit it applies to", worst, [], by
    return "pass", (f"{cid}: {j0.what} {'at least' if j0.T.sense == '>=' else 'at most'} {_fmt(worst)}"
                    + (f" {j0.T.unit}" if j0.T.unit else "")), worst, [], by


def _joins(G, e, c):
    """Whether an edge meets a required link: a door, or open boundary of at least open_min_m
    (any connection when the cell gives no length)."""
    m = c.get("values", {}).get("open_min_m")
    return e["door"] or (open_len(G, e) >= m if m is not None else True)


def run_link_test(G, c, units):
    """(status, detail, value, where, by_unit) of one graph link test over every unit; value is the
    count of problems, or for a measure the largest measured value."""
    cid, L = cell_id(c), LINK_TESTS[c["test"]]
    probs, where, by, vals = [], [], {}, {}
    for u in units:
        r = L.fn(G, u, c.get("values", {}), c.get("roles", {}))
        if r is None:
            by[u.index] = "n/a"
            continue
        ps, val = r
        vals[u.index] = val
        if c.get("measure"):
            by[u.index] = "reported"
            continue
        by[u.index] = "fail" if ps else "pass"
        probs += ps
        where += [G.at(f"unit {u.index}", u.index, None, val, None) for _ in ps]
    if not vals:
        return "n/a", f"{cid}: no unit it applies to", None, [], by
    if c.get("measure"):
        got = [v for v in vals.values() if v is not None]
        shown = ", ".join(f"unit {i} {_fmt(v)}" for i, v in vals.items())
        return "reported", f"{cid}: {shown}", (max(got) if got else None), [], by
    if probs:
        return "fail", f"{cid}: " + G.short(probs), len(probs), where, by
    return "pass", f"{cid}: held in {len(vals)} unit{'s' if len(vals) != 1 else ''}", 0, [], by


def run_link_cell(G, c, units):
    """(status, detail, value, where, by_unit) of one matrix link cell over every unit; value is the
    count of breaks."""
    if not is_matrix(c):
        return run_link_test(G, c, units)
    cid, (a, b), val = cell_id(c), c["rooms"], c["value"]
    if val == "allowed":
        return "n/a", f"{cid}: allowed", None, [], {}
    probs, where, by = [], [], {}
    cond = c.get("condition")
    for u in units:
        typ = u.types
        if cond and typ.count(cond["room"]) < cond["count_min"]:
            by[u.index] = "n/a"
            continue
        n0 = len(probs)
        if a == ENTRANCE:
            if len(u.entrances) != 1 or u.entry is None:
                by[u.index] = "n/a"
                continue
            t = typ[u.entry]
            if (val == "forbidden" and t == b) or (val == "required" and t != b):
                probs.append(f"unit {u.index}: the entrance opens into a {t}")
                where.append(G.at(f"unit {u.index} entrance", u.index, u.entrances[0], t, val))
            by[u.index] = "fail" if len(probs) > n0 else "pass"
            continue
        A = [i for i, t in enumerate(typ) if t == a]
        B = [j for j, t in enumerate(typ) if t == b]
        if not B or (val != "required" and not A):
            by[u.index] = "n/a"
            continue
        nb = {j: typ[:j].count(b) + 1 for j in B}
        adj = u.nbr
        if val == "forbidden":
            for i in A:
                for j in B:
                    if i != j and j in adj[i] and (a != b or i < j):
                        e = adj[i][j]
                        how = "a door" if e["door"] else f"{open_len(G, e):.2f} m open"
                        probs.append(f"unit {u.index} {a} {typ[:i].count(a) + 1} and {b} {nb[j]} joined by {how}")
                        where.append(G.at(f"unit {u.index} {b} {nb[j]}", u.index, u.rooms[j][1], how, val))
        elif val == "required":
            for j in B:
                if not any(i != j and j in adj[i] and _joins(G, adj[i][j], c) for i in A):
                    probs.append(f"unit {u.index} {b} {nb[j]} of {len(B)} does not join a {a}")
                    where.append(G.at(f"unit {u.index} {b} {nb[j]}", u.index, u.rooms[j][1], None, val))
        else:   # own: the second room's only edges lead to the first
            for j in B:
                own = [i for i in A if i != j and i in adj[j]]
                if own and set(adj[j]) - set(own):
                    others = sorted({typ[k] for k in set(adj[j]) - set(own)})
                    probs.append(f"unit {u.index} {b} {nb[j]} joins {a} and also {', '.join(others)}")
                    where.append(G.at(f"unit {u.index} {b} {nb[j]}", u.index, u.rooms[j][1], others, val))
        by[u.index] = "fail" if len(probs) > n0 else "pass"
    applies = sum(s != "n/a" for s in by.values())
    if not applies:
        return "n/a", f"{cid}: no unit it applies to", None, [], by
    if probs:
        return "fail", f"{cid}: " + G.short(probs), len(probs), where, by
    return "pass", f"{cid}: {val}, held in {applies} unit{'s' if applies != 1 else ''}", 0, [], by


# ---------------------------------------------------------------- verdicts

# the practice verdict fails at this many distinct broken practice rules (clause:V2-VERDICT-PRACTICE)
PRACTICE_RULES_MIN = 3
# the verdict fields all three reads (clause:V2-ALL-THREE), by rule set
ALL_THREE = {"f13": ("verdict", "practice_verdict", "preference_verdict")}
ALL_THREE_TABLE = ("verdict", "practice_verdict", "architect_verdict")


def all_three(rec):
    """Whether a grade record passes all three verdicts of its rule set (clause:V2-ALL-THREE)."""
    return all(rec.get(k) == "PASS" for k in ALL_THREE.get(rec.get("ruleset"), ALL_THREE_TABLE))


def verdicts(G, ruleset, sub, F, keep, parsed, tables):
    """The verdict fields of a table rule set. tables maps a named check to its (status, detail) in
    the f13 tables grade.evaluate made (ladder, practice and preference); parsed is whether the
    output parsed. Every statement gets a status, and each verdict reads the statuses as its clause
    says: law, the first broken rule of tier 1 not of level reported (clause:V2-VERDICT-LAW);
    practice, a count of distinct broken rules of tier 2 (clause:V2-VERDICT-PRACTICE); published
    standards, the first broken rule of tier 3; the architects' judgment, the first critical fault
    of the unit score (clause:V2-VERDICT-ARCHITECTS, clause:C-UNIT-SCORE). A preference never enters
    a verdict, and a measure is reported and never scored. Each statement carries by_unit (unit
    index to pass, fail, n/a or reported) where it is judged unit by unit."""
    clauses = load_clauses()
    rs = select(clauses, ruleset, G.TYPES)
    units = units_of(G, sub, F) if parsed else []
    stmts = []
    for c in rs.ordered():
        cid, tier, typ = cell_id(c), tier_of(c), type_of(c)
        by = None
        if c["kind"] in NAMED_KINDS or (c["kind"] == "unit-cell" and "check" in c):
            st, det = tables[c["check"]]
            val, where = None, []
        elif not parsed:
            st, det, val, where = "skip", "parse failed", None, []
        else:
            try:
                fn = run_link_cell if c["kind"] == "link-cell" else run_room_cell
                st, det, val, where, by = fn(G, c, units)
            except Exception as e:  # noqa: BLE001  an error is a failure, as in run_tier
                st, det, val, where = "fail", f"{cid}: error: {type(e).__name__}: {e}", None, []
        if where:
            keep.setdefault("located", {})[cid] = where
        s = {"id": cid, "tier": tier, "type": typ, "status": st, "detail": det, "value": val}
        if c.get("measure"):
            s["measure"] = True
        if by is not None:
            s["by_unit"] = {str(k): x for k, x in by.items()}
        stmts.append(s)
    prefs = [{"id": s["id"], "met": None if s["status"] in ("n/a", "skip", "reported") else s["status"] == "pass",
              "value": s["value"]} for s in stmts if s["type"] == "preference"]
    tail = {"statements": stmts, "preferences": prefs,
            "preferences_met": sum(p["met"] is True for p in prefs),
            "preferences_applicable": sum(p["met"] is not None for p in prefs)}
    if not parsed:
        return {"verdict": "FAIL at parse", "first_failure": "parse",
                **{k: None for k in ("practice_verdict", "practice_first_failure", "practice_rules_broken",
                                     "preference_verdict", "preference_first_failure", "architect_verdict",
                                     "architect_first_failure", "unit_scores")}, **tail}
    try:
        rows = _arch_module("unitscore").score_units(G, sub, units, stmts)
    except Exception as e:  # noqa: BLE001  an error is a failure, as in run_tier
        rows = [{"unit": None, "error": f"{type(e).__name__}: {e}"}]
    return {**verdict_fields(stmts, rows, reported_ids(rs), PRACTICE_RULES_MIN), "unit_scores": rows, **tail}


def reported_ids(rs):
    """The statements of a rule set whose clause is of level reported: measured and shown, failing
    no verdict (clause:V2-VERDICT-LAW)."""
    return {cell_id(c) for c in rs.ordered() if c.get("level") == "reported"}


def verdict_fields(stmts, rows, reported, rules_min):
    """The four verdicts of a parsed plan from its statement statuses and its unit rows: law, the
    first rule of tier 1 in table order with status fail or skip, the ids in reported left out
    (clause:V2-VERDICT-LAW); practice, failing when rules_min or more distinct rules of tier 2 have
    status fail (clause:V2-VERDICT-PRACTICE); published standards, the first rule of tier 3 with
    status fail or skip; the architects' judgment, the first critical fault of the unit rows
    (clause:V2-VERDICT-ARCHITECTS)."""
    def first(t, skip=()):
        return next((s["id"] for s in stmts if s["tier"] == t and s["type"] == "rule"
                     and s["status"] in ("fail", "skip") and s["id"] not in skip), None)

    def v(x):
        return "PASS" if x is None else f"FAIL at {x}"
    law, standard, crit = first(1, reported), first(3), _arch_module("unitscore").critical(rows)
    broken = list(dict.fromkeys(s["id"] for s in stmts if s["tier"] == 2 and s["type"] == "rule"
                                and s["status"] == "fail"))
    fails = len(broken) >= rules_min
    return {"verdict": v(law), "first_failure": law,
            "practice_verdict": v(f"{len(broken)} rules: {', '.join(broken)}" if fails else None),
            "practice_first_failure": broken[0] if fails else None, "practice_rules_broken": broken,
            "preference_verdict": v(standard), "preference_first_failure": standard,
            "architect_verdict": v(crit and f"unit {crit[0]}: {crit[1]}"),
            "architect_first_failure": crit[1] if crit else None}


# ---------------------------------------------------------------- the prompt section

def _src(c):
    if tier_of(c) not in TIER_NAMES:
        return "[no source]"
    return f"[{TIER_NAMES[tier_of(c)]}" + (f": {c['source']}" if c.get("source") else "") + "]"


def _kind(c):
    return "preference, reported" if c.get("measure") else type_of(c)


def _stmt(c):
    return f"`{cell_id(c)}` ({_kind(c)}): {c['sentence']} {_src(c)}"


def render_rules(clauses, ruleset, types):
    """The rules section of a table rule set's prompt, from its clauses: the floor list; table 1 as
    a grid of statement ids, room type against attribute, then each room type's statements; table 2
    as a matrix of the room pairs with a statement, then the sentences of every link that is not
    `allowed`; table 3 as a list. Every statement prints its id, whether it is a rule or a
    preference, and its source in brackets."""
    rs = select(clauses, ruleset, types)
    conn = next((c for c in clauses if c.get("id") == "T-CONNECT"), None)
    conn_m = (conn or {}).get("values", {}).get("open_min_m")
    out = ["## Rules", "",
           "The floor is graded by the statements below. Each is a rule or a preference. A plan that "
           "breaks a rule fails the verdict of the rule's source; a preference is scored and never fails "
           "a plan, and a preference marked reported is measured and shown, not scored. Each statement "
           "ends with its source in brackets, and each source has its own verdict: [law], the planning "
           "and building law of the place and the task's programme; [practice], built practice, limits "
           "measured on built Zurich apartment plans; [standard], published standards beyond the local "
           "law; [architects], rules set by the licensed architects who reviewed the plans. The grader names every statement by the id before it.", ""]
    if rs.floor:
        out += ["### Floor rules", ""] + [f"- {_stmt(c)}" for c in rs.floor] + [""]
    if rs.cells:
        rows = [t for t in types if any(c["room"] == t for c in rs.cells)]
        out += ["### Table 1: rooms", "",
                "Each statement applies to every room of its row's type unless it says otherwise. The grid "
                "names the statements of each room type and attribute; the list below it gives them.", "",
                "| Room | " + " | ".join(ATTRIBUTE_LABELS[a] for a in ATTRIBUTES) + " |",
                "|" + "---|" * (len(ATTRIBUTES) + 1)]
        for t in rows:
            cells = []
            for a in ATTRIBUTES:
                here = [c for c in rs.cells if c["room"] == t and a in attributes(c)]
                cells.append(", ".join(f"`{cell_id(c)}`" for c in here) or "-")
            out.append(f"| {t} | " + " | ".join(cells) + " |")
        out.append("")
        for t in rows:
            out += [f"{t}:", ""]
            for c in (c for c in rs.cells if c["room"] == t):
                out.append(f"- `{cell_id(c)}` (no requirement): {c.get('sentence', '')} {_src(c)}"
                           if c.get("test") == "none" else f"- {_stmt(c)}")
            out.append("")
    if rs.links:
        rows = link_rows(types)
        mat = [c for c in rs.links if is_matrix(c) and ANY not in c["rooms"]]
        out += ["### Table 2: connections", "",
                "A connection is a door, or an open boundary"
                + (f" of at least {conn_m:.2f} m" if conn_m is not None else "")
                + " with no wall between two "
                "rooms of a unit; rooms that touch at a corner are not connected. The entrance row reads "
                "the room the unit's entrance door opens into."]
        if mat:
            used = sorted({i for c in mat for i in link_pair(c, types)})
            names = [rows[i] for i in used]
            at = {link_pair(c, types): c for c in mat}
            out += ["R required, A allowed, O own (the column room is reached through the row room alone), "
                    "F forbidden; a lower-case letter is a preference; a blank has no statement of its own.", "",
                    "| | " + " | ".join(names) + " |", "|" + "---|" * (len(names) + 1)]
            for i in used:
                row = []
                for j in used:
                    c = at.get((i, j)) if i <= j else None
                    letter = LINK_LETTERS[c["value"]] if c else ""
                    row.append(letter.lower() if c and type_of(c) == "preference" else letter)
                out.append(f"| {rows[i]} | " + " | ".join(row) + " |")
        out.append("")
        out += [f"- {_stmt(c)}" for c in rs.links if not (is_matrix(c) and c["value"] == "allowed")]
        out += [f"- {c['sentence']} {_src(c)}" for c in rs.links if is_matrix(c) and ANY in c["rooms"]] + [""]
    if rs.unit:
        out += ["### Table 3: units", ""] + [f"- {_stmt(c)}" for c in rs.unit] + [""]
    return "\n".join(out).rstrip("\n") + "\n"


def render_prompt(rules_text, clauses, ruleset, types):
    """The explicit prompt template of a table rule set: prompt_rules.md with its rules section
    (from `## Rules` to the line before the first `{{#` block) replaced by render_rules."""
    lines = rules_text.replace("\r\n", "\n").split("\n")
    start = lines.index("## Rules")
    end = next(k for k in range(start, len(lines)) if lines[k].startswith("{{#"))
    return "\n".join(lines[:start]) + "\n" + render_rules(clauses, ruleset, types) + "\n" + "\n".join(lines[end:])
