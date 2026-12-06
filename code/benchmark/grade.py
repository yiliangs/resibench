"""Grade a whole-floor layout against a v1 benchmark instance (Swiss set).

  python -E -P benchmark/grade.py <floor_id> given <output_file> [--label L]
  python -E -P benchmark/grade.py <floor_id> given --built
  python -E -P benchmark/grade.py --built-all

Run from the repository root. The output file is the model's raw text in the wall format,
read and graded through walls.grade_spec as the harness grades it. --built grades the built
floor (answers/<floor_id>.json of the --instances-dir set, default instances/rerun150,
restated in the wall format and graded through walls.grade_built, as a participant's answer
is). The specification is the paper's task specification; the ladder is
LADDER below, the verdict is the first failing check, and every check that can run is
reported. Feasibility is the same ladder without the locally repairable checks (REPAIRABLE,
the door widths, ruling of 2026-10-14): a floor is feasible when every other check passes,
and its repairable failures are listed beside it. The practice tier (PRACTICE, thresholds
calibrated on the built corpus) and the preference tier (PREFERENCE, architects' preferences)
run beside the code ladder, each with its own first-failure verdict.
Held-out measures are the output's own. Writes out/<floor>_<cond>_<label>_grade.json and
figures/<floor>_<cond>_<label>.png.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
INSTANCES = HERE / "instances" / "rerun150"
OUT_ROOT = HERE.parent / "records" / "frontier-v1"   # where out/ and figures/ are written
sys.path.insert(0, str(HERE / "egress"))
import egress_probe as ep  # noqa: E402

TYPES = ["living", "kitchen", "dining", "bedroom", "bathroom", "corridor", "storeroom", "balcony"]
CORE_TYPES = ["staircase", "elevator", "shaft"]
HABITABLE = {"living", "bedroom"}

AREA_TOL = 0.01       # m2, overlap and containment tolerance
OUTLINE_TOL = 0.015   # m, containment is tested against the outline grown by this: snapping the
                      # outline and a room to the 0.01 m grid separately moves each vertex by up
                      # to 0.007 m, so the two can part by 0.014 m; that left built balconies 0.01
                      # to 0.05 m2 outside the outline on 22.8 per cent of the corpus (run1)
TOUCH = 0.05          # m, door-to-space and unit-to-zone touch tests (as egress / msd-floor)
OPEN = 0.05           # m, rooms of one unit closer than this are one open space
CONNECT_OPEN = 0.80   # m, open boundary that joins two rooms in a table rule set (clause T-CONNECT)
WALL = 0.02           # m, units (or a unit and a corridor or core) closer than this have no wall
DOOR_DEPTH = 0.2      # m, depth of the rectangle made from a door segment
FRAME = 0.05          # m, frame allowance: clear width = opening width - FRAME
W_TOL = 0.005         # m, width tolerance on every width threshold
W_ENTRANCE = 0.90     # m, VKF 16-15 2.4.5(4)
W_ROOM = 0.80         # m, SIA 500 9.2.1 / 10.1.1, triggered over ROOM_DOOR_UNITS units (PBG 239a-c)
ROOM_DOOR_UNITS = 8
W_CORRIDOR = 1.20     # m, VKF 16-15 2.4.5(2)
W_STEP = 0.05         # m, corridor-width search step
LIMIT_ONE = ep.LIMIT_ONE   # 35 m, VKF 16-15 2.4.3, one vertical escape route
LIMIT_TWO = ep.LIMIT_TWO   # 50 m, two or more
EXIT_AREA = 900.0     # m2, VKF 16-15 2.4.2(1): one vertical escape route up to this plate area
MIN_AREA = 10.0       # m2, PBG 303(1)
WIN_TOL = 0.50        # m, exterior wall thickness allowance for the window-wall proxy and the
                      # glazing facade: the 0.45 m wall limit (WALL_MAX) plus 0.05 m of drawing
                      # tolerance, a literal since W_TOL is a 0.005 m width tolerance. The first author's
                      # decision, 2026-11-20, so that the grader agrees with the prompt's "within
                      # the wall thickness"; on the 150 built rerun150 floors no verdict changes
                      # against 1.0 m (records/frontier-v1/window-allowance-2026-11-20)
WIN_LEN = 1.0         # m, exterior wall length a habitable room must have
PROG_TOL = 0.10       # programme: unit net area within +-10 per cent of the target
# BBV I s.9(1) (Zurich, 700.21): "Wohnungen muessen ausser Wohn- und Schlafraeumen eigene Raeume
# mit den ueblichen sanitaeren Einrichtungen enthalten"; graded as at least one room typed
# bathroom per unit (a WC is typed bathroom), inside check_programme (ruling 2026-10-19)
TILE_MIN = 0.95       # share of the outline that spaces, cores, doors and walls cover
WALL_MAX = 0.45       # m, thickest wall or facade band allowed (check "wall thickness"), so
                      # floor cannot hide inside a wall. Author decision, 2026-11-15,
                      # accepted on the condition that the built Swiss floors carry walls this
                      # thick; he was shown the measurement below, which stays agent judgment:
                      # the smallest 0.05 m step at which every built floor of rerun150 passes
                      # the round trip with gaps wider than this restated as voids (reverse.py),
                      # restated walls at median 0.174 m, p99 0.416 m, largest 0.449 m; built
                      # gaps above about 0.45 m are mostly stubs shorter than twice their
                      # width, voids rather than walls (walls/DESIGN.md, Coverage)
WALL_OPEN_R = WALL_MAX / 2 * 2 ** 0.5 + 0.001  # m, the tiling credits the wall union less its
                      # opening at this radius (wall_credit). Orchestrator ruling, agent judgment,
                      # 2026-11-15: a legal junction (bent corner, T or crossing) of two walls at
                      # or under WALL_MAX is credited whole, because the verdict must not depend
                      # on how a legal wall is drawn; on the 150 built rerun150 round-trip
                      # answers no floor changed under this radius or under WALL_MAX / 2 + 0.001
                      # (coverage min 0.9502, median 0.9849 under both); the accepted cost is
                      # that walls drawn side by side can hide a slab up to about 0.64 m thick
                      # instead of WALL_MAX (DESIGN.md, Stacked walls)
TILE_SENS = 0.98
PROPORTION = 0.5      # held-out: short over long side of the minimum rotated rectangle
ALIGN_MIN_EDGE = 0.5  # m, held-out edge alignment: room and corridor edges longer than this
ALIGN_CLUSTER = 5.0   # degrees, outline edge directions (modulo 90) within this form one cluster
ALIGN_KEEP = 0.10     # share of outline length a cluster needs to be a dominant direction
ALIGN_NEAR = 2.0      # degrees, an edge this close to a dominant direction counts as aligned

LADDER = ["parse", "programme", "geometry admission", "wall thickness", "tiling", "demising",
          "unit access", "entrance door width", "room door width", "corridor width",
          "escape length", "exit count", "room minimum", "window wall"]
# Graded on model outputs, but not a feasibility exclusion: a door can be widened within its
# wall without changing any other check, so a built floor failing only these still proves a
# passing layout exists (ruling of 2026-10-14).
REPAIRABLE = {"entrance door width", "room door width"}
# Three tiers in rule set f13, each a separate first-failure verdict (author decision,
# 2026-11-22, clause C-THREE-VERDICTS): the code LADDER above (verdict), built practice (PRACTICE,
# practice_verdict) and architects' preferences (PREFERENCE, preference_verdict). Tiers 2 and 3 run
# beside the ladder on every output that parses. A table rule set adds tier 4, the architects' rules
# (architect_verdict, tables.py).
# Tier 2, built practice (task-spec Section 5): limits calibrated on built Zurich plans at the
# rates of PRACTICE_SETS, and the PBG glazing rule.
PRACTICE = ["room proportion", "kitchen area", "bath area", "angle regularity", "corridor share",
            "bath width", "kitchen shape", "glazing area", "daylight reach",
            "hallway end", "storeroom ratio", "area order"]
# Tier 3, architects' preferences: rules set by the first author and a co-author, not governed by the
# 2 per cent line and with no rate sets; route rules first, as in tier 2 before the split (agent
# judgment, 2026-11-22).
PREFERENCE = ["circulation", "bedroom entry", "kitchen size", "kitchen proportion", "living split",
              "bathroom count", "bathroom facing"]
# the rule set a caller that names none grades by, so every cell of a run: v2, the four tiers of
# the sealed rule set (the first author's word for freeze 14, 2026-11-28: freeze 14 is the v2 instrument);
# f13, the three tiers above, is named only to regrade freeze 13 ledgers as before (--ruleset f13);
# the table rule sets are tables.RULESETS
RULESET = "v2"
# The rules of the owner's review rounds 1 to 5 (records/benchmark-studies/practice-candidates-2026-11-06.md,
# landed 2026-11-07) and of the architect session of 2026-11-18 (hallway end, storeroom ratio): a
# rule, not a calibrated value, so each carries the lowest level (RULE_LEVELS) it counts at, and a
# rate set counts it when the set's "level" is that level or above. Their numbers are rule
# constants, the same in every set. The two rules of 2026-11-18 are graded (author decision,
# 2026-11-18); the hallway end replaces the dead end of 2026-11-07 (author decision,
# 2026-11-18). Tier 3 rules carry no level: they always count.
RULE_LEVELS = ("graded", "lenient", "full")
RULE_LEVEL = {"glazing area": "graded", "daylight reach": "graded", "hallway end": "graded",
              "storeroom ratio": "graded", "area order": "lenient"}
GLAZE_RATIO = 0.1     # PBG 302(2): window area at least a tenth of the floor area ...
GLAZE_H = 1.4         # m, ... read as facade length times this glazing height
REACH_DEPTH = 6.0     # m, daylight reach: the room within this of its facade and in sight of it ...
REACH_SHARE = 0.5     # ... is at least this share of the room
# m, hallway end: no end of an in-unit hallway lies further than this along its centreline beyond
# the second link counted from that end (hall_waste's hall_end_max); the 2 per cent line of built
# units on corpus run15_hall, one limit for every flat size (author decision, 2026-11-18)
HALL_END_MAX = 4.31
# storeroom ratio: the unit's largest storeroom area over its smallest bedroom area is at most
# this; the 2 per cent line of built units on corpus run15_hall (author decision, 2026-11-18)
STORE_RATIO_MAX = 0.72
# Tier 3 limits (architects' preferences, clauses R27 to R31; the geometry is ported from
# records/benchmark-studies/architect-candidate-rules-sample-2026-11-22/measure.py).
# kitchen proportion (R28): a kitchen is integrated when at least KITCHEN_ATTACH_SHARE of one long
# side of its minimum rotated rectangle lies within OPEN of a living room, counting boundary
# pieces within KITCHEN_EDGE_PARALLEL of that side (agent judgment: OPEN is the grader's
# open-connection tolerance, 0.9 leaves room for a door jamb or a column, 20 degrees absorbs
# snapping noise); an integrated kitchen has a short side of at least KITCHEN_SHORT_MIN, any
# other kitchen a long over short side of at most KITCHEN_RATIO_MAX (both author decision,
# 2026-11-22)
KITCHEN_ATTACH_SHARE = 0.9
KITCHEN_EDGE_PARALLEL = 20.0
KITCHEN_SHORT_MIN = 1.5
KITCHEN_RATIO_MAX = 2.0
# living split (R29): living rooms closer than twice LIVING_JOIN are one living space (agent
# judgment: below OPEN, so snapping gaps join); opened by a disc of radius LIVING_NECK_R, a space
# leaves at most one part of LIVING_PART_MIN or more (agent judgment, 2026-11-22: the opening
# width of a 1.5 m neck and the smallest usable part)
LIVING_JOIN = 0.03
LIVING_NECK_R = 0.75
LIVING_PART_MIN = 4.0
# bathroom count (R30): a unit with at least BATH_COUNT_BEDROOMS bedrooms has at least
# BATH_COUNT_MIN bathrooms, a WC counting as a bathroom (author decision, 2026-11-22)
BATH_COUNT_BEDROOMS = 3
BATH_COUNT_MIN = 2
# bathroom facing (R31): a bathroom door faces the unit's entrance door when its centre lies in
# the entrance's frontal strip (entrance width plus FACE_MARGIN each side, along the inside
# normal) less than FACE_DEPTH deep, it runs within FACE_PARALLEL of parallel to the entrance,
# and the segment between the two centres leaves the unit's rooms and the doors by at most
# FACE_SIGHT_GAP (agent judgment from the sample study of 2026-11-22: a door in a side wall is
# beside the entry, not facing it, and 0.05 m absorbs snapping gaps)
FACE_DEPTH = 2.0
FACE_MARGIN = 0.3
FACE_PARALLEL = 20.0
FACE_SIGHT_GAP = 0.05
KITCHEN_OPEN = 1.5    # m, reported: a kitchen is attached to the living room by a door or this much opening
LIVING_R1 = 0.57      # reported: living room area over its minimum rotated rectangle below this
GAP_MIN = 1.0         # m2, facade F5: an unlabelled part of the plate counts from this area
WALL_OPEN = 0.25      # m, facade F5: the unlabelled plate is opened (shrunk, then grown) by this, so
                      # the wall network between drawn rooms, up to 0.5 m thick, is not a region
PROPORTION_TYPES = {"living", "bedroom"}
# Circulation: rules on each unit's room graph (unit_room_graph), not a calibrated value, one
# rule set at every rate. Public rooms are corridors, living rooms and dining rooms; bedrooms,
# bathrooms and kitchens are private, and a kitchen is never a through route (author decision,
# 2026-11-14, which replaces the graded and lenient circulation levels of 2026-10-15 and removes
# the hall-bedroom hub). Balconies and storerooms are unchecked end rooms (author decision,
# 2026-11-14).
PUBLIC_TYPES = {"corridor", "living", "dining"}
PRIVATE_TYPES = ("bedroom", "kitchen", "bathroom")
ENTRY_TYPES = ("corridor", "living")         # the entrance room preference, before other public rooms
UNCHECKED_TYPES = {"balcony", "storeroom"}
# Missing door, built flats only (L6, author decision, 2026-11-14): a room that breaks a
# circulation rule counts as reached when it shares an interior wall of at least WALL_LINK_LEN
# with a public room across a gap of at most WALL_LINK_GAP; such a flat is "door missing in the
# data", reported apart and never a pass. Two edges face when the sine of their angle is at most
# WALL_PARALLEL (agent judgment: about 10 degrees, the tolerance of the round 3 measurement), and
# links are added for at most WALL_ROUNDS rounds (agent judgment: a link can expose the next room
# behind it; six rounds is the round 3 measurement's bound, never reached there).
WALL_LINK_LEN = 0.80
WALL_LINK_GAP = 0.30
WALL_PARALLEL = 0.17
WALL_ROUNDS = 6
# Zurich kitchen floor (BBV I section 36 under the PBG, ruling 2026-10-15): every kitchen of a
# one-room unit (Swiss room count, zimmer(), below 2: one bedroom or living room at most) at
# least 4 m2, of any other unit at least 6 m2, boundary inclusive. Reported only: on the full
# list, counted at no rate set's level; the calibrated kitchen area threshold (PRACTICE_SETS
# "kitchen") is what grades. A September 2025 pre-draft proposes repealing the paragraph, so it
# is not a code ladder check.
KITCHEN_FLOOR = {"one-room": 4.0, "multi-room": 6.0}
ANGLE_TYPES = {"living", "bedroom", "kitchen"}
ANGLE_SIMPLIFY = 0.02  # m, rooms are simplified by this before their interior angles are read

# Practice thresholds, one set per refusal rate: each check is calibrated on the eligible built
# floors of the MSD v2 corpus to refuse that share of built units (unit-scoped checks) or of
# built floors (floor-scoped checks). Written with the realised per-check and joint refusals by
# corpus/calibrate_practice.py into practice_thresholds.json. Source: corpus run9 of 2026-10-16
# (run2 of 2026-10-14, the first calibration, gave the same values), 3,085 eligible built floors
# and 10,509 units, cores-given. A value below a lower bound (above
# the upper bound) is refused. Keys: prop, living and bedroom short over long side of the
# minimum rotated rectangle; kitchen and bath, m2, every kitchen and bathroom; align, floor share
# of room edge length within ALIGN_NEAR of a dominant direction; angle, degrees, smallest
# interior angle of every living room, bedroom and kitchen; corr_hi, floor public corridor area
# over plate area, upper bound; level, the level (RULE_LEVELS) at which the rules of RULE_LEVEL
# count, no number;
# bath_short, m, short side of the minimum rotated rectangle of each unit's largest bathroom
# (M2); kitchen_rect, every kitchen's area over its minimum rotated rectangle area (M3), added
# from practice-defects-2026-10-14.
PRACTICE_SETS = {
    0.05: {"prop": 0.42, "kitchen": 4.4, "bath": 1.4, "align": 0.896, "angle": 70.0, "corr_hi": 0.057,
           "level": "lenient", "bath_short": 1.39, "kitchen_rect": 0.825},
    0.02: {"prop": 0.37, "kitchen": 3.2, "bath": 1.2, "align": 0.732, "angle": 45.0, "corr_hi": 0.087,
           "level": "graded", "bath_short": 1.26, "kitchen_rect": 0.759},
}
# The graded rate (ruling 2026-10-14): 5 per cent per check refuses a third of built floors
# jointly, 2 per cent about one in seven; the 5 per cent set is kept for reporting.
PRACTICE_RATE = 0.02


# ---------------------------------------------------------------- shared rules

def zimmer(types):
    """Swiss room count: every bedroom and living room counts 1; a kitchen adds 0.5 once (a dining
    room adds nothing: author decision, 2026-11-18)."""
    c = Counter(types)
    n = c["bedroom"] + c["living"]
    if c["kitchen"]:
        n += 0.5
    return n


# ---------------------------------------------------------------- input

def first_json(text):
    dec = json.JSONDecoder()
    i = text.find("{")
    while i >= 0:
        try:
            obj, _ = dec.raw_decode(text, i)
            return obj
        except json.JSONDecodeError:
            i = text.find("{", i + 1)
    raise ValueError("no JSON object in the output")


def to_poly(obj):
    from shapely.geometry import Polygon
    if isinstance(obj, dict):
        ext, holes = obj.get("exterior"), obj.get("holes", [])
    else:
        ext, holes = obj, []
    if not isinstance(ext, list) or len(ext) < 3:
        raise ValueError("polygon needs at least 3 vertices")
    pts = [(float(p[0]), float(p[1])) for p in ext]
    hs = [[(float(p[0]), float(p[1])) for p in h] for h in holes]
    return Polygon(pts, hs)


def door_geom(d):
    """Thin rectangle and opening width of a door given as a segment or a polygon."""
    from shapely.geometry import LineString
    if "segment" in d:
        (x1, y1), (x2, y2) = d["segment"]
        seg = LineString([(float(x1), float(y1)), (float(x2), float(y2))])
        if seg.length <= 0:
            raise ValueError("door segment of zero length")
        return seg.buffer(DOOR_DEPTH / 2, cap_style="flat"), seg.length
    g = to_poly(d["polygon"])
    if not g.is_valid:
        g = g.buffer(0)
    xs = list(g.minimum_rotated_rectangle.exterior.coords)
    return g, max(math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2]))


def wall_poly(w):
    from shapely.geometry import LineString
    return LineString([w["a"], w["b"]]).buffer(w["thickness"] / 2, cap_style="flat")


def answer_to_output(ans, cond):
    out = {
        "units": [{"unit_index": u["unit_index"],
                   "rooms": [{"type": r["type"], "polygon": r["polygon"]} for r in u["rooms"]]}
                  for u in ans["units"]],
        "corridors": ans["corridors"],
        "doors": [{"kind": d["kind"], "polygon": d["polygon"]} for d in ans["doors"]],
    }
    return out


def parts(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon" and q.area > 0]


def mrr_sides(g):
    xs = list(g.minimum_rotated_rectangle.exterior.coords)
    return sorted([math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2])])


# ---------------------------------------------------------------- checks

class Fail(Exception):
    """A failed check. where lists the located elements the check failed on, each a dict
    {"element", "unit", "geom", "value", "threshold"} (geom a shapely geometry or None);
    evaluate() files it under keep["located"][check]. It never changes the verdict or detail."""

    def __init__(self, msg, where=None):
        super().__init__(msg)
        self.where = where or []


def at(element, unit=None, geom=None, value=None, threshold=None):
    return {"element": element, "unit": unit, "geom": geom, "value": value,
            "threshold": threshold}


class NotTriggered(Exception):
    pass


def short(probs, n=6):
    return "; ".join(probs[:n]) + (f" (+{len(probs) - n})" if len(probs) > n else "")


def check_parse(text, inst):
    sub = first_json(text)
    if not isinstance(sub, dict):
        raise Fail("top level is not an object")
    for k in ("units", "corridors", "doors"):
        if not isinstance(sub.get(k), list):
            raise Fail(f"missing list '{k}'")
    for u in sub["units"]:
        if not isinstance(u.get("rooms"), list) or not isinstance(u.get("unit_index"), int):
            raise Fail("a unit lacks unit_index or rooms")
        for r in u["rooms"]:
            if r.get("type") not in TYPES:
                raise Fail(f"unknown room type {r.get('type')!r}")
            try:
                r["_g"] = to_poly(r["polygon"])
            except Exception as e:  # noqa: BLE001
                raise Fail(f"unit {u['unit_index']} {r['type']}: bad polygon ({e})")
    try:
        sub["_corridors"] = [to_poly(c) for c in sub["corridors"]]
    except Exception as e:  # noqa: BLE001
        raise Fail(f"bad corridor polygon ({e})")
    for d in sub["doors"]:
        if d.get("kind") not in ("entrance", "room"):
            raise Fail(f"unknown door kind {d.get('kind')!r}")
        try:
            d["_g"], d["_w"] = door_geom(d)
        except Exception as e:  # noqa: BLE001
            raise Fail(f"bad door ({e})")
    # the walls the converter built (walls/walls.py): each a band with its stated thickness; an
    # answer with no "walls" list has no walls
    walls = sub.setdefault("walls", [])
    if not isinstance(walls, list):
        raise Fail("'walls' must be a list")
    for w in walls:
        t = w.get("thickness") if isinstance(w, dict) else None
        if isinstance(t, bool) or not isinstance(t, (int, float)) or not math.isfinite(t) or t < 0:
            raise Fail(f"wall {w.get('name') if isinstance(w, dict) else w!r}: bad thickness")
        try:
            g = to_poly(w["polygon"])
        except Exception as e:  # noqa: BLE001
            raise Fail(f"wall {w.get('name')}: bad polygon ({e})")
        # a band rounded to the answer grid can self-touch; only its area is read
        if not g.is_valid:
            import shapely
            g = shapely.make_valid(g)
        w["_g"] = g
    n_rooms = sum(len(u["rooms"]) for u in sub["units"])
    return sub, (f"{len(sub['units'])} units, {n_rooms} rooms, {len(sub['corridors'])} corridors, "
                 f"{len(sub['doors'])} doors, {len(walls)} wall bands")


def check_programme(sub, inst, F):
    want = {p["unit_index"]: p for p in inst["programme"]}
    got = {}
    for u in sub["units"]:
        if u["unit_index"] in got:
            raise Fail(f"unit {u['unit_index']} given twice")
        got[u["unit_index"]] = u
    if set(got) != set(want):
        raise Fail(f"unit indices {sorted(got)} != {sorted(want)}")
    probs, det, where = [], [], []
    for i in sorted(want):
        rooms = got[i]["rooms"]
        z = zimmer([r["type"] for r in rooms])
        net = sum(r["_g"].area for r in rooms if r["type"] != "balcony")
        tgt = want[i]["net_area"]
        dev = net / tgt - 1 if tgt > 0 else math.inf
        det.append(f"u{i} {z:g}/{want[i]['rooms']:g} {net:.1f}/{tgt} m2 ({dev:+.1%})")
        if z != want[i]["rooms"]:
            probs.append(f"unit {i}: {z:g} rooms, target {want[i]['rooms']:g}")
            where.append(at("room count", i, value=z, threshold=want[i]["rooms"]))
        if abs(dev) > PROG_TOL + 1e-9:
            probs.append(f"unit {i}: net {net:.1f} m2 vs target {tgt} m2 ({dev:+.1%})")
            where.append(at("net area", i, value=round(net, 2), threshold=tgt))
        if not any(r["type"] == "bathroom" for r in rooms):
            probs.append(f"unit {i}: no bathroom (BBV I s.9)")
            where.append(at("bathroom", i, value=0, threshold=1))
        # Every unit has a kitchen and a living room (author decision, 2026-11-18).
        for need in ("kitchen", "living"):
            if not any(r["type"] == need for r in rooms):
                probs.append(f"unit {i}: no {need}")
                where.append(at(need, i, value=0, threshold=1))
    if probs:
        raise Fail(short(probs) + " [" + ", ".join(det) + "]", where)
    return "rooms/target, net/target: " + ", ".join(det)


def spaces(sub):
    out = []
    for u in sub["units"]:
        for k, r in enumerate(u["rooms"]):
            out.append((f"u{u['unit_index']} {r['type']} #{k}", u["unit_index"], r["_g"]))
    for k, g in enumerate(sub["_corridors"]):
        out.append((f"corridor #{k}", None, g))
    return out


def check_admission(sub, inst, F):
    import shapely
    from shapely.strtree import STRtree
    sp = spaces(sub)
    probs, where = [], []
    for lab, u, g in sp:
        if not g.is_valid:
            probs.append(f"{lab} invalid ({shapely.is_valid_reason(g)})")
            where.append(at(f"{lab} invalid", u, g))
        elif g.area <= 0:
            probs.append(f"{lab} has zero area")
            where.append(at(f"{lab} zero area", u, g, 0.0, 0.0))
    if probs:
        raise Fail(short(probs), where)
    geoms = [g for _, _, g in sp]
    tree = STRtree(geoms)
    for i, g in enumerate(geoms):
        for j in tree.query(g):
            j = int(j)
            if j <= i:
                continue
            a = g.intersection(geoms[j]).area
            if a > AREA_TOL:
                probs.append(f"{sp[i][0]} overlaps {sp[j][0]} by {a:.2f} m2")
                where.append(at(f"{sp[i][0]} overlaps {sp[j][0]}", sp[i][1],
                                g.intersection(geoms[j]), round(a, 4), AREA_TOL))
    grown = F["outline"].buffer(OUTLINE_TOL, join_style="mitre")
    for lab, u, g in sp:
        a = g.difference(grown).area
        if a > AREA_TOL:
            probs.append(f"{lab} outside the outline by {a:.2f} m2")
            where.append(at(f"{lab} outside the outline", u, g.difference(grown), round(a, 4),
                            AREA_TOL))
        if inst["condition"] == "given" and F["cores_u"] is not None:
            a = g.intersection(F["cores_u"]).area
            if a > AREA_TOL:
                probs.append(f"{lab} overlaps a core by {a:.2f} m2")
                where.append(at(f"{lab} overlaps a core", u, g.intersection(F["cores_u"]),
                                round(a, 4), AREA_TOL))
    if probs:
        raise Fail(short(probs), where)
    return f"{len(sp)} polygons valid, disjoint, inside the outline" + (
        ", clear of the cores" if inst["condition"] == "given" else "")


def wall_credit(sub):
    """(credited wall area as a geometry or None, uncredited wall area in m2). The union U of
    the answer's wall bands is credited less its part thicker than the cap, the morphological
    opening of U at WALL_OPEN_R, so walls drawn side by side or overlapping cannot form a slab
    that hides floor, however they are drawn. A single band at or under WALL_MAX has an empty
    opening and is credited whole."""
    import shapely
    gs = [w["_g"] for w in sub.get("walls", [])]
    if not gs:
        return None, 0.0
    U = shapely.union_all(gs)
    thick = U.buffer(-WALL_OPEN_R).buffer(WALL_OPEN_R)
    if thick.is_empty:
        return U, 0.0
    cred = U.difference(thick)
    return cred, U.area - cred.area


def tiling_cover(sub, F, credit=None):
    """The covered part of the hole-filled outline: rooms, corridors, cores, doors and the
    credited wall area (wall_credit), exactly as drawn (no allowance). What is left is the floor
    no label claims and no wall of legal thickness fills."""
    import shapely
    cred = (credit or wall_credit(sub))[0]
    gs = [g for _, _, g in spaces(sub)] + list(F["core_g"]) + [d["_g"] for d in sub["doors"]]
    if cred is not None:
        gs.append(cred)
    return shapely.union_all(gs).intersection(F["outline"])


def check_wall_thickness(sub, inst, F):
    """No wall or facade band is thicker than WALL_MAX, each band tested alone, so the model is
    told which wall is too thick. It does not close walls stacked side by side or overlapping
    (each legal, together a slab); the tiling credit does, on the union (wall_credit)."""
    walls = sub.get("walls", [])
    if not walls:
        raise NotTriggered("no walls in the answer")
    thick = sorted({(w.get("name", "?"), w["thickness"]) for w in walls if w["thickness"] > WALL_MAX},
                   key=lambda nt: -nt[1])
    top = max(w["thickness"] for w in walls)
    if thick:
        raise Fail(f"{len(thick)} walls thicker than {WALL_MAX} m: "
                   + short([f"{n} {t:g} m" for n, t in thick]),
                   [at(n, None, None, t, WALL_MAX) for n, t in thick])
    return f"{len(walls)} wall bands, thickest {top:g} m (cap {WALL_MAX} m)"


def tiling(sub, F):
    """Share of the hole-filled outline covered (tiling_cover)."""
    return tiling_cover(sub, F).area / F["outline"].area


def check_tiling(sub, inst, F, keep):
    credit = wall_credit(sub)
    cov = tiling_cover(sub, F, credit)
    c = cov.area / F["outline"].area
    keep["coverage"] = round(c, 4)
    det = f"coverage {c:.4f} (hard {TILE_MIN}; sensitivity {TILE_SENS}: " \
          f"{'pass' if c >= TILE_SENS else 'fail'})"
    if credit[1] > 1e-4:
        det += (f"; {credit[1]:.2f} m2 of wall not credited: walls side by side or overlapping "
                f"there are thicker than {WALL_MAX} m together")
    if c < TILE_MIN:
        raise Fail(det, [at("uncovered plate", None, F["outline"].difference(cov), round(c, 4),
                            TILE_MIN)])
    return det


def unit_rooms(sub):
    return {u["unit_index"]: [(r["type"], r["_g"]) for r in u["rooms"]] for u in sub["units"]}


def unit_room_graph(rooms, doors):
    """The room graph of one unit: sorted edges (a, b), a < b, over indices into rooms (room
    geometries). Two rooms closer than OPEN are one open space; a door, buffered by
    ep.DOOR_BUF, joins every pair of rooms it intersects. Read by demising (one region) and
    circulation (the order of rooms from the entrance)."""
    n = len(rooms)
    E = {(a, b) for a in range(n) for b in range(a + 1, n) if rooms[a].distance(rooms[b]) < OPEN}
    for dg in doors:
        db = dg.buffer(ep.DOOR_BUF)
        hit = [a for a in range(n) if db.intersects(rooms[a])]
        E |= {(a, b) for x, a in enumerate(hit) for b in hit[x + 1:]}
    return sorted(E)


def typed_room_graph(rooms, doors):
    """unit_room_graph with a kind on each edge, for the link cells of a table rule set (tables.py):
    {(a, b): {"door": a door joins the two rooms, "open": the length (m) of a's boundary within OPEN
    of b, 0.0 when they lie OPEN or more apart}}. Its edges are exactly unit_room_graph's."""
    n = len(rooms)
    E = {(a, b): {"door": False, "open": round(rooms[a].boundary.intersection(rooms[b].buffer(OPEN)).length, 3)}
         for a in range(n) for b in range(a + 1, n) if rooms[a].distance(rooms[b]) < OPEN}
    for dg in doors:
        db = dg.buffer(ep.DOOR_BUF)
        hit = [a for a in range(n) if db.intersects(rooms[a])]
        for x, a in enumerate(hit):
            for b in hit[x + 1:]:
                E.setdefault((a, b), {"door": False, "open": 0.0})["door"] = True
    return dict(sorted(E.items()))


