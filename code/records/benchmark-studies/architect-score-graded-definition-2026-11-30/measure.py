"""Measure plans into per-unit rows for the graded architects' unit score of 2026-11-30.

Every quantity that score.py and bands.json read is measured here, and nothing else. The plan is regraded by
the harness's grading path (walls.grade_spec) so that statement results and geometry come from one parse; the
geometry readings are the grader's own functions (archshape, archgeo, archplan, tables, grade). Run from the
repository root of a checkout at freeze 16, with the data path set:

    $env:MSD_V2_DATA = "<repo>\\data\\msd\\v2"
    python -E -B <this folder>\\measure.py tasks.jsonl --out rows.jsonl [--procs 3]
    python -E -B <this folder>\\measure.py --plan layout.json --floor 1708 --out rows.jsonl
    python -E -B <this folder>\\measure.py --built 1708 2994 --out rows.jsonl

A tasks file holds one JSON object per plan: {"column", "agent", "floor", "layout"}; "layout" is the path of
a wall-format plan, or null for the built plan of the floor (its answer reversed to the wall format).
Instances are read from --instances (default benchmark/instances/rerun150: <floor>_given.json and
answers/<floor>.json). Output: one JSON row per unit, keyed by column, agent, floor and unit_index.
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
from pathlib import Path  # noqa: E402

MAIN = ("living", "dining", "kitchen", "bedroom")
_LOADED: dict = {}


def mods(repo):
    """Grader modules of the checkout at `repo`, loaded once per process."""
    if not _LOADED:
        bench = Path(repo).resolve() / "benchmark"
        sys.path.insert(0, str(bench))
        sys.path.insert(0, str(bench / "harness"))
        import grade as G
        W = G.walls()
        sys.modules["walls"] = W
        REV = W._load("frontier_v1_walls_reverse", W.HERE / "reverse.py")
        TB = G.tables()
        _LOADED.update(G=G, W=W, REV=REV, TB=TB, AG=TB._arch_module("archgeo"), AP=TB._arch_module("archplan"),
                       AS=TB._arch_module("archshape"),
                       CL={TB.cell_id(c): c for c in TB.load_clauses() if "v2" in (c.get("ruleset") or [])})
    return _LOADED


def r3(x):
    """Every measured number is rounded to 3 decimals before the bands read it."""
    if x is None:
        return None
    if isinstance(x, float):
        return None if math.isnan(x) else round(x, 3)
    return x


# ------------------------------------------------------------------ statements on a unit

def stmt_units(s, n):
    """Units on which a statement fails: by_unit when the grader gives it; else the units its detail names
    ('unit N'); else every unit of the plan."""
    bu = s.get("by_unit")
    if bu:
        return {int(k) for k, v in bu.items() if v == "fail"}
    if s.get("status") != "fail":
        return set()
    named = sorted({int(m) for m in re.findall(r"\bunit (\d+)\b", s.get("detail") or "")})
    if named:
        return {i for i in named if i < n}
    return set(range(n))


# ------------------------------------------------------------------ shape of a main room

def ports_of(M, ug, i, theta):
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


def shape_room(M, ug, i):
    """Inscribed share (archshape.max_rect on the room turned to archshape.dominant_angle and cleaned by
    archshape._simplify), fill of the minimum rotated rectangle, the largest arm outside the rectangle, and the
    living room's pinch."""
    from shapely import affinity
    AS, AG, AP = M["AS"], M["AG"], M["AP"]
    g0 = ug.geoms[i]
    out = {"type": ug.types[i]}
    mr = g0.minimum_rotated_rectangle.area
    out["fill_mrr"] = r3(g0.area / mr) if mr > 0 else None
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
    out["inscribed_share"] = r3(min(1.0, rect.area / g0.area))
    arms = []
    for p in AG.polys(s.difference(rect)):
        p = AS._largest(p.buffer(-0.03, join_style="mitre").buffer(0.03, join_style="mitre"))
        if p is None or p.area < AS.ARM_MIN:
            continue
        arms.append(p)
    if arms:
        a = max(arms, key=lambda p: p.area)
        pb = a.buffer(AS.PORT_IN)
        held = 0
        for pg in ports_of(M, ug, i, theta):
            m, mm = (pg.area, pg.intersection(pb).area) if pg.area > 0 else (pg.length, pg.intersection(pb).length)
            held += m > 0 and mm / m >= 0.5
        out["arm"] = {"share": r3(a.area / g0.area), "disc_w": r3(AG.disc_w(a)), "ports": held}
    if ug.types[i] == "living":
        pv = M["CL"]["arch.living_pinch"]["values"]
        out["living_pinch_break"] = AP._pinched(g0, pv["width_m"] / 2, pv["part_m2"])
    return out


