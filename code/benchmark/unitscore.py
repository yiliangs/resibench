"""The architects' unit score: the graded definition of 2026-11-30 with the two corrections of 2026-12-01.

One module holds the whole score of a unit: its measurement (read with the grader's own geometry, through
grade, tables, archgeo, archplan and archshape), the cut ladder, the programme correction (a unit missing a
kitchen, a living room or a bathroom takes a death cut per missing type) and the bedroom-door correction (the
death cut of arch.bedroom_entry becomes a graded cut where every bedroom has a correct entry). Every step,
band and constant is read from unit_score.json beside this file; the records are
records/benchmark-studies/architect-score-graded-definition-2026-11-30.md (measure.py, score.py, bands.json)
and records/benchmark-studies/architect-score-corrections-2026-12-01.md (apply_programme.py,
apply_bedroom_door.py), whose behaviour this module reproduces.

A unit is disqualified if and only if one of its cuts has the step death.

    rows = score_units(G, r["_sub"], tables.units_of(G, r["_sub"], r["_F"]), r["statements"])
    plan_score(rows), critical(rows)
"""
from __future__ import annotations

import json
import math
import re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAMS = HERE / "unit_score.json"
_CACHE: dict = {}


def params():
    """The content of unit_score.json, read once per process."""
    if "B" not in _CACHE:
        _CACHE["B"] = json.loads(PARAMS.read_text(encoding="utf-8"))
    return _CACHE["B"]


def _mods(G):
    """The grader's modules this score reads, reached from the grade module G (tables by G.tables, the
    architects' measures by tables._arch_module) and cached once per process."""
    if "M" not in _CACHE:
        TB = G.tables()
        AG = TB._arch_module("archgeo")
        AP = TB._arch_module("archplan")
        AS = TB._arch_module("archshape")
        CL = {TB.cell_id(c): c for c in TB.load_clauses() if "v2" in (c.get("ruleset") or [])}
        _CACHE["M"] = {"G": G, "TB": TB, "AG": AG, "AP": AP, "AS": AS, "CL": CL}
    return _CACHE["M"]


def _r(x):
    """A measured number rounded to the digits of readings.digits before a band reads it."""
    if x is None:
        return None
    if isinstance(x, float):
        return None if math.isnan(x) else round(x, params()["readings"]["digits"])
    return x


# ------------------------------------------------------------------ the ladder

class Ladder:
    def __init__(self, B=None):
        B = B or params()
        self.B = B
        self.steps = [s["step"] for s in B["ladder"]["steps"]]
        self.rank = {s: i for i, s in enumerate(self.steps)}
        self.points = {s["step"]: s["points"] for s in B["ladder"]["steps"]}
        self.eps = B["readings"]["tolerance"]

    def worse(self, a, b):
        return a if self.rank[a] >= self.rank[b] else b

    def milder(self, st, n):
        return self.steps[max(0, self.rank[st] - n)]

    def read(self, x, spec):
        """The step of value x under one band specification (readings in unit_score.json)."""
        e = self.eps
        if spec["reading"] == "at_least":
            for b, st in spec["bands"]:
                if x >= b - e:
                    return st
            return spec["otherwise"]
        if spec["reading"] == "up_to":
            bd, st = spec["bounds"], spec["steps"]
            if x <= bd[0] + e:
                return "none"
            for b, s in zip(bd[1:-1], st[:-1]):
                if x <= b + e:
                    return s
            return st[-2] if x < bd[-1] - e else st[-1]
        if spec["reading"] == "under":
            for b, st in spec["bands"]:
                if x < b:
                    return st
            return "none"
        raise ValueError(spec["reading"])


def _ladder():
    if "L" not in _CACHE:
        _CACHE["L"] = Ladder(params())
    return _CACHE["L"]