def check_demising(sub, inst, F):
    import shapely
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    UR = unit_rooms(sub)
    probs, where = [], []
    unions = {i: shapely.union_all([g for _, g in rs]) for i, rs in UR.items()}
    keys = sorted(unions)
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            dd = unions[keys[a]].distance(unions[keys[b]])
            if dd < WALL:
                probs.append(f"units {keys[a]} and {keys[b]} touch with no wall")
                where.append(at(f"units {keys[a]} and {keys[b]} touch", keys[a],
                                unions[keys[a]].buffer(WALL).intersection(unions[keys[b]]),
                                round(dd, 4), WALL))
    zone = F["zone_u"]
    for i in keys:
        if zone is not None:
            dd = unions[i].distance(zone)
            if dd < WALL:
                probs.append(f"unit {i} touches a corridor or core with no wall")
                where.append(at(f"unit {i} touches a corridor or core", i,
                                unions[i].buffer(WALL).intersection(zone), round(dd, 4), WALL))
    room_doors = [d["_g"] for d in sub["doors"] if d["kind"] == "room"]
    all_doors = [d["_g"] for d in sub["doors"]]
    for dg in room_doors:
        hit = [i for i in keys if dg.buffer(ep.DOOR_BUF).intersects(unions[i])]
        if len(hit) > 1:
            probs.append(f"a room door joins units {hit}")
            where.append(at(f"room door joining units {hit}", hit[0], dg))
    for i in keys:
        rs = [g for _, g in UR[i]]
        n = len(rs)
        if n == 0:
            continue
        E = unit_room_graph(rs, all_doors)
        Gm = coo_matrix(([1] * len(E), ([a for a, _ in E], [b for _, b in E])), shape=(n, n))
        k, lab = connected_components(Gm, directed=False)
        if k > 1:
            big = Counter(lab).most_common(1)[0][0]
            loose = [UR[i][a][0] for a in range(n) if lab[a] != big]
            probs.append(f"unit {i} is {k} regions (cut off: {', '.join(loose)})")
            for a in range(n):
                if lab[a] != big:
                    where.append(at(f"unit {i} {UR[i][a][0]} cut off", i, UR[i][a][1], k, 1))
    if probs:
        raise Fail(short(probs), where)
    return f"{len(keys)} units, each one region through its doors, separated by walls"


def entrance_map(sub):
    import shapely
    UR = unit_rooms(sub)
    unions = {i: shapely.union_all([g for _, g in rs]) for i, rs in UR.items()}
    m = {i: [] for i in unions}
    stray = 0
    for d in sub["doors"]:
        if d["kind"] != "entrance":
            continue
        hit = [i for i in unions if d["_g"].buffer(TOUCH).intersects(unions[i])]
        for i in hit:
            m[i].append(d)
        if not hit:
            stray += 1
    return m, stray


def check_access(sub, inst, F):
    m, stray = entrance_map(sub)
    probs, where = [], []
    cs = F["corr_stair_u"]
    for i, ds in sorted(m.items()):
        if len(ds) != 1:
            probs.append(f"unit {i} has {len(ds)} entrance doors")
            where += [at(f"unit {i} entrance door", i, d["_g"], len(ds), 1) for d in ds] or \
                [at(f"unit {i} without entrance door", i, None, 0, 1)]
            continue
        if cs is None or not ds[0]["_g"].buffer(TOUCH).intersects(cs):
            probs.append(f"unit {i} entrance door touches no corridor or staircase")
            where.append(at(f"unit {i} entrance door off corridor and stair", i, ds[0]["_g"]))
    if probs:
        raise Fail("; ".join(probs), where)
    return "one entrance door per unit, on a corridor or stair" + (
        f" ({stray} entrance doors touch no unit)" if stray else "")


def clear(d):
    return d["_w"] - FRAME


def check_entrance_width(sub, inst, F):
    m, _ = entrance_map(sub)
    ds = [d for v in m.values() for d in v]
    if not ds:
        raise Fail("no unit entrance door")
    bad = [f"{clear(d):.2f} m at ({d['_g'].centroid.x:.1f}, {d['_g'].centroid.y:.1f})"
           for d in ds if clear(d) < W_ENTRANCE - W_TOL]
    lo = min(clear(d) for d in ds)
    if bad:
        unit_of = {id(d): i for i, v in m.items() for d in v}
        raise Fail(f"{len(bad)} of {len(ds)} unit entrances below {W_ENTRANCE} m clear: "
                   + short(bad, 5) + f" (min {lo:.2f} m)",
                   [at("entrance door", unit_of[id(d)], d["_g"], round(clear(d), 3), W_ENTRANCE)
                    for d in ds if clear(d) < W_ENTRANCE - W_TOL])
    return f"{len(ds)} unit entrances, min clear {lo:.2f} m"


def check_room_door_width(sub, inst, F):
    ds = [d for d in sub["doors"] if d["kind"] == "room"]
    lo = min((clear(d) for d in ds), default=float("nan"))
    if inst["units"] <= ROOM_DOOR_UNITS:
        raise NotTriggered(f"{inst['units']} units <= {ROOM_DOOR_UNITS}: SIA 500 not triggered "
                           f"(min room door clear {lo:.2f} m, reported only)")
    bad = [f"{clear(d):.2f} m" for d in ds if clear(d) < W_ROOM - W_TOL]
    if bad:
        raise Fail(f"{len(bad)} room doors below {W_ROOM} m clear (min {lo:.2f} m)",
                   [at("room door", None, d["_g"], round(clear(d), 3), W_ROOM)
                    for d in ds if clear(d) < W_ROOM - W_TOL])
    return f"min room door clear {lo:.2f} m"


def public_parts(sub, F):
    """Public doors, the crossable connectors besides the elevators: every door, of either kind,
    that touches a corridor, staircase or elevator and no unit room. An entrance door touching
    no unit is a public door too: MSD labels the corridor-to-staircase door ENTRANCE_DOOR, and
    leaving it out cut 548 built units off their staircase (corridor width 0.00, run1)."""
    import shapely
    res_all = shapely.union_all([r["_g"] for u in sub["units"] for r in u["rooms"]])
    cse = shapely.union_all(sub["_corridors"] + F["stairs"] + F["elevators"])
    corr_doors = [d["_g"] for d in sub["doors"]
                  if d["_g"].buffer(ep.DOOR_BUF).intersects(cse)
                  and not d["_g"].buffer(ep.DOOR_BUF).intersects(res_all)]
    return corr_doors