# ------------------------------------------------------------------ narrow pieces

def narrow_room(M, ug, i):
    """archgeo.residue on the room turned to its minimum rotated rectangle (arch.narrow_piece's reading); width =
    archgeo.disc_w of the largest piece, or of the whole room when the whole room is narrow."""
    from shapely import affinity
    AG = M["AG"]
    v = M["CL"]["arch.narrow_piece"]["values"]
    g = ug.geoms[i]
    whole, ps = AG.residue(affinity.rotate(g, -AG.room_mrr(ug, i)[2], origin=g.centroid), v["width_m"])
    if whole:
        return {"break": True, "width": r3(AG.disc_w(g))}
    if not ps:
        return None
    big = max(ps, key=lambda p: p.area)
    return {"break": any(p.area >= v["piece_area_min_m2"] - 1e-9 for p in ps), "width": r3(AG.disc_w(big))}


# ------------------------------------------------------------------ access graph

def access(M, G, u):
    """Entry room type; typed triples from - through - to (through = a room on every path from the entrance room
    to the reached room, over tables.Unit.nbr); the rooms joined to each balcony; kitchen, dining and living pairs
    not joined directly, with the room types on every shortest path between them."""
    TB = M["TB"]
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
                        if len(paths) >= 12:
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


# ------------------------------------------------------------------ faults named in the notes

def entrance_any_door(G, ug):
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
    k = dd / 2 + 0.2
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


def notes_quantities(M, G, u, ug):
    """Quantities for faults his notes name that no statement measures."""
    AG = M["AG"]
    typ = ug.types
    n = len(typ)
    A = [ug.area(i) for i in range(n)]
    idx = lambda t: [i for i in range(n) if typ[i] == t]  # noqa: E731
    net = sum(A[i] for i in range(n) if typ[i] != "balcony")
    bath, bed, kit, liv, din, cor = (idx(x) for x in ("bathroom", "bedroom", "kitchen", "living", "dining", "corridor"))
    q = {}
    if bath and net > 0:
        q["bath_total_share"] = r3(sum(A[i] for i in bath) / net)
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
        q["corridor_mean_width_m"] = r3(ca / L) if L > 0 else None
    if din and liv:
        q["dining_over_living"] = r3(max(A[i] for i in din) / max(A[i] for i in liv))
    own = 0
    for b in bath:
        nb = [j for j in u.nbr[b] if typ[j] != "balcony"]
        if len(nb) == 1 and typ[nb[0]] == "bedroom":
            own += 1
    if len(bath) >= 2 and len(bed) >= 2:
        q["two_two_none_own"] = own == 0
    try:
        hits = entrance_any_door(G, ug)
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


# ------------------------------------------------------------------ one unit, one plan

def measure_unit(M, G, u, stmts, n):
    TB, AG = M["TB"], M["AG"]
    ug = AG.from_unit(G, u)
    typ = ug.types
    A = [ug.area(i) for i in range(len(typ))]
    row = {"fails": sorted(s["id"] for s in stmts if u.index in stmt_units(s, n))}
    rooms = {}
    for i, t in enumerate(typ):
        if t in MAIN:
            try:
                rooms[TB._name(u, i)] = shape_room(M, ug, i)
            except Exception as ex:  # noqa: BLE001
                rooms[TB._name(u, i)] = {"type": t, "error": f"{type(ex).__name__}: {ex}"[:160]}
    row["rooms"] = rooms
    nar = {}
    for i, t in enumerate(typ):
        if t == "balcony":
            continue
        try:
            x = narrow_room(M, ug, i)
        except Exception as ex:  # noqa: BLE001
            x = {"error": f"{type(ex).__name__}: {ex}"[:160]}
        if x is not None:
            nar[TB._name(u, i)] = x
    row["narrow"] = nar
    try:
        row["access"] = access(M, G, u)
    except Exception as ex:  # noqa: BLE001
        row["access"] = {"error": f"{type(ex).__name__}: {ex}"[:160]}
    net = sum(A[i] for i, t in enumerate(typ) if t != "balcony")
    kit, liv, bed, cor = (ug.idx(x) for x in ("kitchen", "living", "bedroom", "corridor"))
    S = {"net_area": r3(net)}
    if kit and liv:
        S["kitchen_over_living"] = r3(max(A[i] for i in kit) / max(A[i] for i in liv))
    if liv and bed:
        S["living_over_bedroom"] = r3(max(A[i] for i in liv) / max(A[i] for i in bed))
    if net > 0:
        S["living_share"] = r3(sum(A[i] for i in liv) / net) if liv else None
        S["kitchen_share"] = r3(sum(A[i] for i in kit) / net) if kit else None
        S["corridor_share"] = r3(sum(A[i] for i in cor) / net)
    lr = {}
    for i, t in enumerate(typ):
        if t == "living":
            s, lo, _a = AG.room_mrr(ug, i)
            lr[TB._name(u, i)] = r3(lo / s) if s > 0 else None
    S["living_long_over_short"] = lr
    row["sizes"] = S
    try:
        row["notes"] = notes_quantities(M, G, u, ug)
    except Exception as ex:  # noqa: BLE001
        row["notes"] = {"error": f"{type(ex).__name__}: {ex}"[:160]}
    return row