def ladder_score(cuts, B=None):
    """(score, uncapped score, disqualified) of a list of cuts ({"step", "points"}): the cuts are applied
    largest first, each taking points / constant of what is left above the floor; a death cut takes nothing
    and caps the score at the death cap."""
    B = B or params()
    Lad = B["ladder"]
    K, lo, hi = Lad["constant"]["value"], Lad["floor"]["value"], Lad["top"]["value"]
    dq = any(c["step"] == "death" for c in cuts)
    left = hi - lo
    for c in sorted(cuts, key=lambda c: -(c["points"] if c["step"] != "death" else -1)):
        p = c["points"] if c["step"] != "death" else 0
        left -= left * p / K
    raw = lo + left
    sc = min(raw, Lad["death_cap"]["value"]) if dq else raw
    d = B["readings"]["score_digits"]
    return round(sc, d), round(raw, d), dq


# ------------------------------------------------------------------ statements on a unit

def stmt_units(s, n):
    """Units on which a statement fails: by_unit when the grader gives it; else the units its detail names
    ('unit N'); else every unit of the plan (placement in unit_score.json)."""
    bu = s.get("by_unit")
    if bu:
        return {int(k) for k, v in bu.items() if v == "fail"}
    if s.get("status") != "fail":
        return set()
    named = sorted({int(m) for m in re.findall(r"\bunit (\d+)\b", s.get("detail") or "")})
    if named:
        return {i for i in named if i < n}
    return set(range(n))


# ------------------------------------------------------------------ measurement of a unit

def _ports_of(M, ug, i, theta):
    """Doors and openings of room i, turned with the room (archshape.niches' port rule)."""
    from shapely import affinity
    AS = M["AS"]
    ports = []
    for _k, dg, _w, db in ug.dbuf:
        if db.intersects(ug.geoms[i]):
            ports.append(affinity.rotate(dg, -theta, origin=(0, 0)))
    for j, h in enumerate(ug.geoms):
        if j != i and ug.geoms[i].distance(h) < AS.OPEN:
            st = ug.geoms[i].boundary.intersection(h.buffer(AS.OPEN))
            if st.length >= AS.OPEN_MIN:
                ports.append(affinity.rotate(st, -theta, origin=(0, 0)))
    return ports


def _shape_room(M, ug, i):
    """Inscribed share (archshape.max_rect on the room turned to archshape.dominant_angle and cleaned by
    archshape._simplify), fill of the minimum rotated rectangle, the largest arm outside the rectangle, and the
    living room's pinch."""
    from shapely import affinity
    AS, AG, AP = M["AS"], M["AG"], M["AP"]
    ms = params()["measurement"]
    g0 = ug.geoms[i]
    out = {"type": ug.types[i]}
    mr = g0.minimum_rotated_rectangle.area
    out["fill_mrr"] = _r(g0.area / mr) if mr > 0 else None
    g = AS._largest(g0)
    theta = AS.dominant_angle(g)
    s = AS._simplify(affinity.rotate(g, -theta, origin=(0, 0)))
    if s is None or s.area <= 0:
        out["error"] = "no simplified shape"
        return out
    rect = AS.max_rect(s)
    if rect is None:
        out["error"] = "no inscribed rectangle"
        return out
    out["inscribed_share"] = _r(min(1.0, rect.area / g0.area))
    arms = []
    cl = ms["arm_clean_m"]
    for p in AG.polys(s.difference(rect)):
        p = AS._largest(p.buffer(-cl, join_style="mitre").buffer(cl, join_style="mitre"))
        if p is None or p.area < AS.ARM_MIN:
            continue
        arms.append(p)
    if arms:
        a = max(arms, key=lambda p: p.area)
        pb = a.buffer(AS.PORT_IN)
        held = 0
        for pg in _ports_of(M, ug, i, theta):
            m, mm = (pg.area, pg.intersection(pb).area) if pg.area > 0 else (pg.length, pg.intersection(pb).length)
            held += m > 0 and mm / m >= ms["port_share"]
        out["arm"] = {"share": _r(a.area / g0.area), "disc_w": _r(AG.disc_w(a)), "ports": held}
    if ug.types[i] == "living":
        pv = M["CL"]["arch.living_pinch"]["values"]
        out["living_pinch_break"] = AP._pinched(g0, pv["width_m"] / 2, pv["part_m2"])
    return out