def route_width(edoor, C, stairs, connectors):
    """Largest w (W_STEP grid) such that a disc of diameter w moves inside the corridor
    union C from the entrance door to a staircase; connectors (corridor doors, elevators)
    and staircases are crossed without a width condition. None when the door opens
    directly onto a staircase; 0 when no corridor route exists."""
    if any(edoor.distance(s) <= TOUCH for s in stairs):
        return None

    def ok(w):
        r = w / 2 - W_TOL / 2
        E = parts(C.buffer(-r, join_style="round")) if r > 0 else parts(C)
        reach = r + TOUCH
        nodes = [("c", g) for g in E] + [("k", g) for g in connectors] + [("s", g) for g in stairs]
        if not E:
            return False
        start = [k for k, (t, g) in enumerate(nodes) if t == "c" and g.distance(edoor) <= reach]
        seen, todo = set(start), list(start)
        while todo:
            a = todo.pop()
            ta, ga = nodes[a]
            if ta == "s":
                return True
            for b, (tb, gb) in enumerate(nodes):
                if b in seen:
                    continue
                lim = reach if "c" in (ta, tb) else TOUCH
                if ta == "c" and tb == "c":
                    continue
                if ga.distance(gb) <= lim:
                    seen.add(b); todo.append(b)
        return False
    if not ok(W_STEP):
        return 0.0
    lo, hi = 1, int(round(4.0 / W_STEP))
    if ok(hi * W_STEP):
        return hi * W_STEP
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid * W_STEP):
            lo = mid
        else:
            hi = mid
    return round(lo * W_STEP, 2)


def check_corridor_width(sub, inst, F, keep):
    import shapely
    m, _ = entrance_map(sub)
    if not sub["_corridors"]:
        if all(any(d["_g"].distance(s) <= TOUCH for s in F["stairs"]) for v in m.values() for d in v):
            return "no corridor: every entrance opens onto a staircase"
        raise Fail("no corridor polygon")
    C = shapely.union_all(sub["_corridors"])
    conn = public_parts(sub, F) + F["elevators"]
    res, probs, where = {}, [], []
    for i, ds in sorted(m.items()):
        if len(ds) != 1:
            continue
        w = route_width(ds[0]["_g"], C, F["stairs"], conn)
        res[i] = w
        if w is not None and w < W_CORRIDOR - W_TOL:
            probs.append(f"unit {i}: {w:.2f} m")
            where.append(at(f"unit {i} entrance door (route start)", i, ds[0]["_g"], w,
                            W_CORRIDOR))
    keep["corridor_width"] = res
    det = ", ".join(f"u{i} " + ("stair" if w is None else f"{w:.2f}") for i, w in res.items())
    if probs:
        raise Fail(f"route narrower than {W_CORRIDOR} m: " + "; ".join(probs) + f" [{det}]",
                   where)
    return f"route width per unit (m, {W_STEP} m steps): {det}"


def check_escape(sub, inst, F, cell, keep):
    """Egress-probe geodesic, indoor start points only, elevators crossable."""
    import numpy as np
    import shapely
    from scipy.sparse.csgraph import dijkstra
    UR = unit_rooms(sub)
    em, _ = entrance_map(sub)
    stairs = F["stairs"]
    if not stairs:
        raise Fail("no staircase on the floor")
    corridors = sub["_corridors"]
    elev = F["elevators"]
    cse = shapely.union_all(corridors + stairs + elev)
    corr_doors = [g.buffer(ep.DOOR_BUF) for g in public_parts(sub, F)]
    bx0, by0, bx1, by1 = F["outline"].bounds
    x0, y0 = bx0 - 2 * cell, by0 - 2 * cell
    nx = int(math.ceil((bx1 - x0) / cell)) + 2
    ny = int(math.ceil((by1 - y0) / cell)) + 2
    m_corr = ep.raster(corridors + elev + corr_doors, x0, y0, nx, ny, cell)
    stair_m = [ep.raster([s], x0, y0, nx, ny, cell) for s in stairs]
    m_st = np.zeros((ny, nx), bool)
    for s in stair_m:
        m_st |= s
    res, probs, where = {}, [], []
    for i, rs in sorted(UR.items()):
        rooms = [g for _, g in rs]
        ru = shapely.union_all(rooms)
        others = shapely.union_all([g for j, q in UR.items() if j != i for _, g in q]) \
            if len(UR) > 1 else None
        udoors = []
        for d in sub["doors"]:
            if d["kind"] != "room":
                continue
            db = d["_g"].buffer(ep.DOOR_BUF)
            if db.intersects(ru) and not db.intersects(cse) and not (
                    others is not None and db.intersects(others)):
                udoors.append(db)
        ed = [d["_g"].buffer(ep.DOOR_BUF) for d in em.get(i, [])]
        mask = ep.raster(rooms + udoors + ed, x0, y0, nx, ny, cell) | m_corr | m_st
        Gr, idx = ep.build_graph(mask, cell)
        indoor = shapely.union_all([g for t, g in rs if t != "balcony"])
        ux0, uy0, ux1, uy1 = indoor.bounds
        SX, SY = np.meshgrid(np.arange(ux0 + ep.SAMPLE / 2, ux1, ep.SAMPLE),
                             np.arange(uy0 + ep.SAMPLE / 2, uy1, ep.SAMPLE))
        SX, SY = SX.ravel(), SY.ravel()
        shapely.prepare(indoor)
        ins = shapely.contains_xy(indoor, SX, SY)
        SX, SY = SX[ins], SY[ins]
        ci = np.clip(((SX - x0) / cell).astype(int), 0, nx - 1)
        cj = np.clip(((SY - y0) / cell).astype(int), 0, ny - 1)
        sidx = idx[cj, ci]
        valid = sidx >= 0
        per = []
        for sm in stair_m:
            src = idx[sm & mask]
            src = src[src >= 0]
            if len(src) == 0:
                continue
            dist = dijkstra(Gr, directed=False, indices=src, min_only=True)
            ds = np.where(valid, dist[np.where(valid, sidx, 0)], np.inf)
            if np.isfinite(ds).any():
                per.append(ds)
        if not per:
            probs.append(f"unit {i}: no staircase reachable")
            where += [at(f"unit {i} entrance door, no staircase reachable", i, d["_g"], None,
                         LIMIT_ONE) for d in em.get(i, [])] or \
                [at(f"unit {i}, no staircase reachable", i, None, None, LIMIT_ONE)]
            res[i] = {"length": None, "stairs": 0}
            continue
        D = np.vstack(per)
        near = D.min(axis=0)
        fin = np.isfinite(near)
        k = int(np.argmax(np.where(fin, near, -1)))
        L = float(near[k])
        lim = LIMIT_ONE if len(per) == 1 else LIMIT_TWO
        res[i] = {"length": round(L, 2), "stairs": len(per), "limit": lim,
                  "samples": int(len(SX)), "unreached": int((~fin).sum()),
                  "worst": [round(float(SX[k]), 2), round(float(SY[k]), 2)]}
        if L > lim:
            probs.append(f"unit {i}: {L:.2f} m > {lim:.0f} m ({len(per)} stair)")
            where.append(at(f"unit {i} farthest start point", i,
                            shapely.Point(float(SX[k]), float(SY[k])), round(L, 2), lim))
    keep["escape"] = res
    det = ", ".join(f"u{i} {r['length']}" + (f"/{r['limit']:.0f}" if r.get("limit") else "")
                    + (f" ({r['unreached']} pts unreached)" if r.get("unreached") else "")
                    for i, r in sorted(res.items()))
    if probs:
        raise Fail("; ".join(probs) + f" [{det}]", where)
    return f"longest indoor route per unit (m/limit): {det}"


def check_exits(sub, inst, F, keep):
    need = 1 if inst["plate_area"] <= EXIT_AREA else 2
    res = keep.get("escape", {})
    got = {i: r["stairs"] for i, r in res.items()}
    bad = [f"unit {i} reaches {n}" for i, n in sorted(got.items()) if n < need]
    det = f"plate {inst['plate_area']:.0f} m2 needs {need}; stairs reached per unit " + \
          ", ".join(f"u{i} {n}" for i, n in sorted(got.items()))
    if bad:
        raise Fail("; ".join(bad) + f" [{det}]",
                   [at(f"unit {i} staircases reached", i, None, n, need)
                    for i, n in sorted(got.items()) if n < need])
    return det


def check_room_area(sub, inst, F):
    probs, lo, where = [], math.inf, []
    for u in sub["units"]:
        for r in u["rooms"]:
            if r["type"] in HABITABLE:
                a = r["_g"].area
                lo = min(lo, a)
                if a < MIN_AREA - 0.005:
                    probs.append(f"unit {u['unit_index']} {r['type']} {a:.2f} m2")
                    where.append(at(f"unit {u['unit_index']} {r['type']}", u["unit_index"],
                                    r["_g"], round(a, 3), MIN_AREA))
    if probs:
        raise Fail(f"{len(probs)} below {MIN_AREA:g} m2: " + short(probs), where)
    return f"smallest bedroom or living room {lo:.2f} m2"


def check_window(sub, inst, F):
    """Rule 13: a room passes on the outline ring within WIN_TOL (mitre) of it or on its own
    balcony's boundary (the proxy of v1), or else on its F5 facade (facade_lines) of at least
    WIN_LEN: F5 only adds credit (ruling 2026-11-07)."""
    ring = F["outline"].exterior
    lines = facade_of(sub, F)
    probs, where, n5 = [], [], 0
    for u in sub["units"]:
        balc = [r["_g"] for r in u["rooms"] if r["type"] == "balcony"]
        for r in u["rooms"]:
            if r["type"] not in HABITABLE:
                continue
            zone = r["_g"].buffer(WIN_TOL, join_style="mitre")
            L = ring.intersection(zone).length
            Lb = sum(b.exterior.intersection(zone).length for b in balc)
            if L < WIN_LEN and Lb < WIN_LEN:
                if facade_segments(r["_g"], lines)[1] >= WIN_LEN:
                    n5 += 1
                    continue
                probs.append(f"unit {u['unit_index']} {r['type']} ({L:.2f} m on outline)")
                where.append(at(f"unit {u['unit_index']} {r['type']}", u["unit_index"],
                                r["_g"], round(max(L, Lb), 3), WIN_LEN))
    if probs:
        raise Fail(f"{len(probs)} without {WIN_LEN:g} m of exterior wall: " + short(probs),
                   where)
    tail = f" ({n5} on the F5 facade only)" if n5 else ""
    return f"every bedroom and living room has {WIN_LEN:g} m of exterior wall or own balcony" + tail


# ---------------------------------------------------------------- held-out measures

def edge_dirs(g):
    """(direction in degrees modulo 90, length) of every polygon edge, collinear vertices merged."""
    out = []
    for q in parts(g.simplify(0) if g is not None else None):
        for ring in [q.exterior, *q.interiors]:
            xs = list(ring.coords)
            for (x1, y1), (x2, y2) in zip(xs, xs[1:]):
                n = math.hypot(x2 - x1, y2 - y1)
                if n > 0:
                    out.append((math.degrees(math.atan2(y2 - y1, x2 - x1)) % 90.0, n))
    return out


def ang90(a, b):
    d = abs(a - b) % 90.0
    return min(d, 90.0 - d)


def dominant_dirs(outline):
    """Length-weighted principal edge directions of the outline, modulo 90 degrees: the
    heaviest unassigned direction seeds a cluster of every direction within ALIGN_CLUSTER,
    the cluster direction is its length-weighted circular mean, and clusters carrying at
    least ALIGN_KEEP of the outline length are kept. Returns (direction, length share)."""
    es = sorted(edge_dirs(outline), key=lambda e: -e[1])
    total = sum(n for _, n in es)
    left, dirs = es, []
    while left:
        seed = left[0][0]
        mem = [e for e in left if ang90(e[0], seed) <= ALIGN_CLUSTER]
        left = [e for e in left if ang90(e[0], seed) > ALIGN_CLUSTER]
        w = sum(n for _, n in mem)
        c = sum(n * math.cos(math.radians(4 * a)) for a, n in mem)
        s = sum(n * math.sin(math.radians(4 * a)) for a, n in mem)
        if w >= ALIGN_KEEP * total:
            dirs.append((round(math.degrees(math.atan2(s, c)) / 4 % 90.0, 2), round(w / total, 3)))
    return dirs


def alignment(geoms, dirs):
    """Length-weighted mean angular distance (degrees) of edges longer than ALIGN_MIN_EDGE to
    the nearest dominant direction, and the share of that length within ALIGN_NEAR."""
    es = [(min(ang90(a, d) for d, _ in dirs), n) for g in geoms for a, n in edge_dirs(g)
          if n > ALIGN_MIN_EDGE]
    tot = sum(n for _, n in es)
    if not es or tot <= 0:
        return {"mean_deg": None, "share_within_2": None, "edge_length": 0.0}
    return {"mean_deg": round(sum(d * n for d, n in es) / tot, 2),
            "share_within_2": round(sum(n for d, n in es if d <= ALIGN_NEAR) / tot, 3),
            "edge_length": round(tot, 1)}


def edge_alignment(sub, outline):
    """Edge alignment to the plate for unit rooms (every room type) and public corridors."""
    dirs = dominant_dirs(outline)
    rooms = [r["_g"] for u in sub["units"] for r in u["rooms"]]
    return {"dominant_dirs": dirs, "rooms": alignment(rooms, dirs),
            "corridors": alignment(sub["_corridors"], dirs)}


def held_out(sub, inst, F, keep):
    """Held-out measures of the output alone."""
    plate = F["outline"].area
    net = sum(r["_g"].area for u in sub["units"] for r in u["rooms"] if r["type"] != "balcony")
    corr = sum(g.area for g in sub["_corridors"])
    ratios = []
    for u in sub["units"]:
        for r in u["rooms"]:
            if r["type"] in HABITABLE and r["_g"].area > 0:
                s = mrr_sides(r["_g"])
                ratios.append(s[0] / s[1] if s[1] > 0 else 0.0)
    cov = keep.get("coverage")
    if cov is None:
        try:
            cov = round(tiling(sub, F), 4)
        except Exception:  # noqa: BLE001
            cov = None
    return {"coverage": cov,
            "net_to_gross": round(net / plate, 4),
            "corridor_share": round(corr / plate, 4),
            "proportion_min": round(min(ratios), 3) if ratios else None,
            "proportion_share_below_0.5": round(sum(x < PROPORTION for x in ratios) / len(ratios), 3)
            if ratios else None,
            "edge_alignment": edge_alignment(sub, F["outline"])}


# ---------------------------------------------------------------- practice tier

def min_interior_angle(g):
    """Smallest interior angle (degrees) over the exterior rings of g, after simplification
    by ANGLE_SIMPLIFY; reflex vertices count with their interior angle above 180."""
    from shapely.geometry.polygon import orient
    lo = 180.0
    for q in parts(g.simplify(ANGLE_SIMPLIFY)):
        xs = list(orient(q, 1.0).exterior.coords)[:-1]
        n = len(xs)
        for k in range(n):
            (x0, y0), (x1, y1), (x2, y2) = xs[k - 1], xs[k], xs[(k + 1) % n]
            a = (math.degrees(math.atan2(y0 - y1, x0 - x1) - math.atan2(y2 - y1, x2 - x1))) % 360.0
            lo = min(lo, a)
    return lo


def circ_graph(rooms, doors, entrance):
    """The in-unit room graph the circulation rules walk: (types, adjacency, public flags,
    entrance room index). rooms: [(type, geometry)] of the unit; doors: every door geometry of
    the floor; entrance: the unit's one entrance door geometry. Edges are unit_room_graph's. The
    entrance room is the room the entrance door touches (TOUCH): a corridor first, then a living
    room, then any other public room, then the first; None when it touches no room."""
    n = len(rooms)
    typ = [t for t, _ in rooms]
    adj = {a: set() for a in range(n)}
    for a, b in unit_room_graph([g for _, g in rooms], doors):
        adj[a].add(b); adj[b].add(a)
    pub = [typ[a] in PUBLIC_TYPES for a in range(n)]
    eb = entrance.buffer(TOUCH)
    at = [a for a in range(n) if eb.intersects(rooms[a][1])]
    entry = (next((a for t in ENTRY_TYPES for a in at if typ[a] == t),
                  next((a for a in at if pub[a]), at[0])) if at else None)
    return typ, adj, pub, entry


def circ_breaks(typ, adj, entry):
    """The circulation rules broken by one unit's room graph (circ_graph), one entry per break,
    empty when it passes: {"rule": 1, "room": entrance room type, "index": i}, room and index
    None when the entrance door touches no room; {"rule": 2, "room": type, "index": i, "via":
    sorted private types}, via the private types any one of which, opened as a through route,
    reaches the room (empty when no single type does, "no path" when no route at all does).
    Rules (author decision, 2026-11-14): (1) the entrance opens into a public room; (2) every
    room other than a balcony or storeroom is reached from the entrance room along a path whose
    interior rooms are public, so two public rooms joined only through a private room, a bedroom
    reached only through another bedroom and a kitchen used as a through route all break it, and
    a private room that touches two public rooms passes as an end room; (3) a bathroom reached
    only through a bedroom is exempt when the unit has another bathroom that passes rule 2 (en
    suite), and so is one reached through a bathroom on that way (a WC behind an en suite or
    hall bathroom; agent judgment: the round 1 measurement shown to the first author let every second
    bathroom pass unless it sat behind the kitchen). A bathroom behind the kitchen is never
    exempt (rule 10 of 2026-11-07)."""
    if entry is None:
        return [{"rule": 1, "room": None, "index": None}]
    n = len(typ)
    broken = []
    if typ[entry] not in PUBLIC_TYPES:
        broken.append({"rule": 1, "room": typ[entry], "index": entry})

    def walk(through):
        seen, todo = {entry}, [entry]
        while todo:
            x = todo.pop()
            if x != entry and not through(x):
                continue
            for y in adj[x] - seen:
                seen.add(y); todo.append(y)
        return seen
    seen = walk(lambda x: typ[x] in PUBLIC_TYPES)
    late = [a for a in range(n) if a not in seen and typ[a] not in UNCHECKED_TYPES]
    if not late:
        return broken
    by = {T: walk(lambda x, T=T: typ[x] in PUBLIC_TYPES or typ[x] == T) for T in PRIVATE_TYPES}
    anyway = walk(lambda x: True)
    suite = walk(lambda x: typ[x] in PUBLIC_TYPES or typ[x] in ("bedroom", "bathroom"))
    guest = any(typ[a] == "bathroom" and a in seen for a in range(n))
    for a in late:
        via = sorted(T for T in PRIVATE_TYPES if a in by[T])
        if typ[a] == "bathroom" and a in suite and guest:
            continue
        broken.append({"rule": 2, "room": typ[a], "index": a,
                       "via": via if via or a in anyway else "no path"})
    return broken


def circulation(rooms, doors, entrance):
    """The circulation breaks of one unit (circ_breaks on circ_graph). rooms: [(type, geometry)]
    of the unit; doors: every door geometry of the floor; entrance: the unit's one entrance door
    geometry."""
    typ, adj, _pub, entry = circ_graph(rooms, doors, entrance)
    return circ_breaks(typ, adj, entry)


def _edges(p):
    rs = [p.exterior, *p.interiors] if p.geom_type == "Polygon" else [
        r for q in p.geoms for r in [q.exterior, *q.interiors]]
    out = []
    for r in rs:
        c = list(r.coords)
        out += [(c[i], c[i + 1]) for i in range(len(c) - 1) if math.dist(c[i], c[i + 1]) > 1e-6]
    return out