def plan_text(M, inst_dir, floor, layout):
    inst = json.loads((inst_dir / f"{floor}_given.json").read_text(encoding="utf-8"))
    if layout is None:
        ans = json.loads((inst_dir / "answers" / f"{floor}.json").read_text(encoding="utf-8"))
        return inst, json.dumps(M["REV"].reverse(ans, inst, M["G"]))
    return inst, Path(layout).read_text(encoding="utf-8", errors="replace")


def job(t):
    repo, inst_dir, task = t
    M = mods(repo)
    G, TB = M["G"], M["TB"]
    base = {"column": task.get("column", "built"), "agent": task.get("agent", "built"), "floor": task["floor"]}
    try:
        inst, text = plan_text(M, Path(inst_dir), task["floor"], task.get("layout"))
        r, _ans, _rep = M["W"].grade_spec(inst, text, 0.05, False)
        if "_sub" not in r or not r.get("statements"):
            return [{**base, "error": "no parse or no statements"}]
        units = TB.units_of(G, r["_sub"], r["_F"])
        rows = []
        for u in units:
            row = {**base, "unit_index": u.index}
            try:
                row.update(measure_unit(M, G, u, r["statements"], len(units)))
            except Exception as ex:  # noqa: BLE001
                row["error"] = f"{type(ex).__name__}: {str(ex)[:200]}"
            rows.append(row)
        return rows
    except Exception as ex:  # noqa: BLE001
        return [{**base, "error": f"{type(ex).__name__}: {str(ex)[:300]}"}]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tasks", nargs="?", help="JSON-lines tasks file")
    ap.add_argument("--plan", help="one wall-format plan (layout.json)")
    ap.add_argument("--floor", type=int, help="floor id of --plan")
    ap.add_argument("--column", default="plan")
    ap.add_argument("--agent", default="plan")
    ap.add_argument("--built", type=int, nargs="*", help="floor ids whose built plans are measured")
    ap.add_argument("--instances", default=str(Path("benchmark") / "instances" / "rerun150"))
    ap.add_argument("--repo", default=".", help="repository root of a checkout at freeze 16")
    ap.add_argument("--out", required=True)
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if not os.environ.get("MSD_V2_DATA"):
        sys.exit("set MSD_V2_DATA to the MSD v2 data folder")
    tasks = []
    if a.tasks:
        tasks += [json.loads(x) for x in Path(a.tasks).read_text(encoding="utf-8").splitlines() if x.strip()]
    if a.plan:
        tasks.append({"column": a.column, "agent": a.agent, "floor": a.floor, "layout": a.plan})
    for fid in a.built or []:
        tasks.append({"column": "built", "agent": "built", "floor": fid, "layout": None})
    jobs = [(str(Path(a.repo).resolve()), str(Path(a.instances).resolve()), t) for t in tasks]
    if a.procs > 1:
        from multiprocessing import Pool
        with Pool(a.procs) as p:
            res = p.map(job, jobs, chunksize=1)
    else:
        res = [job(j) for j in jobs]
    errs = 0
    with Path(a.out).open("w", encoding="utf-8") as fh:
        for rows in res:
            for r in rows:
                errs += "error" in r
                fh.write(json.dumps(r) + "\n")
    print(f"plans {len(tasks)}, units {sum(len(x) for x in res)}, rows with an error {errs}")


if __name__ == "__main__":
    main()