def _narrow_room(M, ug, i):
    """archgeo.residue on the room turned to its minimum rotated rectangle (arch.narrow_piece's reading); width =
    archgeo.disc_w of the largest piece, or of the whole room when the whole room is narrow."""
    from shapely import affinity
    AG = M["AG"]
    v = M["CL"]["arch.narrow_piece"]["values"]
    g = ug.geoms[i]
    whole, ps = AG.residue(affinity.rotate(g, -AG.room_mrr(ug, i)[2], origin=g.centroid), v["width_m"])
    if whole:
        return {"break": True, "width": _r(AG.disc_w(g))}
    if not ps:
        return None
    big = max(ps, key=lambda p: p.area)
    return {"break": any(p.area >= v["piece_area_min_m2"] - 1e-9 for p in ps), "width": _r(AG.disc_w(big))}


def _access(M, u):
    """Entry room type; typed triples from - through - to (through = a room on every path from the entrance room
    to the reached room, over tables.Unit.nbr); the rooms joined to each balcony; kitchen, dining and living pairs
    not joined directly, with the room types on every shortest path between them."""
    TB = M["TB"]
    cap = params()["measurement"]["path_cap"]
    typ = u.types
    n = len(typ)
    out = {"entry": None if u.entry is None else typ[u.entry], "triples": [], "pairs": [], "balconies": []}
    if u.entry is not None:
        base = TB._reach(u, u.entry, set())
        cut = {x: base - TB._reach(u, u.entry, {x}) - {x} for x in base if x != u.entry}
        dom = {y: {u.entry} | {x for x, c in cut.items() if y in c} for y in base}
        for y in sorted(base):
            if y == u.entry or typ[y] == "balcony":
                continue
            for x in [x for x in dom[y] if x != y]:
                if typ[x] == "corridor":
                    continue
                if x == u.entry:
                    frm = "entrance"
                else:
                    ds = [d for d in dom[x] if d != x]
                    frm = typ[max(ds, key=lambda d: len(dom[d]))]
                out["triples"].append({"from": frm, "through": typ[x], "to": typ[y]})
    kdl = [k for k in range(n) if typ[k] in ("kitchen", "dining", "living")]
    order = {"kitchen": 0, "dining": 1, "living": 2}
    for a in kdl:
        for b in kdl:
            if a >= b or typ[a] == typ[b]:
                continue
            a2, b2 = (b, a) if order[typ[a]] > order[typ[b]] else (a, b)
            row = {"pair": f"{typ[a2]}-{typ[b2]}"}
            if u.nbr[a2].get(b2) is not None:
                row["joined"] = True
            else:
                row["joined"] = None
                dist = {a2: 0}
                q = [a2]
                while q:
                    x = q.pop(0)
                    for y in u.nbr[x]:
                        if y not in dist:
                            dist[y] = dist[x] + 1
                            q.append(y)
                if b2 in dist:
                    paths = []

                    def back(y, acc):
                        if len(paths) >= cap:
                            return
                        if y == a2:
                            paths.append(acc[::-1])
                            return
                        for x in u.nbr[y]:
                            if dist.get(x) == dist[y] - 1:
                                back(x, acc + [x])
                    back(b2, [])
                    row["via"] = sorted({"-".join(typ[x] for x in p[1:]) for p in paths})
                else:
                    row["via"] = None
            out["pairs"].append(row)
    for k in range(n):
        if typ[k] == "balcony":
            out["balconies"].append({"from": sorted(typ[j] for j in u.nbr[k])})
    return out