def facing(p, q, d=WALL_LINK_GAP):
    """Length of p's boundary that faces a parallel edge of q (WALL_PARALLEL) across a gap of at
    most d."""
    qs = _edges(q)
    tot = 0.0
    for (ax, ay), (bx, by) in _edges(p):
        ln = math.dist((ax, ay), (bx, by))
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        iv = []
        for (cx, cy), (ex, ey) in qs:
            m = math.dist((cx, cy), (ex, ey))
            vx, vy = (ex - cx) / m, (ey - cy) / m
            if abs(ux * vy - uy * vx) > WALL_PARALLEL:
                continue
            mx, my = (cx + ex) / 2 - ax, (cy + ey) / 2 - ay
            if abs(mx * (-uy) + my * ux) > d:
                continue
            t1 = (cx - ax) * ux + (cy - ay) * uy
            t2 = (ex - ax) * ux + (ey - ay) * uy
            lo, hi = max(0.0, min(t1, t2)), min(ln, max(t1, t2))
            if hi - lo > 1e-3:
                iv.append((lo, hi))
        iv.sort()
        merged = []
        for lo, hi in iv:
            if merged and lo <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], hi)
            else:
                merged.append([lo, hi])
        tot += sum(hi - lo for lo, hi in merged)
    return round(tot, 3)


def missing_doors(rooms, doors, entrance):
    """L6 (author decision, 2026-11-14), read for built flats only: {"links": [[a, b, length]],
    "after": breaks} where each link joins a room with a rule 2 break to a public room it shares
    a wall of at least WALL_LINK_LEN with across at most WALL_LINK_GAP (the longest such wall per
    room, per round), and after is circ_breaks on the graph with the links; None when the unit
    has no rule 2 break."""
    typ, adj, _pub, entry = circ_graph(rooms, doors, entrance)
    br = circ_breaks(typ, adj, entry)
    if not any(e["rule"] == 2 for e in br):
        return None
    adj = {a: set(s) for a, s in adj.items()}
    gs = [g for _, g in rooms]
    wall = {}
    links = []
    for _ in range(WALL_ROUNDS):
        new = {}
        for e in br:
            if e["rule"] != 2:
                continue
            r = e["index"]
            best = None
            for o in range(len(gs)):
                if o == r or o in adj[r] or typ[o] not in PUBLIC_TYPES:
                    continue
                k = (min(r, o), max(r, o))
                if k not in wall:
                    wall[k] = (min(facing(gs[r], gs[o]), facing(gs[o], gs[r]))
                               if gs[r].distance(gs[o]) <= WALL_LINK_GAP else 0.0)
                if wall[k] >= WALL_LINK_LEN and (best is None or wall[k] > best[2]):
                    best = (r, o, wall[k])
            if best:
                new[(min(r, best[1]), max(r, best[1]))] = best[2]
        if not new:
            break
        for (a, b), ln in sorted(new.items()):
            adj[a].add(b); adj[b].add(a)
            links.append([a, b, ln])
        br = circ_breaks(typ, adj, entry)
    return {"links": links, "after": br}


def built_circulation(u):
    """The circulation outcome of one built unit (author decision, 2026-11-14): None when not
    checked (no single entrance door), "pass", "door missing"
    (L6: the missing-door links clear every break; reported apart, never a pass) or "fail".
    u: the unit's practice_values entry."""
    if u.get("circulation") is None:
        return None
    if not u["circulation"]:
        return "pass"
    md = u.get("circulation_doors")
    if md and md["links"] and not md["after"]:
        return "door missing"
    return "fail"


def circ_text(e):
    if e["rule"] == 1:
        return (f"entrance opens into {e['room']} #{e['index']}" if e["room"] is not None
                else "entrance door touches no room")
    if e["via"] == "no path":
        return f"{e['room']} #{e['index']} has no door path"
    if not e["via"]:
        return f"{e['room']} #{e['index']} reached only through more than one kind of private room"
    return f"{e['room']} #{e['index']} reached only through {' or '.join(e['via'])}"


def inscribed_width(g):
    """Diameter (m) of the largest circle inside a room polygon (the largest over its parts)."""
    import shapely
    return max(2 * shapely.maximum_inscribed_circle(p).length for p in parts(g))


def corridor_values(rooms):
    """The in-unit corridor values of one unit: the largest inscribed width of its rooms typed
    corridor, and their summed area over the unit's net area (every room but balconies, as
    check_programme). Both None where the unit has no room typed corridor. Reported, never
    graded: they are the input of the distributional corridor signal (ruling of 2026-10-16; corpus/RESULTS.md, "Corridor width in the built stock"), since the corridors the
    design review marks as oversized sit inside the built distribution. rooms: [(type, geometry)]
    of the unit, empty rooms dropped."""
    cor = [g for t, g in rooms if t == "corridor"]
    if not cor:
        return None, None
    net = sum(g.area for t, g in rooms if t != "balcony")
    return (max(inscribed_width(g) for g in cor),
            sum(g.area for g in cor) / net if net > 0 else None)


# ---------------------------------------------------------------- practice geometry (rules of 2026-11-07)

# Rule 1, exposed corner
CLOSE = 0.25        # m, the room union is closed by this (grown, then shrunk, mitre joins) so
#                     interior walls up to 2 CLOSE thick do not split it
CORNER_STEP = 0.3   # m, the corner point is moved this far inward along its bisector to find
#                     the room that holds it
CONVEX_MAX = 175.0  # degrees, a turn of the union boundary to an interior angle below this is convex
EDGE_ANG = 10.0     # degrees, an edge on the outline runs within this of the nearest outline edge
EDGE_MIN = WIN_LEN   # m, an edge shorter than this is not a wall on the outline
JOG_MAX = 2.5       # m, round 3: edges shorter than EDGE_MIN between two walls on the outline, up
#                     to this total length and each within the outline tight zone, are a wall jog,
#                     a step or a chamfer of the corner, not a break in it (floor 23769 unit 0:
#                     2.26 m of chamfer and step between the two walls); round 4: an edge between
#                     them running within EDGE_ANG of either wall is wall, not jog, and does not
#                     count toward this (floor 5389 unit 0: 1.95 m of the balcony end and the
#                     merged wall strip run along the second wall, 3.24 m of gap in all)
# Rule 1, variant C (round 2)
MERGE_EDGE = 2.0    # m, a balcony sharing this much edge with a living room is merged with it
MERGE_TOL = 0.7     # m, the wall between them: the edge is the balcony boundary within this of
#                     the living room, projected onto the living room's edges (round 3, from 0.5:
#                     floor 7358 unit 4 has a 0.54 m wall); the wall strip is merged as well
CORNER_OBLIQUE = 15.0  # degrees, a corner whose interior angle is further than this from 90
#                        does not count
# Rule 1, variant D (round 4, the owner's ruling on floor 2174 unit 3: "A true corner is one
# where both sides' entire lengths are facing toward the exterior.")
TRUE_TOL = 0.3      # m, of each side's length may face no outline (wall thickness at the far end)
TRUE_BAND = 0.5     # m, a room vertex this near a wall's line belongs to that side of the room
TRUE_STEP = 0.1     # m, sample spacing along each side
# Facade variant F4 and daylight reach
GALLERY_MIN = 3.0   # m, F4: a public corridor with this much outline along it (tight zone) ...
GALLERY_SHARE = 0.5  # ... and this share of its long side is an access gallery
CONVEX_TOL = 0.01   # a room within this share of its convex hull area is read as convex
REACH_STEP = 0.5    # m, facade sample spacing and room grid pitch on the non-convex path
SEE_TOL = 0.01      # m, a sight segment must lie in the room grown by this
FACADE_IN = 0.001   # m, the facade zone of an edge starts this far inside the room, so a source line
                    # lying on the edge itself (a plate gap or balcony drawn flush) counts, not on
                    # floating-point noise (landing check on run9, 2026-11-07)


def _unit(v):
    n = math.hypot(*v)
    return (v[0] / n, v[1] / n) if n > 0 else (0.0, 0.0)


def _dir_diff(u, v):
    """Angle (degrees, 0 to 90) between two undirected directions."""
    c = abs(u[0] * v[0] + u[1] * v[1])
    return math.degrees(math.acos(min(1.0, c)))


def _ring_segments(poly):
    xs = list(poly.exterior.coords)
    return [(xs[i], xs[i + 1]) for i in range(len(xs) - 1) if math.dist(xs[i], xs[i + 1]) > 0]


def exposed_corners(rooms, outline, with_dirs=False):
    """The exposed corners of one unit: [(x, y, room index, by, interior angle in degrees)], by "in"
    when the corner point moved CORNER_STEP inward lies in a room, "near" when the nearest room
    was taken. The union is of every room but balconies, closed by CLOSE and simplified by
    grade.ANGLE_SIMPLIFY. A wall on the outline is an edge of the union at least EDGE_MIN long,
    every point within grade.WIN_TOL of the outline ring, and within EDGE_ANG of the direction of
    the outline edge nearest its midpoint. A corner is two walls on the outline that follow each
    other along the union boundary, with nothing between them or only edges shorter than EDGE_MIN,
    each within grade.WIN_TOL of the outline ring, of at most JOG_MAX in total (round 3: a wall
    jog, a step or a chamfer, floor 23769 unit 0), turning
    convex to an interior angle below CONVEX_MAX; the corner point is where the two walls' lines
    meet. Round 4: gap edges within EDGE_ANG of either wall are wall and do not count toward
    JOG_MAX. with_dirs: each corner also carries the two unit directions pointing away from the
    corner point along its walls."""
    import shapely
    from shapely.geometry import LineString, Point
    from shapely.geometry.polygon import orient
    idx = [i for i, (t, g) in enumerate(rooms) if t != "balcony" and g.area > 0]
    if not idx:
        return []
    U = shapely.union_all([rooms[i][1].buffer(CLOSE, join_style="mitre") for i in idx])
    U = U.buffer(-CLOSE, join_style="mitre")
    ring = outline.exterior
    zone = ring.buffer(WIN_TOL)
    osegs = [(LineString([a, b]), _unit((b[0] - a[0], b[1] - a[1]))) for a, b in _ring_segments(outline)]

    def on_outline(a, b):
        s = LineString([a, b])
        if s.difference(zone).length > 1e-6:
            return False
        mid = s.interpolate(0.5, normalized=True)
        _, d = min(osegs, key=lambda o: o[0].distance(mid))
        return _dir_diff(_unit((b[0] - a[0], b[1] - a[1])), d) <= EDGE_ANG

    out = []
    for p in parts(U):
        p = p.simplify(ANGLE_SIMPLIFY)
        if p.is_empty or p.geom_type != "Polygon":
            continue
        p = orient(p, 1.0)
        xs = list(p.exterior.coords)[:-1]
        n = len(xs)
        E = [(xs[k], xs[(k + 1) % n]) for k in range(n)]
        long_ = [k for k in range(n) if math.dist(*E[k]) >= EDGE_MIN]
        if len(long_) < 2:
            continue
        for m, k in enumerate(long_):
            j = long_[(m + 1) % len(long_)]
            gap = [(k + 1 + t) % n for t in range((j - k - 1) % n)]
            (a0, a1), (b0, b1) = E[k], E[j]
            u, v = _unit((a1[0] - a0[0], a1[1] - a0[1])), _unit((b1[0] - b0[0], b1[1] - b0[1]))

            def jog(t):
                d = _unit((E[t][1][0] - E[t][0][0], E[t][1][1] - E[t][0][1]))
                return min(_dir_diff(d, u), _dir_diff(d, v)) > EDGE_ANG
            if sum(math.dist(*E[t]) for t in gap if jog(t)) > JOG_MAX or any(
                    LineString(E[t]).difference(zone).length > 1e-6 for t in gap):
                continue
            cross = u[0] * v[1] - u[1] * v[0]
            turn = math.degrees(math.atan2(cross, u[0] * v[0] + u[1] * v[1]))
            ang = 180.0 - turn
            if cross <= 0 or ang >= CONVEX_MAX:  # cross 0: straight on or a full reversal
                continue
            if not (on_outline(a0, a1) and on_outline(b0, b1)):
                continue
            # the corner point: where the two walls' lines meet
            den = u[0] * v[1] - u[1] * v[0]
            tt = ((b0[0] - a0[0]) * v[1] - (b0[1] - a0[1]) * v[0]) / den
            c = (a0[0] + tt * u[0], a0[1] + tt * u[1])
            bis = _unit((-u[0] + v[0], -u[1] + v[1]))
            q = Point(c[0] + CORNER_STEP * bis[0], c[1] + CORNER_STEP * bis[1])
            hit = [i for i in idx if rooms[i][1].contains(q)]
            dirs = ((((-u[0], -u[1]), v),) if with_dirs else ())
            if hit:
                out.append((c[0], c[1], hit[0], "in", ang) + dirs)
            else:
                out.append((c[0], c[1], min(idx, key=lambda i: rooms[i][1].distance(q)), "near", ang)
                           + dirs)
    return out


def true_corner(rs, c, outline):
    """Rule 1 variant D, the owner's ruling: a corner c (exposed_corners with_dirs) is true for
    the room holding it when both sides of that room meeting at the corner face the outline
    along their entire length. The room is the holder, or every living-typed room of rs together
    when the holder is living (the living room with its merged balcony and wall strip). A side
    runs from the corner point along a wall's direction to the furthest room vertex within
    TRUE_BAND of the wall's line; it is sampled every TRUE_STEP and a sample faces the outline
    when the segment from it outward, square to the side, of length grade.WIN_TOL meets the
    outline ring. At most TRUE_TOL of each side may face nothing."""
    import shapely
    from shapely.geometry import LineString
    x, y, i, _by, _a, (wa, wb) = c
    H = (shapely.union_all([g for t, g in rs if t == "living" and g.area > 0])
         if rs[i][0] == "living" else rs[i][1])
    pts = [p for q in parts(H) for p in q.exterior.coords]
    ring = outline.exterior
    for w, o in ((wa, wb), (wb, wa)):
        nx, ny = -w[1], w[0]
        if nx * o[0] + ny * o[1] > 0:
            nx, ny = -nx, -ny
        side = [(p[0] - x) * w[0] + (p[1] - y) * w[1] for p in pts
                if abs((p[0] - x) * nx + (p[1] - y) * ny) <= TRUE_BAND]
        L = max(side, default=0.0)
        ts = [TRUE_STEP * (k + 0.5) for k in range(int(L / TRUE_STEP))]
        rays = [LineString([(x + t * w[0] - 0.05 * nx, y + t * w[1] - 0.05 * ny),
                            (x + t * w[0] + WIN_TOL * nx, y + t * w[1] + WIN_TOL * ny)]) for t in ts]
        miss = TRUE_STEP * int((~shapely.intersects(rays, ring)).sum()) if rays else 0.0
        if miss > TRUE_TOL:
            return False
    return True


def corners_c(rooms, outline, merge_edge=MERGE_EDGE, true=False):
    """Rule 1 variant C, the owner's amendment: the living room holds at least one exposed
    corner. A balcony sharing at least merge_edge of edge with a living room (facade_variants with
    the balcony boundary as the only source, tol MERGE_TOL) is merged with it first: typed living,
    with the wall strip between them (the balcony and the living room each grown by MERGE_TOL,
    intersected, and clipped to the outline), it joins the room union. Round 5: unclipped, the
    strip ran up to MERGE_TOL past the facade where the junction meets it, and that overshoot
    became a corner wall outside the outline (floors 2162 unit 1, 13569 unit 1) or filled the
    notch beside a balcony bay (floor 51662 unit 0). A corner whose interior angle lies outside 90 plus or
    minus CORNER_OBLIQUE does not count; a unit with no counting corner passes, and so does a
    unit with no living room (round 3: the rule names the living room). Returns (verdict, corners
    on the merged rooms, the merged rooms, the merged balcony indices). true (variant D, round 4):
    a corner counts only when it is also a true corner (true_corner) of the room holding it, and
    each corner carries that flag as a sixth element."""
    liv = [i for i, (t, g) in enumerate(rooms) if t == "living" and g.area > 0]
    merged, rs = [], list(rooms)
    for j, (t, b) in enumerate(rooms):
        if t != "balcony" or b.area <= 0 or not liv:
            continue
        sh = [(sum(math.dist(p, q) for p, q in facade_variants(rooms[i][1], [[b.exterior]],
                                                                tol=MERGE_TOL)[0]), i) for i in liv]
        shared, i = max(sh)
        if shared >= merge_edge:
            merged.append(j)
            g = rooms[i][1]
            wall = b.buffer(MERGE_TOL, join_style="mitre").intersection(
                g.buffer(MERGE_TOL, join_style="mitre")).intersection(outline)
            rs[j] = ("living", b.union(wall))
    cs = exposed_corners(rs, outline, with_dirs=true)
    if true:
        cs = [c[:5] + (abs(c[4] - 90) <= CORNER_OBLIQUE and true_corner(rs, c, outline),) for c in cs]
        q = [c for c in cs if c[5]]
    else:
        q = [c for c in cs if abs(c[4] - 90) <= CORNER_OBLIQUE]
    ok = (not liv) or (not q) or any(rs[c[2]][0] == "living" for c in q)
    return ok, cs, rs, merged


def tight_zone(g, tol=WIN_TOL):
    """The room grown outward by tol across each of its edges, without the corner extensions a
    mitre buffer adds: the room and, for every exterior edge, the rectangle swept tol along its
    outward normal."""
    import shapely
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    pieces = []
    for p in parts(g):
        p = orient(p, 1.0)
        pieces.append(p)
        for a, b in _ring_segments(p):
            d = _unit((b[0] - a[0], b[1] - a[1]))
            nx, ny = d[1], -d[0]   # outward normal of a counter-clockwise ring
            pieces.append(Polygon([a, b, (b[0] + tol * nx, b[1] + tol * ny),
                                  (a[0] + tol * nx, a[1] + tol * ny)]))
    return shapely.union_all(pieces)


def _merge(iv):
    out = []
    for lo, hi in sorted(iv):
        if out and lo <= out[-1][1] + 1e-9:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return out


def _lines(geom):
    if geom.is_empty:
        return []
    if geom.geom_type == "LineString":
        return [geom]
    if hasattr(geom, "geoms"):
        return [x for gg in geom.geoms for x in _lines(gg)]
    return []


def facade_variants(g, tiers, tol=WIN_TOL):
    """The facade edge of one room on its own boundary under cumulative source tiers: tiers is
    [lines of tier 1, lines of tier 2, ...] and the result is [segments of tier 1, segments of
    tiers 1 and 2, ...]. For every exterior edge of the room, each source line inside the
    rectangle swept tol along the edge's outward normal (the tight zone of rule 2) is projected
    onto the edge and the projected intervals are merged. Pieces across the strip (a balcony's
    sides, an outline step) project to points and drop out, and pieces in front of the same
    stretch count once. Rule 2's tight_balcony sums the balcony boundary in the zone instead,
    sides included. Facade variants: F1 tiers [outline ring]; F2 adds the unit's own balconies;
    F3 adds every balcony of the floor and every unlabelled region (see floor_geometry)."""
    import shapely
    from shapely.geometry import Polygon
    from shapely.geometry.polygon import orient
    near = [[s for s in tier if shapely.dwithin(s, g, tol + 1e-6)] for tier in tiers]
    outs = [[] for _ in tiers]
    for p in parts(g):
        p = orient(p, 1.0)
        for a, b in _ring_segments(p):
            n = math.dist(a, b)
            d = _unit((b[0] - a[0], b[1] - a[1]))
            nx, ny = d[1], -d[0]
            rect = Polygon([(a[0] - FACADE_IN * nx, a[1] - FACADE_IN * ny),
                            (b[0] - FACADE_IN * nx, b[1] - FACADE_IN * ny),
                            (b[0] + tol * nx, b[1] + tol * ny), (a[0] + tol * nx, a[1] + tol * ny)])
            ivs = []
            for k, tier in enumerate(near):
                for src in tier:
                    for piece in _lines(src.intersection(rect)):
                        ps = [(x - a[0]) * d[0] + (y - a[1]) * d[1] for x, y in piece.coords]
                        lo, hi = max(0.0, min(ps)), min(n, max(ps))
                        if hi - lo > 1e-6:
                            ivs.append((k, lo, hi))
            for t, dest in enumerate(outs):
                for lo, hi in _merge([(lo, hi) for k, lo, hi in ivs if k <= t]):
                    dest.append(((a[0] + lo * d[0], a[1] + lo * d[1]), (a[0] + hi * d[0], a[1] + hi * d[1])))
    return outs


def reach(g, segs, depths, step=REACH_STEP):
    """({D: share of the room lit within D of the facade segments}, convex). A convex room (area
    within CONVEX_TOL of its convex hull) is clipped to the segments buffered by D. Otherwise the
    segments are sampled every step and the room on a step grid of cell centres; a grid point is
    lit within D when some sample at most D away sees it (the segment between them lies in the
    room grown by SEE_TOL), and the share is the lit fraction of grid points."""
    import numpy as np
    import shapely
    from shapely.geometry import MultiLineString
    convex = g.area >= (1 - CONVEX_TOL) * g.convex_hull.area
    if not segs:
        return {D: 0.0 for D in depths}, convex
    if convex:
        f = MultiLineString(segs)
        return {D: g.intersection(f.buffer(D)).area / g.area for D in depths}, convex
    samples = []
    for a, b in segs:
        k = max(1, math.ceil(math.dist(a, b) / step))
        samples += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
    S = np.array(samples)
    x0, y0, x1, y1 = g.bounds
    gx, gy = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
    gx, gy = gx.ravel(), gy.ravel()
    inside = shapely.contains_xy(g, gx, gy)
    pts = np.column_stack([gx[inside], gy[inside]])
    if len(pts) == 0:
        rp = g.representative_point()
        pts = np.array([[rp.x, rp.y]])
    dist = np.hypot(pts[:, None, 0] - S[None, :, 0], pts[:, None, 1] - S[None, :, 1])
    pi, si = np.nonzero(dist <= max(depths))
    best = np.full(len(pts), np.inf)
    if len(pi):
        lines = shapely.linestrings(np.stack([S[si], pts[pi]], axis=1))
        room = g.buffer(SEE_TOL)
        shapely.prepare(room)
        seen = shapely.covers(room, lines)
        np.minimum.at(best, pi[seen], dist[pi[seen], si[seen]])
    return {D: float(np.mean(best <= D)) for D in depths}, convex


def bath_under_bed(rooms):
    """Round 3, area order sub-rule d amended by the owner (the bathroom need not be smaller than
    the kitchen): every bathroom is smaller than the smallest bedroom. None without a bathroom or
    a bedroom. Balconies never count."""
    bath = [g.area for t, g in rooms if t == "bathroom" and g.area > 0]
    bed = [g.area for t, g in rooms if t == "bedroom" and g.area > 0]
    return all(b < min(bed) for b in bath) if bath and bed else None


def _axis(g):
    """(origin, unit long axis, unit normal) of g's minimum rotated rectangle."""
    xs = list(g.minimum_rotated_rectangle.exterior.coords)
    s1, s2 = (xs[0], xs[1]), (xs[1], xs[2])
    a, b = s1 if math.dist(*s1) >= math.dist(*s2) else s2
    u = _unit((b[0] - a[0], b[1] - a[1]))
    return a, u, (-u[1], u[0])


def kitchen_living(rooms, doors):
    """Round 3, rule 9: per kitchen, {"index", "open": the longest kitchen boundary within
    grade.OPEN of one living room (m), "door": a door (buffered by ep.DOOR_BUF) touches the
    kitchen and a living room}. None when the unit lacks a kitchen or a living room."""
    kit = [i for i, (t, g) in enumerate(rooms) if t == "kitchen" and g.area > 0]
    liv = [g for t, g in rooms if t == "living" and g.area > 0]
    if not kit or not liv:
        return None
    out = []
    for i in kit:
        g = rooms[i][1]
        op = max(g.boundary.intersection(h.buffer(OPEN)).length for h in liv)
        dr = False
        for d in doors:
            db = d.buffer(ep.DOOR_BUF)
            if db.intersects(g) and any(db.intersects(h) for h in liv):
                dr = True
                break
        out.append({"index": i, "open": round(op, 3), "door": dr})
    return out


def _mrr_frame(g):
    """(centroid, unit long axis, unit normal, long side, short side) of g's minimum rotated
    rectangle."""
    _, u, n = _axis(g)
    sh, lo = mrr_sides(g)
    c = g.centroid
    return (c.x, c.y), u, n, lo, sh


def _segments(geom):
    return [(cs[i], cs[i + 1]) for x in _lines(geom) for cs in [list(x.coords)]
            for i in range(len(cs) - 1)]


def long_side_attached(k, liv_union, tol=OPEN):
    """R28: the share (0 to 1) of the kitchen k's long side (minimum rotated rectangle) covered by
    the projection on the long axis of the kitchen boundary pieces within tol of the living rooms
    and within KITCHEN_EDGE_PARALLEL of that axis; the better of the two long sides."""
    if liv_union is None or liv_union.is_empty:
        return 0.0
    c, u, n, lo, _ = _mrr_frame(k)
    shared = k.boundary.intersection(liv_union.buffer(tol))
    best = 0.0
    for side in (1, -1):
        iv = []
        for a, b in _segments(shared):
            d = (b[0] - a[0], b[1] - a[1])
            if math.hypot(*d) < 1e-6 or _dir_diff(_unit(d), u) > KITCHEN_EDGE_PARALLEL:
                continue
            off = ((a[0] + b[0]) / 2 - c[0]) * n[0] + ((a[1] + b[1]) / 2 - c[1]) * n[1]
            if off * side <= 0:
                continue
            ta = (a[0] - c[0]) * u[0] + (a[1] - c[1]) * u[1]
            tb = (b[0] - c[0]) * u[0] + (b[1] - c[1]) * u[1]
            iv.append((min(ta, tb), max(ta, tb)))
        cov = sum(hi - lo_ for lo_, hi in _merge(iv)) if iv else 0.0
        best = max(best, cov / lo if lo > 0 else 0.0)
    return min(best, 1.0)


def kitchen_proportions(rooms):
    """R28, per kitchen of one unit: {"attach": long_side_attached share, "long", "short": sides
    of its minimum rotated rectangle in m}. None without a kitchen."""
    import shapely
    kit = [g for t, g in rooms if t == "kitchen" and g.area > 0]
    if not kit:
        return None
    liv = [g for t, g in rooms if t == "living" and g.area > 0]
    LU = shapely.union_all(liv) if liv else None
    out = []
    for k in kit:
        sh, lo = mrr_sides(k)
        out.append({"attach": round(long_side_attached(k, LU), 3), "long": round(lo, 2),
                    "short": round(sh, 2)})
    return out


def kitchen_proportion_bad(k):
    """Whether one kitchen of kitchen_proportions breaks R28."""
    if k["attach"] >= KITCHEN_ATTACH_SHARE:
        return k["short"] < KITCHEN_SHORT_MIN
    return k["short"] <= 0 or k["long"] / k["short"] > KITCHEN_RATIO_MAX


def living_split(rooms):
    """R29: per living space of one unit (living rooms joined across LIVING_JOIN), the areas in m2,
    largest first, of the parts of LIVING_PART_MIN or more left by an opening with a disc of
    radius LIVING_NECK_R. None without a living room."""
    import shapely
    liv = [g for t, g in rooms if t == "living" and g.area > 0]
    if not liv:
        return None
    U = shapely.union_all([g.buffer(LIVING_JOIN) for g in liv]).buffer(-LIVING_JOIN)
    out = []
    for p in parts(U):
        o = p.buffer(-LIVING_NECK_R).buffer(LIVING_NECK_R)
        out.append(sorted((round(q.area, 2) for q in parts(o) if q.area >= LIVING_PART_MIN),
                          reverse=True))
    return out


def bathroom_facing(edoor, bdoors, free, unit_union):
    """R31: per bathroom door in the entrance door's frontal strip (entrance width plus
    FACE_MARGIN each side, along the inside normal) with the segment between the two door
    centres leaving free by at most FACE_SIGHT_GAP, {"depth": its centre's distance in m along
    the inside normal, "parallel": it runs within FACE_PARALLEL of the entrance}. Doors outside
    the strip or out of sight are left out."""
    from shapely.geometry import LineString, Point
    c, u, n, w, dd = _mrr_frame(edoor)
    k = dd / 2 + 0.2
    pa = Point(c[0] + n[0] * k, c[1] + n[1] * k)
    pb = Point(c[0] - n[0] * k, c[1] - n[1] * k)
    if unit_union.distance(pb) < unit_union.distance(pa):
        n = (-n[0], -n[1])
    out = []
    for bd in bdoors:
        bc, bu, _, _, _ = _mrr_frame(bd)
        v = (bc[0] - c[0], bc[1] - c[1])
        along = v[0] * u[0] + v[1] * u[1]
        depth = v[0] * n[0] + v[1] * n[1]
        if depth <= 0 or abs(along) > w / 2 + FACE_MARGIN:
            continue
        if LineString([c, bc]).difference(free).length > FACE_SIGHT_GAP:
            continue
        out.append({"depth": round(depth, 2), "parallel": _dir_diff(u, bu) <= FACE_PARALLEL})
    return out


def facing_bad(f):
    """Whether one bathroom_facing entry breaks R31."""
    return f["parallel"] and f["depth"] < FACE_DEPTH


def is_gallery(q, outline):
    """A public corridor read as an open access gallery (F4): the outline ring within WIN_TOL of
    it is at least GALLERY_MIN long and at least GALLERY_SHARE of the long side of its minimum
    rotated rectangle. An interior corridor that only ends at the facade fails the share."""
    xs = list(q.minimum_rotated_rectangle.exterior.coords)
    long_side = max(math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2]))
    on = outline.exterior.intersection(tight_zone(q)).length
    return on >= GALLERY_MIN and on >= GALLERY_SHARE * long_side


def living_largest(rooms):
    """Area order sub-rule a: the largest living room is at least as large as every other room.
    None when the unit has no living room. Balconies never count."""
    A = [(t, g.area) for t, g in rooms if t != "balcony" and g.area > 0]
    liv = [a for t, a in A if t == "living"]
    if not liv:
        return None
    other = [a for _t, a in A]
    other.remove(max(liv))
    return all(max(liv) >= a for a in other)


def shape_r1(g):
    """Rule 8 R1 of one room: its area over the area of its minimum rotated rectangle."""
    mrr = g.minimum_rotated_rectangle
    return g.area / mrr.area if mrr.area > 0 else 1.0



def plate_gaps(sub, F):
    """The unlabelled plate of facade F5: the outline minus every drawn room, public corridor and
    core, opened by WALL_OPEN (so the walls between drawn rooms drop out, the submission having
    no wall rows), its parts above GAP_MIN. A part is an undrawn loggia, void or public balcony."""
    import shapely
    occ = ([r["_g"] for u in sub["units"] for r in u["rooms"]] + list(sub["_corridors"])
           + list(F.get("core_g", [])))
    out = F["outline"]
    rest = out.difference(shapely.union_all([shapely.make_valid(g) for g in occ])) if occ else out
    rest = shapely.make_valid(
        rest.buffer(-WALL_OPEN, join_style="mitre").buffer(WALL_OPEN, join_style="mitre"))
    return [q for q in parts(rest.intersection(out)) if q.area > GAP_MIN]


def facade_lines(sub, F):
    """The source lines of facade F5, the facade proxy of record (ruling 2026-11-07): the outline
    ring, the boundary of every balcony of every unit, of every unlabelled plate part
    (plate_gaps), of every public corridor read as an access gallery (is_gallery) and of every
    staircase whose tight zone meets the outline ring. A room's facade is these lines projected
    onto its own edges within WIN_TOL (facade_variants)."""
    o = F["outline"]
    balc = [q.exterior for u in sub["units"] for r in u["rooms"] if r["type"] == "balcony"
            for q in parts(r["_g"])]
    gall = [q.exterior for c in sub["_corridors"] for q in parts(c) if is_gallery(q, o)]
    stair = [q.exterior for s in F.get("stairs", []) for q in parts(s)
             if tight_zone(q).intersects(o.exterior)]
    return [o.exterior] + balc + [q.boundary for q in plate_gaps(sub, F)] + gall + stair


def facade_of(sub, F):
    """facade_lines, computed once per submission and kept in F["facade"]."""
    if "facade" not in F:
        F["facade"] = facade_lines(sub, F)
    return F["facade"]


def facade_segments(g, lines):
    """The F5 facade segments of one room and their summed length (m)."""
    segs = facade_variants(g, [lines])[0]
    return segs, sum(math.dist(a, b) for a, b in segs)


def practice_values(sub, F):
    """The measured values the practice tier judges: per unit, the smallest living or bedroom
    proportion, kitchen area, bathroom area and living, bedroom or kitchen interior angle (None
    where the unit has no such room; rooms typed corridor are ignored by these), the in-unit
    corridor width and share of corridor_values (reported with no threshold), the short side of
    the minimum rotated rectangle of the unit's largest bathroom (so a WC cell does not set it),
    the smallest kitchen area over the area of its minimum rotated rectangle, and the circulation
    rules it breaks (None where the
    unit has no entrance door or more than one), and the rules of 2026-11-07: glazing (smallest
    F5 facade length over floor area of its living rooms and bedrooms, m per m2), reach (smallest
    share lit within REACH_DEPTH), area_order ({living_largest, bath_under_bed}, each True, False
    or None), the rules of 2026-11-18: bed_entry (bedroom_entry) and store_ratio (largest
    storeroom area over smallest bedroom area, None without both), with the hallway end read from
    hall (hall_safe: hall_end_max graded, the rest reported); and reported only: corner (a living
    room holds an exposed corner, corners_c), living_r1 (smallest living room R1) and
    kitchen_attached (every kitchen joins the living room by a door or KITCHEN_OPEN of opening)
    and zoning (zoning_safe); the tier 3 values of 2026-11-22: kitchen_size ({kitchen_max,
    living_max} m2, None without both), kitchen_proportion (kitchen_proportions), living_split
    (living_split), bath_count ({bedrooms, bathrooms}, None under BATH_COUNT_BEDROOMS bedrooms),
    bath_facing (bathroom_facing, None without a single entrance door or a bathroom door); reported
    only: storage_present (a storeroom, None under 2 bedrooms) and bed_bath_walk_max
    (bed_bath_walk); per floor, the room edge alignment share within ALIGN_NEAR and the
    corridor share of the plate."""
    import shapely
    units = {}
    emap, _ = entrance_map(sub)
    doors = [d["_g"] for d in sub["doors"]]
    room_doors = [d["_g"] for d in sub["doors"] if d.get("kind") == "room"]
    door_free = shapely.union_all([g.buffer(ep.DOOR_BUF) for g in doors]) if doors else None
    lines = facade_of(sub, F)
    for u in sub["units"]:
        ents = emap.get(u["unit_index"], [])
        rooms = [(r["type"], r["_g"]) for r in u["rooms"]]
        rs = [(r["type"], r["_g"]) for r in u["rooms"] if r["_g"].area > 0]
        prop = [s[0] / s[1] for s in (mrr_sides(g) for t, g in rs if t in PROPORTION_TYPES) if s[1] > 0]
        kit = [g.area for t, g in rs if t == "kitchen"]
        bath = [g.area for t, g in rs if t == "bathroom"]
        ang = [min_interior_angle(g) for t, g in rs if t in ANGLE_TYPES]
        cw, ca = corridor_values(rs)
        big_bath = max((g for t, g in rs if t == "bathroom"), key=lambda g: g.area, default=None)
        rect = [g.area / g.minimum_rotated_rectangle.area for t, g in rs if t == "kitchen"]
        gl, rc = [], []
        for t, g in rs:
            if t in HABITABLE:
                segs, L = facade_segments(g, lines)
                gl.append(L / g.area)
                rc.append(reach(g, segs, (REACH_DEPTH,))[0][REACH_DEPTH])
        ent = ents[0]["_g"] if len(ents) == 1 else None
        st = [g.area for t, g in rs if t == "storeroom"]
        bd = [g.area for t, g in rs if t == "bedroom"]
        liv = [g for t, g in rs if t == "living"]
        kl = kitchen_living(rooms, doors)
        bath_g = [g for t, g in rs if t == "bathroom"]
        facing = None
        if ent is not None and bath_g:
            bds = [d for d in room_doors if any(d.buffer(ep.DOOR_BUF).intersects(b) for b in bath_g)]
            if bds:
                U = shapely.union_all([g for _, g in rs])
                facing = bathroom_facing(ent, bds, U if door_free is None else U.union(door_free), U)
        ao = {"living_largest": living_largest(rooms), "bath_under_bed": bath_under_bed(rooms)}
        try:
            cc = corners_c(rooms, F["outline"])
        except Exception:  # noqa: BLE001
            if liv:
                raise   # the reported corner value read it before the zoning values did
            cc = None
        units[u["unit_index"]] = {
            "proportion": round(min(prop), 3) if prop else None,
            "kitchen": round(min(kit), 2) if kit else None,
            "bath": round(min(bath), 2) if bath else None,
            "angle": round(min(ang), 1) if ang else None,
            "corr_width": round(cw, 2) if cw is not None else None,
            "corr_share": round(ca, 4) if ca is not None else None,
            "bath_short": round(mrr_sides(big_bath)[0], 2) if big_bath is not None else None,
            "kitchen_rect": round(min(rect), 3) if rect else None,
            "zimmer": zimmer([t for t, _ in rooms]),
            "glazing": round(min(gl), 4) if gl else None,
            "reach": round(min(rc), 4) if rc else None,
            "bed_entry": bedroom_entry(rooms, doors),
            "store_ratio": round(max(st) / min(bd), 3) if st and bd else None,
            "area_order": ao if any(x is not None for x in ao.values()) else None,
            "corner": cc[0] if liv else None,
            "living_r1": round(min(shape_r1(g) for g in liv), 4) if liv else None,
            "kitchen_attached": (all(k["door"] or k["open"] >= KITCHEN_OPEN for k in kl)
                                 if kl is not None else None),
            "circulation": circulation(rooms, doors, ents[0]["_g"]) if len(ents) == 1 and rooms else None,
            "circulation_doors": (missing_doors(rooms, doors, ents[0]["_g"])
                                  if len(ents) == 1 and rooms else None),
            "zoning": zoning_safe(rooms, doors, ent, cc),
            "hall": hall_safe(rooms, doors, ent),
            "kitchen_size": ({"kitchen_max": round(max(kit), 2), "living_max": round(max(g.area for g in liv), 2)}
                             if kit and liv else None),
            "kitchen_proportion": kitchen_proportions(rs),
            "living_split": living_split(rs),
            "bath_count": ({"bedrooms": len(bd), "bathrooms": len(bath)}
                           if len(bd) >= BATH_COUNT_BEDROOMS else None),
            "bath_facing": facing,
            "storage_present": bool(st) if len(bd) >= 2 else None,
            "bed_bath_walk_max": bed_bath_walk(rs, doors)}
    al = alignment([r["_g"] for u in sub["units"] for r in u["rooms"]], dominant_dirs(F["outline"]))
    corr = sum(g.area for g in sub["_corridors"]) / F["outline"].area
    return {"units": units, "align_share": al["share_within_2"], "corridor_share": round(corr, 4)}