def _entrance_any_door(G, ug):
    """archgeo.entrance_view's frame (grade._mrr_frame, grade.FACE_SIGHT_GAP) widened to every room door: the
    number of doors in straight view of the entrance door."""
    import shapely
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    ent = ug.u["ent"]
    if len(ent) != 1:
        return None
    U = unary_union(ug.geoms)
    free = U.union(unary_union([db for _k, _g, _w, db in ug.dbuf])) if ug.dbuf else U
    c, u, n, w, dd = G._mrr_frame(ent[0])
    k = dd / 2 + params()["measurement"]["view_reach_m"]
    pa = shapely.Point(c[0] + n[0] * k, c[1] + n[1] * k)
    pb = shapely.Point(c[0] - n[0] * k, c[1] - n[1] * k)
    if U.distance(pb) < U.distance(pa):
        n = (-n[0], -n[1])
    hits = 0
    for kind, g, _w, _db in ug.dbuf:
        if kind == "entrance" or g.equals(ent[0]):
            continue
        bc = G._mrr_frame(g)[0]
        dx, dy = bc[0] - c[0], bc[1] - c[1]
        if dx * n[0] + dy * n[1] <= 0 or abs(dx * u[0] + dy * u[1]) > w / 2:
            continue
        if LineString([c, bc]).difference(free).length <= G.FACE_SIGHT_GAP:
            hits += 1
    return hits


def _notes_quantities(M, u, ug):
    """Quantities for faults his notes name that no statement measures."""
    G, AG = M["G"], M["AG"]
    typ = ug.types
    n = len(typ)
    A = [ug.area(i) for i in range(n)]
    idx = lambda t: [i for i in range(n) if typ[i] == t]  # noqa: E731
    net = sum(A[i] for i in range(n) if typ[i] != "balcony")
    bath, bed, kit, liv, din, cor = (idx(x) for x in ("bathroom", "bedroom", "kitchen", "living", "dining", "corridor"))
    q = {}
    if bath and net > 0:
        q["bath_total_share"] = _r(sum(A[i] for i in bath) / net)
    if cor:
        from shapely.ops import unary_union
        ca = sum(A[i] for i in cor)
        un = unary_union([ug.geoms[i].buffer(AG.OPEN / 2, join_style="mitre") for i in cor]).buffer(
            -AG.OPEN / 2, join_style="mitre")
        L = 0.0
        for part in AG.polys(un):
            try:
                _P, E = G.hall_centreline(part)
                L += sum(e[2] for e in E)
            except Exception:  # noqa: BLE001
                pass
        q["corridor_mean_width_m"] = _r(ca / L) if L > 0 else None
    if din and liv:
        q["dining_over_living"] = _r(max(A[i] for i in din) / max(A[i] for i in liv))
    own = 0
    for b in bath:
        nb = [j for j in u.nbr[b] if typ[j] != "balcony"]
        if len(nb) == 1 and typ[nb[0]] == "bedroom":
            own += 1
    if len(bath) >= 2 and len(bed) >= 2:
        q["two_two_none_own"] = own == 0
    try:
        hits = _entrance_any_door(G, ug)
        if hits is not None:
            q["view_door_hits"] = hits
    except Exception as ex:  # noqa: BLE001
        q["view_error"] = f"{type(ex).__name__}: {ex}"[:80]
    if kit and cor and liv:
        ko = max(ug.openl(k, c) for k in kit for c in cor)
        lo = max(ug.openl(x, c) for x in liv for c in cor)
        ldoor = any(ug.hasdoor(x, c) for x in liv for c in cor)
        q["kitchen_open_living_closed"] = ko >= G.CONNECT_OPEN - 1e-9 and lo < G.CONNECT_OPEN - 1e-9 and ldoor
    if ug.outline is not None:
        _ok, cs, rs, _m = G.corners_c(list(zip(ug.types, ug.geoms)), ug.outline)
        held = sorted(rs[c[2]][0] for c in cs if abs(c[4] - 90) <= G.CORNER_OBLIQUE)
        q["corner_rooms"] = held
        q["bath_corner_no_bed"] = "bathroom" in held and "bedroom" not in held
    return q


def measure_unit(M, u, stmts, n):
    """Every quantity the cuts read, for one tables.Unit: the statements failing on it, the shape and narrow
    pieces of its rooms, its access graph, its sizes and the quantities of the notes. A room or a part whose
    reading raises carries an error and costs nothing."""
    TB, AG = M["TB"], M["AG"]
    B = params()
    ug = AG.from_unit(M["G"], u)
    typ = ug.types
    A = [ug.area(i) for i in range(len(typ))]
    row = {"fails": sorted(s["id"] for s in stmts if u.index in stmt_units(s, n))}
    rooms = {}
    for i, t in enumerate(typ):
        if t in B["shape"]["rooms"]:
            try:
                rooms[TB._name(u, i)] = _shape_room(M, ug, i)
            except Exception as ex:  # noqa: BLE001
                rooms[TB._name(u, i)] = {"type": t, "error": f"{type(ex).__name__}: {ex}"[:160]}
    row["rooms"] = rooms
    nar = {}
    for i, t in enumerate(typ):
        if t == "balcony":
            continue
        try:
            x = _narrow_room(M, ug, i)
        except Exception as ex:  # noqa: BLE001
            x = {"error": f"{type(ex).__name__}: {ex}"[:160]}
        if x is not None:
            nar[TB._name(u, i)] = x
    row["narrow"] = nar
    try:
        row["access"] = _access(M, u)
    except Exception as ex:  # noqa: BLE001
        row["access"] = {"error": f"{type(ex).__name__}: {ex}"[:160]}
    net = sum(A[i] for i, t in enumerate(typ) if t != "balcony")
    kit, liv, bed, cor = (ug.idx(x) for x in ("kitchen", "living", "bedroom", "corridor"))
    S = {"net_area": _r(net)}
    if kit and liv:
        S["kitchen_over_living"] = _r(max(A[i] for i in kit) / max(A[i] for i in liv))
    if liv and bed:
        S["living_over_bedroom"] = _r(max(A[i] for i in liv) / max(A[i] for i in bed))
    if net > 0:
        S["living_share"] = _r(sum(A[i] for i in liv) / net) if liv else None
        S["kitchen_share"] = _r(sum(A[i] for i in kit) / net) if kit else None
        S["corridor_share"] = _r(sum(A[i] for i in cor) / net)
    lr = {}
    for i, t in enumerate(typ):
        if t == "living":
            s, lo, _a = AG.room_mrr(ug, i)
            lr[TB._name(u, i)] = _r(lo / s) if s > 0 else None
    S["living_long_over_short"] = lr
    row["sizes"] = S
    try:
        row["notes"] = _notes_quantities(M, u, ug)
    except Exception as ex:  # noqa: BLE001
        row["notes"] = {"error": f"{type(ex).__name__}: {ex}"[:160]}
    return row


# ------------------------------------------------------------------ cuts

def _get(row, path):
    x = row
    for k in path.split("."):
        x = (x or {}).get(k)
    return x


def _shape_cuts(row, L, B, add):
    S = B["shape"]
    rcs = []
    for room, s in (row.get("rooms") or {}).items():
        t = s.get("type")
        if t not in S["rooms"] or "error" in s:
            continue
        rec = {"room": room, "type": t}
        d = None if s.get("inscribed_share") is None else round(1 - s["inscribed_share"], B["readings"]["digits"])
        rec["d"] = d
        st = L.read(d, S["rooms"][t]) if d is not None else "none"
        if t == "living":
            f = s.get("fill_mrr")
            if f is not None:
                st = L.worse(st, L.read(f, S["living_fill"]))
            if s.get("living_pinch_break"):
                st = L.worse(st, S["living_pinch"]["step"])
        arm = s.get("arm") or {}
        pr = S["passage_relief"]
        if (arm.get("ports", 0) >= pr["min_ports"] and (arm.get("disc_w") or 0) >= pr["min_width_m"] - L.eps
                and (arm.get("share") or 1) <= pr["max_share"] + L.eps and st != "none"):
            st = L.milder(st, pr["steps_milder"])
        rec["driver"] = "shape"
        nw = (row.get("narrow") or {}).get(room)
        if nw is not None and nw.get("break"):
            fl = L.worse(S["narrow_floor"]["step"], L.read(nw.get("width") or 0.0, B["narrow_width"]))
            rec["narrow_width"] = nw.get("width")
            if L.rank[st] < L.rank[fl]:
                rec["driver"] = "narrow"
            st = L.worse(st, fl)
        rec["step"] = st
        rcs.append(rec)
    hit = [rc for rc in rcs if rc["step"] != "none"]
    if hit:
        w = max(hit, key=lambda rc: (L.rank[rc["step"]], rc["d"] or 0))
        add("shape", w["type"] + ("_narrow" if w["driver"] == "narrow" else ""),
            w["narrow_width"] if w["driver"] == "narrow" else w["d"], w["step"], room=w["room"])
        fr = S["further_rooms"]
        more = [rc["room"] for rc in hit if rc is not w and L.rank[rc["step"]] >= L.rank[fr["min_step"]]]
        if more:
            add("shape", "further_rooms", more, "extra", pts=min(fr["max_points"], fr["points_each"] * len(more)))