def _unit_check(vals, key, t, fmt):
    have = {i: v[key] for i, v in vals["units"].items() if v.get(key) is not None}
    if not have:
        raise NotTriggered(f"no unit has the room type ({key})")
    bad = [f"unit {i} {fmt(v)}" for i, v in sorted(have.items()) if v < t]
    lo = min(have.values())
    if bad:
        raise Fail(f"{len(bad)} of {len(have)} units below {fmt(t)}: " + short(bad) + f" (min {fmt(lo)})")
    return f"{len(have)} units, min {fmt(lo)} (threshold {fmt(t)})"


def kitchen_floor(v):
    """The BBV I section 36 floor (m2) a unit's smallest kitchen is below, or None when it meets
    the floor or has no kitchen. v: one unit of practice_values()["units"]."""
    if v["kitchen"] is None:
        return None
    floor = KITCHEN_FLOOR["one-room" if v["zimmer"] < 2 else "multi-room"]
    return floor if v["kitchen"] < floor else None


def check_kitchen_area(vals, T):
    """P2: the calibrated threshold grades; the BBV I section 36 floor is reported only."""
    rest = [f"unit {i} {v['kitchen']:.2f} m2 below {kitchen_floor(v):g} m2"
            for i, v in sorted(vals["units"].items()) if kitchen_floor(v) is not None]
    tail = ("; reported only, BBV I s.36 floor: " + short(rest)) if rest else ""
    try:
        det = _unit_check(vals, "kitchen", T["kitchen"], lambda v: f"{v:.2f} m2")
    except Fail as e:
        raise Fail(str(e) + tail) from None
    return det + tail


def check_angle_regularity(vals, T):
    probs = []
    s = vals["align_share"]
    if s is not None and s < T["align"]:
        probs.append(f"room edge share within {ALIGN_NEAR:g} deg {s:.3f} < {T['align']}")
    have = {i: v["angle"] for i, v in vals["units"].items() if v["angle"] is not None}
    bad = [f"unit {i} {a:.1f} deg" for i, a in sorted(have.items()) if a < T["angle"]]
    if bad:
        probs.append(f"{len(bad)} units with an interior angle below {T['angle']:g} deg: " + short(bad))
    lo = min(have.values(), default=float("nan"))
    det = f"edge share {s}, min interior angle {lo:.1f} deg (thresholds {T['align']}, {T['angle']:g} deg)"
    if probs:
        raise Fail("; ".join(probs) + f" [{det}]")
    return det


def check_corridor_share(vals, T):
    c = vals["corridor_share"]
    if c > T["corr_hi"]:
        raise Fail(f"corridor share {c:.4f} > {T['corr_hi']}")
    return f"corridor share {c:.4f} (upper bound {T['corr_hi']}; no lower bound)"


def check_circulation(vals):
    """R25, tier 3: every circulation break counts (author decision, 2026-11-14). This is
    the strict check of a submitted plan; the built corpus reads its units through
    built_circulation (L6 missing doors) instead."""
    have = {i: v["circulation"] for i, v in vals["units"].items() if v.get("circulation") is not None}
    skipped = len(vals["units"]) - len(have)
    note = f" ({skipped} units with no single entrance door not checked)" if skipped else ""
    if not have:
        raise NotTriggered("no unit has a single entrance door" + note)
    bad = [f"unit {i} {circ_text(e)}" for i, es in sorted(have.items()) for e in es]
    if bad:
        nu = sum(1 for es in have.values() if es)
        raise Fail(f"{nu} of {len(have)} units break circulation: " + short(bad) + note)
    return f"{len(have)} units, no circulation break" + note


def counts_at(rule, level):
    """Whether a rule of RULE_LEVEL counts at a set's level."""
    return RULE_LEVELS.index(RULE_LEVEL[rule]) <= RULE_LEVELS.index(level)


def _rule_check(vals, rule, T, key, bad, fmt, what):
    """The unit rules of tiers 2 and 3: a unit breaks the rule when bad(its value). In tier 2 (T a
    rate set) the check fails when a unit breaks it and the rule counts at the set's level
    (counts_at), and lists the breaks outside it; in tier 3 (T None) every break counts. key
    names the unit value, or is a function of the unit that returns it."""
    get = key if callable(key) else (lambda v: v.get(key))
    have = {i: x for i, v in vals["units"].items() if (x := get(v)) is not None}
    if not have:
        raise NotTriggered(f"no unit the rule applies to ({key if isinstance(key, str) else rule})")
    br = [f"unit {i} {fmt(v)}" for i, v in sorted(have.items()) if bad(v)]
    if br and (T is None or counts_at(rule, T["level"])):
        raise Fail(f"{len(br)} of {len(have)} units {what}: " + short(br))
    if T is None:
        return f"{len(have)} units, none {what}"
    tail = (f"; outside the {T['level']} level ({RULE_LEVEL[rule]} rule): " + short(br)) if br else ""
    return f"{len(have)} units, none {what} at the {T['level']} level" + tail


def _area_order_bad(v):
    return False in v.values()


def _area_order_text(v):
    out = [n for n, ok in (("living room not the largest", v["living_largest"]),
                           ("a bathroom not smaller than the smallest bedroom", v["bath_under_bed"]))
           if ok is False]
    return ", ".join(out) or "in order"


def check_glazing(vals, T):
    """P9, PBG 302(2): every living room and bedroom has F5 facade for a window of GLAZE_RATIO of
    its floor area at GLAZE_H glazing height."""
    return _rule_check(vals, "glazing area", T, "glazing", lambda v: v * GLAZE_H < GLAZE_RATIO,
                       lambda v: f"{v:.4f} m of facade per m2",
                       f"with a room whose facade at {GLAZE_H:g} m glazing is below {GLAZE_RATIO:g} of its area")


def check_reach(vals, T):
    """P10: at least REACH_SHARE of every living room and bedroom lies within REACH_DEPTH of its
    F5 facade and in sight of it."""
    return _rule_check(vals, "daylight reach", T, "reach", lambda v: v < REACH_SHARE,
                       lambda v: f"{v:.2f} lit",
                       f"with a room less than {REACH_SHARE:g} lit within {REACH_DEPTH:g} m of its facade")


def _hall_end(v):
    """A unit's hall_end_max, None without a single entrance door; a hall_waste error raises, so
    the graded hallway end fails on it rather than passing the unit unmeasured."""
    h = v.get("hall")
    if h is None:
        return None
    if "error" in h:
        raise RuntimeError(f"hallway not measured: {h['error']}")
    return h["hall_end_max"]


def check_hallway_end(vals, T):
    """P11: in every in-unit hallway, each end lies at most HALL_END_MAX along the centreline
    beyond the second link counted from that end (hall_waste)."""
    return _rule_check(vals, "hallway end", T, _hall_end, lambda v: v > HALL_END_MAX,
                       lambda v: f"{v:.2f} m",
                       f"with a hallway end over {HALL_END_MAX:g} m beyond its second link")


def check_bedroom_entry(vals):
    """R26, tier 3: every link of a bedroom goes to a public room, its own bathroom or storeroom,
    or a balcony (bedroom_entry)."""
    return _rule_check(vals, "bedroom entry", None, "bed_entry", bool, lambda v: "to " + ", ".join(v),
                       "with a bedroom linked to a room other than a public room, its own bathroom "
                       "or storeroom, or a balcony")


def check_kitchen_size(vals):
    """R27, tier 3: no kitchen is larger than the unit's largest living room."""
    return _rule_check(vals, "kitchen size", None, "kitchen_size",
                       lambda v: v["kitchen_max"] > v["living_max"],
                       lambda v: f"kitchen {v['kitchen_max']:.2f} m2, living room {v['living_max']:.2f} m2",
                       "with a kitchen larger than the largest living room")


def _kitchen_text(ks):
    return ", ".join(f"{k['long']:.2f} by {k['short']:.2f} m, "
                     f"{'integrated' if k['attach'] >= KITCHEN_ATTACH_SHARE else 'not integrated'} "
                     f"({k['attach']:.2f} of a long side open to the living room)" for k in ks)


def check_kitchen_proportion(vals):
    """R28, tier 3: an integrated kitchen has a short side of at least KITCHEN_SHORT_MIN, any
    other kitchen a long over short side of at most KITCHEN_RATIO_MAX (kitchen_proportion_bad)."""
    return _rule_check(vals, "kitchen proportion", None, "kitchen_proportion",
                       lambda ks: any(kitchen_proportion_bad(k) for k in ks),
                       lambda ks: _kitchen_text([k for k in ks if kitchen_proportion_bad(k)] or ks),
                       f"with an integrated kitchen narrower than {KITCHEN_SHORT_MIN:g} m or another "
                       f"kitchen longer than {KITCHEN_RATIO_MAX:g} times its width")


def check_living_split(vals):
    """R29, tier 3: opened by a disc of radius LIVING_NECK_R, no living space leaves two parts of
    LIVING_PART_MIN or more (living_split)."""
    return _rule_check(vals, "living split", None, "living_split",
                       lambda sp: any(len(p) >= 2 for p in sp),
                       lambda sp: "parts " + "; ".join(", ".join(f"{a:.2f}" for a in p) + " m2" for p in sp if p),
                       f"with a living room pinched into two parts of {LIVING_PART_MIN:g} m2 or more "
                       f"by a {2 * LIVING_NECK_R:g} m disc")


def check_bathroom_count(vals):
    """R30, tier 3: a unit with BATH_COUNT_BEDROOMS or more bedrooms has at least BATH_COUNT_MIN
    bathrooms, a WC counting as a bathroom."""
    return _rule_check(vals, "bathroom count", None, "bath_count",
                       lambda v: v["bathrooms"] < BATH_COUNT_MIN,
                       lambda v: f"{v['bedrooms']} bedrooms, {v['bathrooms']} bathrooms",
                       f"with {BATH_COUNT_BEDROOMS} or more bedrooms and fewer than {BATH_COUNT_MIN} bathrooms")


def check_bathroom_facing(vals):
    """R31, tier 3: no bathroom door faces the unit's entrance door (bathroom_facing, facing_bad)."""
    return _rule_check(vals, "bathroom facing", None, "bath_facing",
                       lambda fs: any(facing_bad(f) for f in fs),
                       lambda fs: "bathroom door " + ", ".join(f"{f['depth']:.2f} m" for f in fs if facing_bad(f))
                       + " in front of the entrance door",
                       f"with a bathroom door facing the entrance door less than {FACE_DEPTH:g} m away")


def check_storeroom_ratio(vals, T):
    """P14: the largest storeroom is at most STORE_RATIO_MAX of the smallest bedroom's area."""
    return _rule_check(vals, "storeroom ratio", T, "store_ratio", lambda v: v > STORE_RATIO_MAX,
                       lambda v: f"{v:.3f}",
                       f"with a storeroom over {STORE_RATIO_MAX:g} of the smallest bedroom's area")


def check_area_order(vals, T):
    """P12: the living room is the largest room and every bathroom is smaller than the smallest
    bedroom, each part skipped where its rooms are missing."""
    return _rule_check(vals, "area order", T, "area_order", _area_order_bad, _area_order_text,
                       "out of area order")


def reported_tail(vals, keys):
    """The reported-only measures (corner, living room R1, kitchen attached) as a detail tail:
    never graded (ruling 2026-11-07)."""
    txt = {"corner": ("living room holds no exposed corner", lambda v: v is False),
           "living_r1": (f"living room R1 below {LIVING_R1:g}", lambda v: v < LIVING_R1),
           "kitchen_attached": (f"kitchen not attached to the living room ({KITCHEN_OPEN:g} m)",
                                lambda v: v is False)}
    out = []
    for k in keys:
        what, bad = txt[k]
        us = [i for i, v in sorted(vals["units"].items()) if v.get(k) is not None and bad(v[k])]
        if us:
            out.append(f"{what}: units {', '.join(map(str, us[:6]))}" + (" ..." if len(us) > 6 else ""))
    return ("; reported only, " + "; ".join(out)) if out else ""


# Zoning candidates (branch probes/zoning-candidates, 2026-11-18): reported-only values, never
# graded and carrying no threshold here, read by corpus/calibrate_zoning.py so the first author can rule
# which become checks. The zoning sides are ZONE_PUBLIC and ZONE_PRIVATE, with the kitchen
# private as in PRIVATE_TYPES (author decision, 2026-11-18); in-unit corridors, balconies and
# storerooms are neutral (the brief of 2026-11-18).
ZONE_PUBLIC = ("living", "dining")
ZONE_PRIVATE = ("bedroom", "bathroom", "kitchen")
# the room types whose exposed corner, with none in the living room, flags corner_service (the
# brief of 2026-11-18)
CORNER_SERVICE = ("bathroom", "storeroom", "kitchen")
# Bedroom entry (P13, clause R26, tier 3, author decision, 2026-11-18): a bedroom is entered only through
# public space. A bedroom may link to a PUBLIC_TYPES room (dining included), to a BED_OWN room
# whose every link goes to that bedroom, and to any balcony, a shared one included (all three
# Author decision, 2026-11-18); any other link (a kitchen, a shared bathroom or storeroom,
# another bedroom) breaks the rule.
BED_OWN = ("bathroom", "storeroom")
# m, a centroid segment crosses a room when it runs this far inside it (agent judgment: a graze
# shorter than a partition wall is not a passage through the room)
CROSS_MIN = 0.10
# m, raster cell of the walking distance from the entrance, the cell grade.evaluate passes to
# check_escape (agent judgment: the same cell resolves the same partition walls)
WALK_CELL = 0.05


def bedroom_entry(rooms, doors):
    """The bedroom entry breaks of one unit: the sorted categories of the rooms linked to any
    bedroom (unit_room_graph's links: a door, or rooms closer than OPEN) that are neither a
    PUBLIC_TYPES room, nor a BED_OWN room whose only link is that bedroom, nor a balcony; the
    category is the room type, or "<type> shared" for a BED_OWN room linked elsewhere too. Empty
    when none; None when the unit has no bedroom."""
    typ = [t for t, _ in rooms]
    beds = [a for a, t in enumerate(typ) if t == "bedroom"]
    if not beds:
        return None
    adj = {a: set() for a in range(len(rooms))}
    for a, b in unit_room_graph([g for _, g in rooms], doors):
        adj[a].add(b); adj[b].add(a)
    bad = set()
    for a in beds:
        for b in adj[a]:
            if typ[b] in PUBLIC_TYPES or typ[b] == "balcony" or (typ[b] in BED_OWN and adj[b] == {a}):
                continue
            bad.add(f"{typ[b]} shared" if typ[b] in BED_OWN else typ[b])
    return sorted(bad)


def zoning_values(rooms, doors, entrance, corners):
    """The zoning candidate values of one unit, reported only. rooms: [(type, geometry)] of the
    unit (every room, as circulation reads them); doors: every door geometry of the floor;
    entrance: the unit's one entrance door geometry, or None; corners: corners_c(rooms, outline)
    of the unit, or None when it raised for a unit with no living room. Links are
    unit_room_graph's edges (a door, or rooms closer than OPEN). Keys:
    z_bed_public, bedrooms linked to a ZONE_PUBLIC room; z_bed_on_route, bedrooms on or linked
    to a room of the fewest-link route from the entrance room (circ_graph) to the nearest living
    room, the living room itself left out (None without a single entrance, a bedroom, a living
    room, or a route); k_door_bed, m, the
    smallest distance between a door of a kitchen and a door of a bedroom that both open onto one
    third room (None when no such pair); balcony_owner, per balcony the sorted types of the rooms
    linked to it; bal_unlinked, balconies linked to no room; bal_bed_only, a linked balcony whose
    linked rooms are all bedrooms; liv_no_balcony, the unit has a living room and a linked
    balcony and no balcony is linked to a living room; corner_owner, {room type: exposed corners
    held} over the corners corners_c counts (interior angle within CORNER_OBLIQUE of 90, merged
    balconies read as living); corner_service, the unit has a living room, the living room holds
    no counted corner and a CORNER_SERVICE room holds one; and soft_zoning's keys. The bedroom
    entry and storeroom ratio rules are graded unit values of practice_values, not keys here.
    Each is None where the unit lacks the rooms it reads."""
    n = len(rooms)
    typ = [t for t, _ in rooms]
    gs = [g for _, g in rooms]
    adj = {a: set() for a in range(n)}
    for a, b in unit_room_graph(gs, doors):
        adj[a].add(b); adj[b].add(a)
    beds = [a for a in range(n) if typ[a] == "bedroom"]
    kits = [a for a in range(n) if typ[a] == "kitchen"]
    livs = [a for a in range(n) if typ[a] == "living"]
    bals = [a for a in range(n) if typ[a] == "balcony"]
    out = {"z_bed_public": (sum(any(typ[b] in ZONE_PUBLIC for b in adj[a]) for a in beds)
                            if beds else None)}
    # z_bed_on_route: breadth-first from the entrance room, every room a through room
    route_beds = None
    entry = circ_graph(rooms, doors, entrance)[3] if entrance is not None and n else None
    if beds and livs and entry is not None:
        prev, todo, goal = {entry: None}, [entry], None
        while todo and goal is None:
            nxt = []
            for x in todo:
                if typ[x] == "living":
                    goal = x
                    break
                for y in sorted(adj[x] - prev.keys()):
                    prev[y] = x
                    nxt.append(y)
            todo = nxt
        if goal is not None:
            route, x = set(), prev[goal]
            while x is not None:
                route.add(x)
                x = prev[x]
            route_beds = sum(1 for a in beds if a in route or adj[a] & route)
    out["z_bed_on_route"] = route_beds
    kd = None
    if kits and beds:
        hits = []
        for dg in doors:
            db = dg.buffer(ep.DOOR_BUF)
            hits.append((dg, {a for a in range(n) if db.intersects(gs[a])}))
        for c in range(n):
            if typ[c] in ("kitchen", "bedroom"):
                continue
            kdoors = [dg for dg, h in hits if c in h and any(typ[a] == "kitchen" for a in h)]
            bdoors = [dg for dg, h in hits if c in h and any(typ[a] == "bedroom" for a in h)]
            for p in kdoors:
                for q in bdoors:
                    if p is not q:
                        d = p.distance(q)
                        kd = d if kd is None else min(kd, d)
    out["k_door_bed"] = round(kd, 2) if kd is not None else None
    owners = [sorted(typ[b] for b in adj[a] if typ[b] != "balcony") for a in bals]
    linked = [o for o in owners if o]
    out["balcony_owner"] = owners if bals else None
    out["bal_unlinked"] = sum(not o for o in owners)
    out["bal_bed_only"] = any(all(t == "bedroom" for t in o) for o in linked) if linked else None
    out["liv_no_balcony"] = (not any("living" in o for o in linked)) if livs and linked else None
    _ok, cs, rs, _m = corners or (None, [], rooms, [])
    tally = {}
    for c in cs:
        if abs(c[4] - 90) <= CORNER_OBLIQUE:
            tally[rs[c[2]][0]] = tally.get(rs[c[2]][0], 0) + 1
    out["corner_owner"] = tally if corners is not None else None
    out["corner_service"] = ((not tally.get("living")) and any(tally.get(t) for t in CORNER_SERVICE)
                             if livs and corners is not None else None)
    out.update(soft_zoning(rooms, doors, entrance))
    return out