def _narrow_cut(row, L, B, add):
    no = B["narrow_other_rooms"]
    nw = [(room, x) for room, x in (row.get("narrow") or {}).items()
          if room.split(" ")[0] in no["types"] and x.get("break")]
    if nw:
        room, x = min(nw, key=lambda rx: rx[1].get("width") or 0)
        add("narrow", room.split(" ")[0], x.get("width"), L.read(x.get("width") or 0.0, B["narrow_width"]), room=room)


def _through_step(C, th, to):
    for r in C["through"]:
        if r["through"] == th and (r["reached"] == "*" or to in r["reached"]):
            return r["step"]
    return C["through_other_types"]["step"]


def _access_cuts(row, L, B, add):
    C = B["connectivity"]
    A = row.get("access") or {}
    fails = set(row.get("fails") or [])
    s3, seen = [], set()
    for t in A.get("triples", []):
        k = (t["through"], t["to"])
        if k in seen:
            continue
        seen.add(k)
        st = _through_step(C, *k)
        if st != "none":
            s3.append(("through_" + "_".join(k), f"{t['from']}-{t['through']}-{t['to']}", st))
    for b in A.get("balconies", []):     # a balcony joined to one room only is reached only through it
        if len(b["from"]) == 1:
            k = (b["from"][0], "balcony")
            if k not in seen:
                seen.add(k)
                st = _through_step(C, *k)
                if st != "none":
                    s3.append(("through_" + "_".join(k), f"?-{k[0]}-balcony", st))
    est = C["entry"]["rules"].get(A.get("entry"), "none")
    if est != "none":
        s3.append(("entry_" + A["entry"], A["entry"], est))
    for s in C["statements"]:
        if s["statement"] in fails:
            s3.append((s["statement"], "fails", s["step"]))
    death = any(x[2] == "death" for x in s3)
    P = C["pairs"]
    for p in A.get("pairs", []):
        if p.get("joined") is not None:
            continue
        via = p.get("via")
        txt = " | ".join(via) if via else "no path"
        if p["pair"] == "kitchen-dining" and not (death and P["kitchen-dining"]["unless_death_in_family"]):
            s3.append(("pair_kitchen_dining", txt, P["kitchen-dining"]["not_joined"]))
        elif p["pair"] == "dining-living":
            if via and any(all(x == "corridor" for x in v.split("-")) for v in via):
                s3.append(("pair_dining_living_corridor", txt, P["dining-living"]["via_corridor_only"]))
            elif via and any("kitchen" in v.split("-") for v in via):
                s3.append(("pair_dining_living_kitchen", txt, P["dining-living"]["via_kitchen"]))
        elif p["pair"] == "kitchen-living" and not via:
            s3.append(("pair_kitchen_living_no_path", txt, P["kitchen-living"]["no_path"]))
    fb = C["fallback"]
    if fb["statement"] in fails and not any(L.rank[x[2]] >= L.rank["solid"] for x in s3):
        s3.append((fb["statement"] + "_fallback", "fails", fb["step"]))
    for kind, val, st in s3:
        if st != "none":
            add("connectivity", kind, val, st)


def _quantity_cuts(row, L, B, add):
    for q in B["quantities"]:
        val, step = {}, "none"
        for p in q["parts"]:
            x = _get(row, p["source"])
            if isinstance(x, dict):
                xs = [v for v in x.values() if v is not None]
                x = max(xs) if xs else None
            val[p["label"]] = x
            if x is not None:
                step = L.worse(step, L.read(x, p))
        add(q["family"], q["kind"], val if len(val) > 1 else next(iter(val.values())), step)
    for y in B["yes_no"]:
        x = _get(row, y["source"])
        if x is not None and x is not False and (x is True or x >= y.get("min", 1)):
            add(y["family"], y["kind"], x, y["step"])
    fails = set(row.get("fails") or [])
    for f in B["flat"]:
        if f["statement"] in fails:
            add("flat", f["statement"], "fails", f["step"])


def cuts_of(row, extra=None, B=None, L=None):
    """The cuts of a measured unit in the order of the graded definition: shape, narrow, connectivity, sizes,
    yes or no, flat; then `extra` (family, kind, value, step), the bedroom-door cut, added after the flat
    cuts as the correction record adds it, so the connectivity fallback and the kitchen-dining exemption do
    not see it."""
    B = B or params()
    L = L or _ladder()
    cuts = []

    def add(family, kind, value, step, room=None, pts=None):
        if step == "none":
            return
        c = {"id": f"{family}.{kind}", "step": step, "points": L.points[step] if pts is None else pts,
             "value": value}
        if room:
            c["room"] = room
        cuts.append(c)
    _shape_cuts(row, L, B, add)
    _narrow_cut(row, L, B, add)
    _access_cuts(row, L, B, add)
    _quantity_cuts(row, L, B, add)
    if extra:
        add(*extra)
    return cuts


# ------------------------------------------------------------------ the two corrections

def bedroom_links(G, u):
    """Every link of every bedroom of the unit, as the grader reads links (grade.typed_room_graph over the
    unit's rooms and the floor's doors): {"beds": [{"bed", "links": [{"to", "type", "cat", "door", "open",
    "public", "allowed"}]}]}. A link is allowed to a grade.PUBLIC_TYPES room, a balcony, or a grade.BED_OWN
    room whose only link is that bedroom."""
    typ = u.types
    E = G.typed_room_graph([g for _, g in u.rooms], u.doors)
    adj = defaultdict(set)
    for a, b in E:
        adj[a].add(b)
        adj[b].add(a)
    beds = []
    for a, ta in enumerate(typ):
        if ta != "bedroom":
            continue
        links = []
        for b in sorted(adj[a]):
            e = E[(min(a, b), max(a, b))]
            own = typ[b] in G.BED_OWN and adj[b] == {a}
            ok = typ[b] in G.PUBLIC_TYPES or typ[b] == "balcony" or own
            cat = f"{typ[b]} shared" if typ[b] in G.BED_OWN else typ[b]
            links.append({"to": b, "type": typ[b], "cat": cat, "door": e["door"], "open": e["open"],
                          "public": typ[b] in G.PUBLIC_TYPES, "allowed": ok})
        beds.append({"bed": a, "links": links})
    return {"beds": beds}


def _through_pairs(cuts):
    """Unordered type pairs of the through-room cuts (connectivity.through_<through>_<to>)."""
    P = set()
    pre = "connectivity.through_"
    for c in cuts:
        if c["id"].startswith(pre):
            th, to = c["id"][len(pre):].split("_", 1)
            P.add(frozenset((th, to)))
    return P