def walk_from(rooms, doors, entrance, cell=WALK_CELL):
    """Per room of one unit, the walking distance in m from its entrance door, on a raster of the
    unit's rooms and the door polygons touching them (as check_escape walks), inf when unreached."""
    return walk_dist(rooms, doors, entrance.buffer(ep.DOOR_BUF), cell)


def walk_dist(rooms, doors, eb, cell=WALK_CELL):
    """Per room of one unit, the walking distance in m from the nearest point of the source
    polygon eb (an entrance door grown by ep.DOOR_BUF, or a room), on walk_from's raster."""
    import shapely
    from scipy.sparse.csgraph import dijkstra
    gs = [g for _, g in rooms]
    ru = shapely.union_all(gs)
    ud = [db for db in (d.buffer(ep.DOOR_BUF) for d in doors) if db.intersects(ru)]
    x0, y0, x1, y1 = ru.union(eb).bounds
    x0, y0 = x0 - 2 * cell, y0 - 2 * cell
    nx, ny = int(math.ceil((x1 - x0) / cell)) + 2, int(math.ceil((y1 - y0) / cell)) + 2
    mask = ep.raster(gs + ud + [eb], x0, y0, nx, ny, cell)
    G, idx = ep.build_graph(mask, cell)
    src = idx[ep.raster([eb], x0, y0, nx, ny, cell) & mask]
    if not len(src):
        return [math.inf] * len(gs)
    dist = dijkstra(G, directed=False, indices=src, min_only=True)
    out = []
    for g in gs:
        ii = idx[ep.raster([g], x0, y0, nx, ny, cell) & mask]
        out.append(float(dist[ii].min()) if len(ii) else math.inf)
    return out


def bed_bath_walk(rooms, doors, cell=WALK_CELL):
    """Reported only (clause M-BED-BATH-WALK): the largest, over the unit's bedrooms, of the
    walking distance in m (walk_dist, from the nearest point of the bedroom) to the nearest
    bathroom of the unit. None without a bedroom or a bathroom, or when a bedroom reaches no
    bathroom (agent judgment: as soft_zoning, an unreached room leaves the value unset)."""
    rs = [(t, g) for t, g in rooms if g.area > 0]
    beds = [g for t, g in rs if t == "bedroom"]
    baths = [a for a, (t, _) in enumerate(rs) if t == "bathroom"]
    if not beds or not baths:
        return None
    far = max(min(d[a] for a in baths) for d in (walk_dist(rs, doors, b, cell) for b in beds))
    return round(far, 2) if math.isfinite(far) else None


def soft_zoning(rooms, doors, entrance):
    """The soft zoning values of one unit, reported only; public is ZONE_PUBLIC, private
    ZONE_PRIVATE, every other type neutral. cross_pub, the share of the segments
    between the centroids of two public rooms that run CROSS_MIN or more inside a private room,
    cross_priv the same for private pairs through a public room, cross_mean the mean of those of
    the two that exist; ent_pub and ent_priv, m, the straight distance from the entrance door to
    the nearest room of each side, ent_diff private minus public and ent_diff_n that over the
    diagonal of the unit's bounding box; walk_pub, walk_priv, walk_diff, walk_diff_n, the same
    over walk_from's walking distance. Each is None where a side, a pair or the single entrance
    is missing."""
    import shapely
    from shapely.geometry import LineString
    rs = [(t, g) for t, g in rooms if g.area > 0]
    pub = [g for t, g in rs if t in ZONE_PUBLIC]
    pri = [g for t, g in rs if t in ZONE_PRIVATE]
    out = dict.fromkeys(("cross_pub", "cross_priv", "cross_mean", "ent_pub", "ent_priv",
                         "ent_diff", "ent_diff_n", "walk_pub", "walk_priv", "walk_diff", "walk_diff_n"))

    def cross(side, other):
        segs = [LineString([a.centroid, b.centroid]) for x, a in enumerate(side) for b in side[x + 1:]]
        hit = [any(s.intersection(g).length >= CROSS_MIN for g in other) for s in segs]
        return round(sum(hit) / len(hit), 3) if hit and other else None
    out["cross_pub"], out["cross_priv"] = cross(pub, pri), cross(pri, pub)
    cs = [c for c in (out["cross_pub"], out["cross_priv"]) if c is not None]
    out["cross_mean"] = round(sum(cs) / len(cs), 3) if cs else None
    if entrance is None or not (pub and pri):
        return out
    bx0, by0, bx1, by1 = shapely.union_all([g for _, g in rs]).bounds
    diag = math.hypot(bx1 - bx0, by1 - by0)
    w = walk_from(rs, doors, entrance)
    wp = min(d for (t, _), d in zip(rs, w) if t in ZONE_PUBLIC)
    wq = min(d for (t, _), d in zip(rs, w) if t in ZONE_PRIVATE)
    for k, a, b in (("ent", min(entrance.distance(g) for g in pub), min(entrance.distance(g) for g in pri)),
                    ("walk", wp, wq)):
        if math.isfinite(a) and math.isfinite(b):
            out.update({f"{k}_pub": round(a, 2), f"{k}_priv": round(b, 2), f"{k}_diff": round(b - a, 2),
                        f"{k}_diff_n": round((b - a) / diag, 3)})
    return out


def zoning_safe(rooms, doors, entrance, corners):
    """zoning_values, or {"error": text} when it raises, so a reported-only value never changes a
    practice verdict."""
    try:
        return zoning_values(rooms, doors, entrance, corners)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


# Hallway waste (author decision, 2026-11-18): a hallway end is wasted from the end back to the
# second door from that end, the stretch along a living room is wasted, and the measure is depth
# along the hallway with area secondary. hall_end_max is graded by the hallway end rule (P11,
# HALL_END_MAX), which replaced the dead end (author decision, 2026-11-18); every other value
# is reported only (author decision, 2026-11-18).
# m, spacing of the centreline samples and pitch of the corridor raster that assigns the corridor
# to them (agent judgment: the WALK_CELL pitch, finer than any door or wall)
HALL_STEP = 0.05
# m, corridor boundary sample spacing for the Voronoi centreline (agent judgment: well under the
# narrowest in-unit corridor half width, so the Voronoi edges trace the medial axis)
HALL_DENSIFY = 0.10
# m, a leaf branch of the centreline shorter than this that ends at a junction is a spur of a
# boundary jog and is pruned (agent judgment: shorter than a door leaf, so it leads to no door)
HALL_SPUR = 0.6
# a leaf branch shorter than this many times the junction's clearance (its distance to the
# boundary) is the medial axis branch into a convex corner and is pruned (agent judgment: the
# branch into a right-angle corner is sqrt 2 times the clearance long, 1.41, and a real branch
# adds more than half a width beyond the junction's disk)
HALL_SPUR_K = 1.5
# m, a corridor slab within this of a living room borders it (author decision, 2026-11-18,
# "borders the hallway", read with WALL_MAX, the thickest wall the format allows, plus W_TOL)
HALL_LIVING = WALL_MAX + W_TOL
# m, hallway over-width, reported only: hallway area farther than this from the centreline is
# over-width; 0.75 is half of 1.50 m, the 1.20 m escape width (W_CORRIDOR, VKF 16-15 2.4.5(2))
# plus a 0.30 m margin (agent judgment: the escape width is the only cited width, and the margin
# allows furniture-free passing)
HALL_HALF = 0.75
# m, the same area at these half widths, for sensitivity (agent judgment: 0.05 m either side)
HALL_HALF_SENS = (0.70, 0.80)


def hall_centreline(g):
    """The centreline of one corridor polygon part, as (nodes, edges): nodes an (n, 2) array of
    points HALL_STEP apart along it, edges [(a, b, length)]. Method: the approximate medial axis
    of g, the Voronoi edges of its boundary sampled every HALL_DENSIFY, clipped to g, with every
    piece that touches the boundary dropped (the bisectors of neighbouring samples on one side
    and the branches into convex corners); leaf branches shorter than HALL_SPUR that end at a
    junction are pruned, and every remaining leaf is extended along its last direction to the
    boundary, so a straight corridor's line runs wall to wall. When nothing survives (a squarish
    hall) the long axis of the minimum rotated rectangle, clipped to g, is the line."""
    import numpy as np
    import shapely
    from shapely.geometry import LineString, MultiPoint, Point
    pts = shapely.get_coordinates(shapely.segmentize(g.boundary, HALL_DENSIFY))
    # duplicate samples (a ring's closing point, a vertex shared after the union) make GEOS refuse
    # the diagram, so the samples are made unique to 1e-6 m first
    pts = np.unique(np.round(pts, 6), axis=0)
    vor = shapely.voronoi_polygons(MultiPoint(pts), only_edges=True)
    keep = [q for e in parts_lines(vor.intersection(g))
            for q in [e] if q.length > 1e-9 and q.distance(g.boundary) > 1e-6]
    segs = []   # (p, q) segments of the line, coordinates rounded so shared ends meet
    for q in keep:
        c = [tuple(np.round(x, 6)) for x in q.coords]
        segs += [(c[k], c[k + 1]) for k in range(len(c) - 1) if c[k] != c[k + 1]]
    adj = {}
    for p, q in segs:
        adj.setdefault(p, set()).add(q); adj.setdefault(q, set()).add(p)
    while True:   # prune spurs, every leaf chain of one pass judged on the same graph
        cut = []
        for leaf in [p for p, s in adj.items() if len(s) == 1]:
            chain, L, x, prev = [leaf], 0.0, leaf, None
            while True:
                nxt = [y for y in adj[x] if y != prev]
                if not nxt or (x != leaf and len(adj[x]) != 2):
                    break
                prev, x = x, nxt[0]
                L += math.dist(prev, x)
                chain.append(x)
            if len(adj[x]) >= 3 and L < max(HALL_SPUR, HALL_SPUR_K * g.boundary.distance(Point(x))):
                cut.append(chain)
        if not cut:
            break
        for chain in cut:
            for a, b in zip(chain, chain[1:]):
                adj[a].discard(b); adj[b].discard(a)
        adj = {p: s for p, s in adj.items() if s}
    lines = []
    for p, s in adj.items():
        for q in s:
            if p < q:
                lines.append([p, q])
    if not lines:
        a, u, _w = _axis(g)
        c = g.minimum_rotated_rectangle.centroid
        big = 1e3
        ax = LineString([(c.x - big * u[0], c.y - big * u[1]), (c.x + big * u[0], c.y + big * u[1])])
        clip = max(parts_lines(ax.intersection(g)), key=lambda e: e.length, default=None)
        if clip is None:
            return np.zeros((0, 2)), []
        cs = [tuple(x) for x in clip.coords]
        lines = [[cs[0], cs[-1]]]
        adj = {cs[0]: {cs[-1]}, cs[-1]: {cs[0]}}
    for p in [p for p, s in adj.items() if len(s) == 1]:   # extend each leaf to the boundary
        q = next(iter(adj[p]))
        d = _unit((p[0] - q[0], p[1] - q[1]))
        ray = LineString([p, (p[0] + 50 * d[0], p[1] + 50 * d[1])])
        hit = ray.intersection(g.boundary)
        if hit.is_empty:
            continue
        e = min(shapely.get_coordinates(hit), key=lambda x: math.dist(p, x))
        if math.dist(p, e) > 1e-6 and g.buffer(1e-6).covers(LineString([p, tuple(e)])):
            lines.append([p, tuple(e)])
    # sample every line at HALL_STEP into one graph
    nodes, index, edges = [], {}, []

    def node(x):
        k = (round(x[0], 6), round(x[1], 6))
        if k not in index:
            index[k] = len(nodes)
            nodes.append(k)
        return index[k]
    for p, q in lines:
        L = math.dist(p, q)
        n = max(1, int(math.ceil(L / HALL_STEP)))
        ids = [node((p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n)) for k in range(n + 1)]
        edges += [(a, b, L / n) for a, b in zip(ids, ids[1:])]
    return np.array(nodes, dtype=float), edges


def parts_lines(geom):
    """The LineString parts of a geometry, any other part dropped."""
    if geom.is_empty:
        return []
    if geom.geom_type == "LineString":
        return [geom]
    if hasattr(geom, "geoms"):
        return [q for x in geom.geoms for q in parts_lines(x)]
    return []


def hall_waste(rooms, doors, entrance):
    """The hallway waste of one unit (author decision, 2026-11-18). The unit's
    rooms typed corridor are joined where closer than OPEN (a split corridor is one hallway) and
    each part gets hall_centreline. Every corridor cell of a HALL_STEP raster belongs to its
    nearest centreline sample, so each sample owns a cross-section of the corridor. The links are
    unit_room_graph's: a door (buffered by ep.DOOR_BUF) touching the corridor and another room of
    the unit, another room closer than OPEN (an open connection), and the entrance door; a link
    sits on every sample owning a cell within HALL_STEP of it. Per end (a leaf of the
    centreline), the end waste is the centreline path from the end to the nearest sample of the
    second link counted from that end (by path distance to each link's nearest sample, so a
    door's near jamb), counting only the links on the end's own connected piece of the centreline;
    an end whose piece holds fewer than two links is wasted whole. The living waste is
    every sample whose cells lie within HALL_LIVING of a living room. Keys: hall_ends,
    hall_length (m of centreline), hall_end_max and hall_end_sum (m, over ends),
    hall_living_depth (m), hall_waste_depth (m, the union of the end and living waste),
    hall_waste_area (m2, the cells of the union), hall_beds (bedroom count), hall_area (m2, the
    hallway parts measured), hall_overwidth_area (m2, hallway area farther than HALL_HALF from the
    centreline: the hallway less the centreline buffered by HALL_HALF), hall_overwidth_share (that
    over hall_area, 0.0 without a hallway) and hall_overwidth_070 and _080 (the area at the
    HALL_HALF_SENS half widths).
    A unit with no corridor has no hallway and so no waste: every value 0 (agent judgment, so the
    measure ranks a unit without a hallway as the best case rather than leaving it out). None
    without the single entrance door."""
    import numpy as np
    import shapely
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial import cKDTree
    if entrance is None:
        return None
    cor = [g for t, g in rooms if t == "corridor" and g.area > 0]
    others = [(t, g) for t, g in rooms if t != "corridor" and g.area > 0]
    livs = [g for t, g in others if t == "living"]
    hall = (shapely.union_all([c.buffer(OPEN / 2, join_style="mitre") for c in cor]).buffer(
        -OPEN / 2, join_style="mitre") if cor else None)
    dbs = [d.buffer(ep.DOOR_BUF) for d in doors]
    dbs = [db for db in dbs if any(db.intersects(g) for _t, g in others)] + [entrance.buffer(ep.DOOR_BUF)]
    out = {"hall_ends": 0, "hall_length": 0.0, "hall_end_max": 0.0, "hall_end_sum": 0.0,
           "hall_living_depth": 0.0, "hall_waste_depth": 0.0, "hall_waste_area": 0.0,
           "hall_beds": sum(t == "bedroom" for t, _g in rooms), "hall_area": 0.0,
           "hall_overwidth_area": 0.0,
           **{f"hall_overwidth_{round(h * 100):03d}": 0.0 for h in HALL_HALF_SENS}}
    for g in parts(hall) if hall is not None else []:
        if g.area < HALL_STEP ** 2:
            continue
        P, E = hall_centreline(g)
        if not len(P) or not E:
            continue
        line = shapely.multilinestrings([[P[a], P[b]] for a, b, _w in E])
        out["hall_area"] += g.area
        for key, r in (("hall_overwidth_area", HALL_HALF),
                       *((f"hall_overwidth_{round(h * 100):03d}", h) for h in HALL_HALF_SENS)):
            out[key] += max(0.0, g.area - g.intersection(line.buffer(r)).area)
        x0, y0, x1, y1 = g.bounds
        gx, gy = np.meshgrid(np.arange(x0 + HALL_STEP / 2, x1, HALL_STEP),
                             np.arange(y0 + HALL_STEP / 2, y1, HALL_STEP))
        cells = shapely.points(gx.ravel(), gy.ravel())
        cells = cells[shapely.contains_xy(g, gx.ravel(), gy.ravel())]
        if not len(cells):
            continue
        own = cKDTree(P).query(shapely.get_coordinates(cells))[1]
        n = len(P)
        a, b, w = zip(*E)
        G = coo_matrix((w, (a, b)), shape=(n, n)).tocsr()
        deg = np.bincount(np.r_[a, b], minlength=n)
        ends = [k for k in range(n) if deg[k] == 1]
        on = []   # per link, the samples it sits on
        links = [db for db in dbs if db.intersects(g)] + [h for _t, h in others if h.distance(g) < OPEN]
        for L in links:
            hit = shapely.dwithin(L, cells, HALL_STEP)
            if hit.any():
                on.append(np.unique(own[hit]))
        waste = np.zeros(n, bool)
        if livs:
            near = np.zeros(len(cells), bool)
            for lv in livs:
                near |= shapely.dwithin(lv, cells, HALL_LIVING)
            liv = np.zeros(n, bool)
            liv[np.unique(own[near])] = True
            # a sample nearest to no cell (samples run closer than the raster pitch where short
            # Voronoi edges meet) joins the stretch when every neighbour of it is in it
            orphan = np.ones(n, bool)
            orphan[own] = False
            nb = [[] for _ in range(n)]
            for x, y, _wt in E:
                nb[x].append(y); nb[y].append(x)
            for _ in range(3):
                liv |= orphan & np.array([bool(s) and all(liv[s]) for s in nb])
        else:
            liv = np.zeros(n, bool)
        D, pred = dijkstra(G, directed=False, indices=ends, return_predecessors=True)
        part_end = []
        for r, e in enumerate(ends):
            # only the links on the end's own piece of the centreline count: the centreline can
            # fall apart into pieces, and a link on another piece is unreachable from this end
            first = sorted((d, j) for j, s in enumerate(on) if np.isfinite(d := D[r][s].min()))
            if len(first) < 2:
                path = np.isfinite(D[r])
                depth = float(sum(wt for x, y, wt in E if path[x] and path[y]))
            else:
                s2 = on[first[1][1]]
                t = s2[np.argmin(D[r][s2])]
                path = np.zeros(n, bool)
                k = t
                while k >= 0:
                    path[k] = True
                    k = pred[r][k]
                depth = float(D[r][t])
            waste |= path
            part_end.append(depth)

        def length(mask):
            return float(sum(wt for x, y, wt in E if mask[x] and mask[y]))
        out["hall_ends"] += len(ends)
        out["hall_length"] += length(np.ones(n, bool))
        out["hall_end_max"] = max([out["hall_end_max"]] + part_end)
        out["hall_end_sum"] += sum(part_end)
        out["hall_living_depth"] += length(liv)
        out["hall_waste_depth"] += length(waste | liv)
        out["hall_waste_area"] += float(np.isin(own, np.flatnonzero(waste | liv)).sum()) * HALL_STEP ** 2
    share = round(out["hall_overwidth_area"] / out["hall_area"], 3) if out["hall_area"] > 0 else 0.0
    out = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in out.items()}
    out["hall_overwidth_share"] = share
    return out


def hall_safe(rooms, doors, entrance):
    """hall_waste, or {"error": text} when it raises, so an error leaves every other value and
    rule untouched and fails the hallway end rule only (_hall_end)."""
    try:
        return hall_waste(rooms, doors, entrance)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


def _with_tail(fn, tail):
    try:
        return fn() + tail
    except Fail as e:
        raise Fail(str(e) + tail, e.where) from None