def decide(cuts, link, B=None):
    """The bedroom-door correction on a unit whose arch.bedroom_entry fails: (outcome, extra cut or None).
    `cuts` are the unit's cuts before the correction (their through-room cuts name the pairs already cut);
    `link` is bedroom_links(G, u). outcome: no_entry (a bedroom has no public link: the death cut stays),
    no_offence (no link the rule refuses: the death cut stays), double (every refused link is already cut
    as a through room: the death cut goes, nothing is added), or the step of the added cut."""
    B = B or params()
    C = B["corrections"]["bedroom_door"]
    beds = link["beds"]
    if any(not any(lk["public"] for lk in b["links"]) for b in beds):
        return "no_entry", None
    off = [(b["bed"], lk) for b in beds for lk in b["links"] if not lk["allowed"]]
    if not off:
        return "no_offence", None
    tp = _through_pairs(cuts)
    keep, val = [], []
    for bed, lk in off:
        step = C["class_step"].get(lk["cat"], C["other_step"])
        if frozenset(("bedroom", lk["type"])) in tp:
            continue
        keep.append(step)
        val.append(f"bedroom {bed}-{lk['type']} {lk['to']} ({'door' if lk['door'] else 'open'}, {lk['cat']}, {step})")
    if not keep:
        return "double", None
    L = Ladder(B)
    worst = max(keep, key=lambda s: L.rank[s])
    return worst, (C["family"], C["kind"], val, worst)


def missing_rooms(types, B=None):
    """The programme correction: the needed room types (exactly kitchen, living, bathroom) a unit lacks."""
    B = B or params()
    return [t for t in B["corrections"]["programme"]["needed"] if t not in types]


# ------------------------------------------------------------------ the unit score

def score_unit(G, u, stmts, n):
    """{"score", "score_uncapped", "disqualified", "cuts"} of one tables.Unit of a plan of n units."""
    M = _mods(G)
    B = params()
    L = _ladder()
    row = measure_unit(M, u, stmts, n)
    cuts = cuts_of(row, None, B, L)
    BD = B["corrections"]["bedroom_door"]
    if BD["statement"] in row["fails"]:
        outcome, extra = decide(cuts, bedroom_links(G, u), B)
        if outcome not in ("no_entry", "no_offence"):
            cuts = cuts_of(dict(row, fails=[f for f in row["fails"] if f != BD["statement"]]), extra, B, L)
    PG = B["corrections"]["programme"]
    for t in missing_rooms(u.types, B):
        cuts.append({"id": f"{PG['family']}.{PG['kind_prefix']}{t}", "step": PG["step"],
                     "points": L.points[PG["step"]], "value": None})
    sc, raw, dq = ladder_score(cuts, B)
    return {"score": sc, "score_uncapped": raw, "disqualified": dq, "cuts": cuts}


def score_units(G, sub, units, stmts) -> list[dict]:
    """One row per unit, in unit order: {"unit", "score", "score_uncapped", "disqualified", "cuts": [{"id",
    "step", "points", "value", and "room" for a cut of one room}]}, or {"unit", "error"} when the unit's
    measurement raises. G is the grade module, sub the parsed submission (r["_sub"]), units
    tables.units_of(G, sub, F), stmts the plan's statement dicts."""
    n = len(units)
    out = []
    for u in units:
        try:
            out.append({"unit": u.index, **score_unit(G, u, stmts, n)})
        except Exception as ex:  # noqa: BLE001
            out.append({"unit": u.index, "error": f"{type(ex).__name__}: {ex}"})
    return out


def plan_score(rows):
    """{"score": mean unit score, "lowest": lowest unit score, "disqualified": any unit disqualified} over the
    rows without an error; None fields when there is none (ladder.plan in unit_score.json)."""
    ok = [r for r in rows if "error" not in r]
    if not ok:
        return {"score": None, "lowest": None, "disqualified": None}
    return {"score": round(sum(r["score"] for r in ok) / len(ok), params()["readings"]["score_digits"]),
            "lowest": min(r["score"] for r in ok), "disqualified": any(r["disqualified"] for r in ok)}


def critical(rows):
    """The first critical fault of a plan's unit rows, in unit order then cut order: (unit index, cut id)
    of a cut of step death, or (unit index, "error") of a unit that could not be measured, since an error
    is a failure; None when there is none (clause V2-VERDICT-ARCHITECTS)."""
    for r in rows:
        if "error" in r:
            return r.get("unit"), "error"
        for c in r.get("cuts") or []:
            if c["step"] == "death":
                return r["unit"], c["id"]
    return None