def run_tier(names, fns):
    """Run one tier's checks (fns, name to a function of no argument) in the order of names,
    first failure in order; returns (table, first failure). An error is a failure."""
    table, first = [], None
    for name in names:
        try:
            table.append((name, "pass", fns[name]()))
        except NotTriggered as e:
            table.append((name, "n/a", str(e)))
        except Exception as e:  # noqa: BLE001
            table.append((name, "fail", str(e) if isinstance(e, Fail) else f"error: {type(e).__name__}: {e}"))
            first = first or name
    return table, first


def practice_tier(sub, F, rate=None, vals=None):
    """Tier 2: run the practice checks in PRACTICE order with the thresholds of the given refusal
    rate (default PRACTICE_RATE); returns (table, first failure, values)."""
    T = PRACTICE_SETS[PRACTICE_RATE if rate is None else rate]
    vals = vals or practice_values(sub, F)
    fns = {"room proportion": lambda: _with_tail(
               lambda: _unit_check(vals, "proportion", T["prop"], lambda v: f"{v:.2f}"),
               reported_tail(vals, ("corner", "living_r1"))),
           "kitchen area": lambda: check_kitchen_area(vals, T),
           "bath area": lambda: _unit_check(vals, "bath", T["bath"], lambda v: f"{v:.2f} m2"),
           "angle regularity": lambda: check_angle_regularity(vals, T),
           "corridor share": lambda: check_corridor_share(vals, T),
           "bath width": lambda: _unit_check(vals, "bath_short", T["bath_short"], lambda v: f"{v:.2f} m"),
           "kitchen shape": lambda: _with_tail(
               lambda: _unit_check(vals, "kitchen_rect", T["kitchen_rect"], lambda v: f"{v:.3f}"),
               reported_tail(vals, ("kitchen_attached",))),
           "glazing area": lambda: check_glazing(vals, T),
           "daylight reach": lambda: check_reach(vals, T),
           "hallway end": lambda: check_hallway_end(vals, T),
           "storeroom ratio": lambda: check_storeroom_ratio(vals, T),
           "area order": lambda: check_area_order(vals, T)}
    table, first = run_tier(PRACTICE, fns)
    return table, first, vals


def preference_tier(vals):
    """Tier 3: run the architects' preference checks in PREFERENCE order on practice_values;
    no rate set, every break counts. Returns (table, first failure)."""
    return run_tier(PREFERENCE, {
        "circulation": lambda: check_circulation(vals),
        "bedroom entry": lambda: check_bedroom_entry(vals),
        "kitchen size": lambda: check_kitchen_size(vals),
        "kitchen proportion": lambda: check_kitchen_proportion(vals),
        "living split": lambda: check_living_split(vals),
        "bathroom count": lambda: check_bathroom_count(vals),
        "bathroom facing": lambda: check_bathroom_facing(vals)})


def practice_other_rates(vals):
    """The practice verdict and first failure at every calibrated rate, for reporting."""
    out = {}
    for rate in sorted(PRACTICE_SETS):
        table, first, _ = practice_tier(None, None, rate, vals)
        det = next((d for n, s, d in table if n == first), None)
        out[f"{rate:.2f}"] = {"verdict": "PASS" if first is None else f"FAIL at {first}",
                              "first_failure": first, "detail": det}
    return out


# ---------------------------------------------------------------- figure

def draw(sub, inst, F, path, title, keep):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MPoly
    b = F["outline"].bounds
    fig, ax = plt.subplots(figsize=(10, 10 * max(0.4, (b[3] + 1) / (b[2] + 1))))
    cmap = plt.get_cmap("tab10")

    def add(g, **kw):
        for q in parts(g):
            ax.add_patch(MPoly(list(q.exterior.coords), closed=True, **kw))
            for h in q.interiors:
                ax.add_patch(MPoly(list(h.coords), closed=True, fc="white", ec=kw.get("ec", "k"),
                                   lw=0.5))
    add(F["outline"], fc="#f4f4f4", ec="black", lw=1.5)
    for t, g in F["core_typed"]:
        add(g, fc={"staircase": "#555555", "elevator": "#999999", "shaft": "#cccccc"}[t],
            ec="black", lw=0.6)
    for g in sub.get("_corridors", []):
        add(g, fc="#ffe9a8", ec="#b08900", lw=0.6)
    for u in sub.get("units", []):
        col = cmap(int(u["unit_index"]) % 10)
        for r in u["rooms"]:
            if "_g" not in r:
                continue
            add(r["_g"], fc=(*col[:3], 0.35 if r["type"] != "balcony" else 0.15), ec=col, lw=0.8)
            p = r["_g"].representative_point()
            ax.text(p.x, p.y, f"{r['type'][:4]}\n{r['_g'].area:.0f}", ha="center", va="center",
                    fontsize=5)
    for d in sub.get("doors", []):
        if "_g" in d:
            add(d["_g"], fc="red" if d["kind"] == "entrance" else "#ff8c00", ec="none")
    for i, r in keep.get("escape", {}).items():
        if r.get("worst"):
            ax.plot(*r["worst"], "kx", ms=6)
            ax.annotate(f"u{i} {r['length']:.1f} m", r["worst"], fontsize=6,
                        xytext=(3, 3), textcoords="offset points")
    ax.set_xlim(b[0] - 1, b[2] + 1); ax.set_ylim(b[1] - 1, b[3] + 1)
    ax.set_aspect("equal"); ax.set_title(title, fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


# ---------------------------------------------------------------- main

def fixed(inst, sub):
    import shapely
    from shapely.geometry import Polygon
    F = {"outline": Polygon(inst["outline"])}
    if inst["condition"] == "given":
        typed = [(c["type"], to_poly(c["polygon"])) for c in inst["cores"]]
    else:
        typed = [(c["type"], c["_g"]) for c in sub.get("cores", []) if "_g" in c]
    F["core_typed"] = typed
    F["core_g"] = [g for _, g in typed]
    F["cores_u"] = shapely.union_all(F["core_g"]) if typed else None
    F["stairs"] = [g for t, g in typed if t == "staircase"]
    F["elevators"] = [g for t, g in typed if t == "elevator"]
    return F


def tables():
    """tables.py (the table rule sets), loaded by path once per process."""
    import importlib.util
    name = "frontier_v1_tables"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / "tables.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def evaluate(inst, text, cell=0.05, parse_error=None, ruleset=None):
    """The three tiers on one output, without file IO: the code ladder (first failure,
    feasibility, repairable failures), the practice tier and the preference tier (each its first
    failure), the held-out measures of the
    output alone, and the measured values. parse_error, when given, is a failure found before this step (the wall-format
    reader, walls.grade_spec): the parse check fails with it and text is not read. Keys starting
    with an underscore carry the parsed output for the caller. ruleset (default RULESET) names the
    rule set: f13 is these tiers alone; a table rule set replaces the six verdict fields with its
    own (tables.verdicts) and adds its statements and preference counts."""
    ruleset = ruleset or RULESET
    table, keep, sub = [], {}, {}
    first = None

    def run(name, fn, *a):
        nonlocal first
        try:
            table.append((name, "pass", fn(*a)))
            return True
        except NotTriggered as e:
            table.append((name, "n/a", str(e)))
            return True
        except Fail as e:
            table.append((name, "fail", str(e)))
            if e.where:
                keep.setdefault("located", {})[name] = e.where
        except Exception as e:  # noqa: BLE001
            table.append((name, "fail", f"error: {type(e).__name__}: {e}"))
        if first is None:
            first = name
        return False

    def skip(name, why):
        nonlocal first
        table.append((name, "skip", why))
        first = first or name

    try:
        if parse_error is not None:
            raise Fail(parse_error)
        sub, det = check_parse(text, inst)
        table.append(("parse", "pass", det))
    except (Fail, ValueError) as e:
        table.append(("parse", "fail", str(e)))
        first = "parse"
    F = fixed(inst, sub if first is None else {})
    measures, ptable, pfirst, pvals, rtable, rfirst = None, [], None, None, [], None
    if first == "parse":
        for n in LADDER[1:]:
            table.append((n, "skip", "parse failed"))
        ptable = [(n, "skip", "parse failed") for n in PRACTICE]
        rtable = [(n, "skip", "parse failed") for n in PREFERENCE]
    else:
        import shapely
        zone = sub["_corridors"] + F["core_g"]
        F["zone_u"] = shapely.union_all(zone) if zone else None
        cs = sub["_corridors"] + F["stairs"]
        F["corr_stair_u"] = shapely.union_all(cs) if cs else None
        run("programme", check_programme, sub, inst, F)
        run("geometry admission", check_admission, sub, inst, F)
        run("wall thickness", check_wall_thickness, sub, inst, F)
        run("tiling", check_tiling, sub, inst, F, keep)
        run("demising", check_demising, sub, inst, F)
        ok_acc = run("unit access", check_access, sub, inst, F)
        run("entrance door width", check_entrance_width, sub, inst, F)
        run("room door width", check_room_door_width, sub, inst, F)
        if ok_acc:
            run("corridor width", check_corridor_width, sub, inst, F, keep)
            run("escape length", check_escape, sub, inst, F, cell, keep)
            if keep.get("escape"):
                run("exit count", check_exits, sub, inst, F, keep)
            else:
                skip("exit count", "escape length did not run")
        else:
            for n in ("corridor width", "escape length", "exit count"):
                skip(n, "unit access failed")
        run("room minimum", check_room_area, sub, inst, F)
        run("window wall", check_window, sub, inst, F)
        try:
            measures = held_out(sub, inst, F, keep)
        except Exception as e:  # noqa: BLE001
            measures = {"error": f"{type(e).__name__}: {e}"}
        try:
            ptable, pfirst, pvals = practice_tier(sub, F)
        except Exception as e:  # noqa: BLE001
            ptable, pfirst = [(PRACTICE[0], "fail", f"error: {type(e).__name__}: {e}")], PRACTICE[0]
        if pvals is None:
            rtable, rfirst = [(PREFERENCE[0], "fail", "error: practice values not measured")], PREFERENCE[0]
        else:
            rtable, rfirst = preference_tier(pvals)
    hard = [n for n, s, _ in table if s in ("fail", "skip") and n not in REPAIRABLE]
    v2 = {}
    if ruleset != "f13":
        v2 = tables().verdicts(sys.modules[__name__], ruleset, sub, F, keep, first != "parse",
                               {n: (s, d) for n, s, d in table + ptable + rtable})
    return {"verdict": "PASS" if first is None else f"FAIL at {first}",
            "first_failure": first,
            "feasible": not hard,
            "hard_failures": hard,
            "repairable_failures": [n for n, s, _ in table if s in ("fail", "skip") and n in REPAIRABLE],
            # null for output that never parsed: no practice or preference rule was graded, and
            # a null is not a pass, so every rate still counts the run as a failure
            # (harness/bench.py RATES)
            "practice_verdict": None if first == "parse" else "PASS" if pfirst is None else f"FAIL at {pfirst}",
            "practice_first_failure": pfirst,
            "preference_verdict": None if first == "parse" else "PASS" if rfirst is None else f"FAIL at {rfirst}",
            "preference_first_failure": rfirst,
            # rule set f13 holds no architects' rule (tier 4, clause C-THREE-VERDICTS): a table rule
            # set replaces both keys through **v2
            "architect_verdict": None if first == "parse" else "PASS",
            "architect_first_failure": None,
            "checks": [{"check": n, "status": s, "detail": d} for n, s, d in table],
            "practice": [{"check": n, "status": s, "detail": d} for n, s, d in ptable],
            "preference": [{"check": n, "status": s, "detail": d} for n, s, d in rtable],
            "practice_rate": PRACTICE_RATE,
            "practice_by_rate": practice_other_rates(pvals) if pvals else None,
            "practice_values": pvals,
            "held_out": measures,
            "escape": {str(k): v for k, v in keep.get("escape", {}).items()},
            "corridor_width": {str(k): v for k, v in keep.get("corridor_width", {}).items()},
            "coverage": keep.get("coverage"),
            "ruleset": ruleset, **v2,
            "_sub": sub, "_F": F, "_keep": keep}


def verdict_line(r):
    return (f"code {r['verdict']}; practice {r['practice_verdict']}; preference {r['preference_verdict']}; "
            f"architects {r['architect_verdict']}")


def grade(fid, cond, text, label, cell=0.05, quiet=False, instances_dir=None, r=None, ruleset=None):
    """Grade one wall-format output (walls.grade_spec, as the harness does) and write its
    record and figure. instances_dir defaults to INSTANCES (instances/rerun150). r, when given,
    is an evaluate result already made (grade_built's), and text is then ignored."""
    inst = json.loads((Path(instances_dir or INSTANCES) / f"{fid}_{cond}.json").read_text(encoding="utf-8"))
    if r is None:
        r, _, _ = walls().grade_spec(inst, text, cell, ruleset=ruleset)
    sub, F, keep, measures = r.pop("_sub"), r.pop("_F"), r.pop("_keep"), r["held_out"]
    hard = r["hard_failures"]
    feasibility = "feasible" if not hard else f"infeasible at {hard[0]}"
    line = f"floor {fid} cores-{cond} [{label}]: {verdict_line(r)}"
    fig = OUT_ROOT / "figures" / f"{fid}_{cond}_{label}.png"
    try:
        draw(sub, inst, F, fig, line, keep)
    except Exception as e:  # noqa: BLE001
        print(f"(figure not drawn: {e})")
    rec = grade_record(fid, cond, label, r, cell)
    (OUT_ROOT / "out" / f"{fid}_{cond}_{label}_grade.json").write_text(json.dumps(rec, indent=1),
                                                                   encoding="utf-8")
    if not quiet:
        print(line)
        print(f"feasibility: {feasibility}" + (
            f" (repairable failures: {', '.join(r['repairable_failures'])})"
            if r["repairable_failures"] else ""))
        print(f"{'check':<20} {'status':<6} detail")
        for c in r["checks"]:
            print(f"{c['check']:<20} {c['status']:<6} {c['detail']}")
        for tier in ("practice", "preference"):
            print(f"{tier} tier:")
            for c in r[tier]:
                print(f"{c['check']:<20} {c['status']:<6} {c['detail']}")
        print(f"held-out: {json.dumps(measures)}")
        print(f"figure: {fig}")
    return rec


def grade_record(fid, cond, label, r, cell):
    """The grade record of one evaluate() result (its underscore keys already popped): the
    one shape written by grade() and by the harness."""
    hard = r["hard_failures"]
    feasibility = "feasible" if not hard else f"infeasible at {hard[0]}"
    return {"floor_id": fid, "condition": cond, "label": label, "verdict": r["verdict"],
            "first_failure": r["first_failure"], "feasibility": feasibility,
            "repairable_failures": r["repairable_failures"],
            "practice_verdict": r["practice_verdict"],
            "practice_first_failure": r["practice_first_failure"],
            "preference_verdict": r["preference_verdict"],
            "preference_first_failure": r["preference_first_failure"],
            "architect_verdict": r["architect_verdict"],
            "architect_first_failure": r["architect_first_failure"],
            "checks": r["checks"], "practice": r["practice"], "preference": r["preference"],
            "practice_rate": r["practice_rate"], "practice_by_rate": r["practice_by_rate"],
            "practice_values": r["practice_values"],
            "held_out": r["held_out"], "escape": r["escape"], "corridor_width": r["corridor_width"],
            "format": r.get("format"), "cell": cell, "ruleset": r["ruleset"],
            **{k: r[k] for k in ("practice_rules_broken", "unit_scores", "statements", "preferences",
                                 "preferences_met", "preferences_applicable")
               if k in r}}


def walls():
    """walls/walls.py, loaded by path. It loads this grader back as frontier_v1_grade; the alias
    keeps one copy of it in the process."""
    import importlib.util
    sys.modules.setdefault("frontier_v1_grade", sys.modules[__name__])
    name = "frontier_v1_walls"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, HERE / "walls" / "walls.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def grade_built(fid, cond, quiet=False, instances_dir=None, ruleset=None):
    """Grade the built floor of an instance set (its answers/<fid>.json) through the wall path,
    walls.grade_built, as a participant's answer is graded (the first author, 2026-11-15). Writes the
    restated wall spec to out/<fid>_<cond>_built.json beside the usual record and figure."""
    d = Path(instances_dir or INSTANCES)
    inst = json.loads((d / f"{fid}_{cond}.json").read_text(encoding="utf-8"))
    ans = json.loads((d / "answers" / f"{fid}.json").read_text(encoding="utf-8"))
    r, _, _, spec = walls().grade_built(inst, ans, ruleset=ruleset)
    (OUT_ROOT / "out" / f"{fid}_{cond}_built.json").write_text(json.dumps(spec), encoding="utf-8")
    return grade(fid, cond, None, "built", quiet=quiet, instances_dir=d, r=r)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("floor_id", type=int, nargs="?")
    ap.add_argument("condition", choices=["given"], nargs="?")
    ap.add_argument("output", nargs="?")
    ap.add_argument("--built", action="store_true")
    ap.add_argument("--built-all", action="store_true")
    ap.add_argument("--label")
    ap.add_argument("--cell", type=float, default=0.05)
    ap.add_argument("--instances-dir", type=Path, default=INSTANCES,
                    help="instance files to grade against (default instances/rerun150)")
    ap.add_argument("--ruleset", default=RULESET, help=f"the rule set to grade by (default {RULESET})")
    a = ap.parse_args()
    for d in ("out", "figures"):
        (OUT_ROOT / d).mkdir(exist_ok=True)
    if a.built_all:
        keys = sorted((int(p.stem.split("_")[0]), p.stem.split("_")[1])
                      for p in a.instances_dir.glob("*_*.json"))
        for fid, cond in keys:
            rec = grade_built(fid, cond, quiet=True, instances_dir=a.instances_dir, ruleset=a.ruleset)
            fails = [c for c in rec["checks"] if c["status"] in ("fail", "skip")]
            hard = [c for c in fails if c["check"] not in REPAIRABLE]
            rep = [c for c in fails if c["check"] in REPAIRABLE]
            ea = (rec["held_out"] or {}).get("edge_alignment") or {}
            al = "; ".join(f"{k} {v['mean_deg']} deg, {v['share_within_2']} within 2 deg"
                           for k, v in ea.items() if k != "dominant_dirs")
            pf = [("practice", c) for c in rec["practice"] if c["status"] == "fail"]
            pf += [("preference", c) for c in rec["preference"] if c["status"] == "fail"]
            print(f"{fid} {cond}: {rec['feasibility']} (graded verdict {verdict_line(rec)})"
                  + "".join(f"\n    {c['check']}: {c['detail']}" for c in hard)
                  + "".join(f"\n    {t}, {c['check']}: {c['detail']}" for t, c in pf)
                  + "".join(f"\n    repairable, {c['check']}: {c['detail']}" for c in rep)
                  + (f"\n    edge alignment: {al}; dominant {ea.get('dominant_dirs')}"
                     if ea else ""))
        return
    if a.floor_id is None or a.condition is None:
        ap.error("give floor_id and condition")
    if a.built:
        grade_built(a.floor_id, a.condition, instances_dir=a.instances_dir, ruleset=a.ruleset)
        return
    if not a.output:
        ap.error("give an output file or --built")
    path = Path(a.output)
    grade(a.floor_id, a.condition, path.read_text(encoding="utf-8", errors="replace"),
          a.label or path.stem, a.cell, instances_dir=a.instances_dir, ruleset=a.ruleset)


if __name__ == "__main__":
    main()
