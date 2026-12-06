"""Freeze-13 postmortem, geometry part: corridor surplus, relocation, controlled unit corridor
excess, uncounted places and kitchen tests, per vendor and cell against the built plans.

Usage, from the repository root (a worktree or the main checkout):

    python -E papers/paper2/f13/geometry.py [--cache <dir>] [--boot 2000]

Writes geometry.md and geometry.json beside this file, in papers/paper2/f13/. Deterministic
for a fixed set of ledger rows: every bootstrap
draws from one numpy generator seeded 20261123. The live Qwen ledger is re-read on every run, so
its rows grow while that batch runs.

Inputs (the first of this checkout and its parents that holds the freeze-13 ledgers, since the
runs are untracked and live in the main checkout)
    benchmark/harness/runs/rerun-claude-f13/ledger.jsonl      4 cells
    benchmark/harness/runs/rerun-codex-f13/ledger.jsonl       implicit-tools, explicit-grader
    benchmark/harness/runs/rerun-codex-once-f13/ledger.jsonl  implicit-once, explicit-once
    benchmark/harness/runs/rerun-qwen-f13/ledger.jsonl        4 cells, read line by line, a
        malformed (half-written) line skipped; the last row per (vendor, cell, floor) is kept
    <record>/work/layout.json   the plan of each row (record relative to that checkout)
    benchmark/instances/rerun150/<fid>_given.json and answers/<fid>.json  instance and built plan
    benchmark/grade.py, benchmark/walls/walls.py, benchmark/walls/reverse.py  of that checkout

Geometry: a plan is rebuilt as the grader rebuilds it (walls.parse_spec, walls.convert,
grade.check_parse); a built plan as grade_built does (reverse.py restates it in the wall format,
then the same path). "Parsed" = this rebuild succeeds. "All-tier pass" = the ledger row's
verdict, practice_verdict and preference_verdict are all PASS (for the Claude rows regraded
from freeze 12, the ledger carries the freeze-13 verdicts). Per-plan geometry is cached under
--cache, keyed by the SHA-256 of the plan text, so a rerun reads only new plans.

Definitions
    plate           outline area of the instance.
    public share    summed area of the public corridors (sub["_corridors"]) over the plate.
    in-unit share   summed area of the rooms typed corridor over the plate.
    surplus         plan share minus built share of the same floor, percentage points (pp).
    unit corridor share  rooms typed corridor over the unit's net area (every room but balconies),
                    0 for a unit with no corridor (grade.corridor_values; controlled.py).
    pairing         a generated unit pairs with the built unit of the same floor and programme
                    index (unit_index); an unmatched index is dropped.
    margin to +10%  (1.10 x programme net_area - unit net area) / programme net_area, pp of the
                    target; small or negative = at or past the +10 per cent limit.
    controlled excess  covariates of papers/paper2/corridor/controlled.py (unit net area, bedroom
                    class 1, 2, 3+ against 0, long over short side of the unit's closed outline,
                    entry depth over sqrt(area)); the 0.95 conditional quantile is fitted on the
                    complete built units of all built floors read (linear programme, the
                    QuantileRegressor highs fit with alpha 0); a unit is above when its corridor
                    share exceeds its fitted line.
    untouched corridor  a public corridor piece of positive area that no entrance door lies within
                    tol of (shapely distance between the door geometry and the piece), tol 0.05
                    and 0.10 m; a plan is flagged when any piece is untouched.
    balcony off outline  a room typed balcony whose distance to the outline boundary exceeds
                    0.05 or 0.50 m; a plan is flagged when any balcony is off.
    kitchen joined  the unit's room graph (grade.unit_room_graph: rooms within grade.OPEN, or a
                    door touching both) holds an edge between the kitchen and a living room; a
                    unit is "not joined" when any kitchen lacks one. Measured over units with a
                    kitchen and a living room. The grader's reported kitchen_attached (a door, or
                    grade.KITCHEN_OPEN of opening) is given beside it.
    route via corridor  among units not joined: the fewest-rooms route from a kitchen to a living
                    room is longer, or absent, once rooms typed corridor are removed, so every
                    shortest route passes an in-unit corridor.
    no exposed corner  grade.corners_c(rooms, outline)[0] is False, over units with a living
                    room (S12 of papers/paper2/extra_stats.py).
    interval        2.5 and 97.5 percentiles of B bootstrap replicates resampling floors with
                    replacement (one plan per floor and cell, its units carried with it).
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
import math
import os
import sys
import tempfile
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LEDGERS = ["rerun-claude-f13", "rerun-codex-f13", "rerun-codex-once-f13", "rerun-qwen-f13"]
ROOT = next(p for p in (HERE, *HERE.parents)
            if (p / "benchmark" / "harness" / "runs" / LEDGERS[0] / "ledger.jsonl").is_file())
RUNS = ROOT / "benchmark" / "harness" / "runs"
INST = ROOT / "benchmark" / "instances" / "rerun150"
os.environ.setdefault("MSD_V2_DATA", str(ROOT / "data" / "msd" / "v2"))
sys.path.insert(0, str(ROOT / "benchmark"))
import grade as G  # noqa: E402
import shapely  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from scipy.optimize import linprog  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

W = G.walls()
sys.modules.setdefault("walls", W)   # reverse.py does `from walls import`
REV = W._load("frontier_v1_walls_reverse", W.HERE / "reverse.py")

SEED = 20261123
VENDORS = ["claude", "codex", "qwen"]
CELLS = ["implicit-once", "implicit-tools", "explicit-once", "explicit-grader"]
COMPARE = [("explicit-once", "implicit-once"), ("explicit-grader", "implicit-once"),
           ("explicit-grader", "explicit-once"), ("implicit-tools", "implicit-once")]
CLOSE = 0.30        # m, controlled.py: unit room union closed by this across wall gaps
CACHE_VERSION = 1


# ------------------------------------------------------------------ geometry of one plan
def unit_covariates(rs, uni, ring, ds, area):
    """controlled.py unit_table covariates: proportion and normalised entry depth."""
    s_short, s_long = G.mrr_sides(uni)
    zone = uni.buffer(G.WIN_TOL, join_style="mitre")
    fac = [ring.intersection(zone)] + [g.exterior.intersection(zone) for t, g in rs if t == "balcony"]
    fac = [f for f in fac if not f.is_empty and f.length > 0]
    fac_u = shapely.union_all(fac) if fac else None
    depth = min(d["_g"].centroid.distance(fac_u) for d in ds) if ds and fac_u is not None else None
    return (s_long / s_short if s_short > 0 else None,
            depth / math.sqrt(area) if depth is not None and area > 0 else None)


def kitchen_route(rooms, doors):
    """(joined, route_via_corridor) over rooms [(type, geometry)] of positive area; None, None
    without a kitchen and a living room."""
    kit = [i for i, (t, _) in enumerate(rooms) if t == "kitchen"]
    liv = {i for i, (t, _) in enumerate(rooms) if t == "living"}
    if not kit or not liv:
        return None, None
    E = G.unit_room_graph([g for _, g in rooms], doors)
    adj = defaultdict(set)
    for a, b in E:
        adj[a].add(b)
        adj[b].add(a)

    def dist(src, banned):
        seen, front, d = {src}, [src], 0
        while front:
            if any(x in liv for x in front):
                return d
            nxt = []
            for x in front:
                for y in adj[x]:
                    if y not in seen and y not in banned:
                        seen.add(y)
                        nxt.append(y)
            front, d = nxt, d + 1
        return None
    cor = {i for i, (t, _) in enumerate(rooms) if t == "corridor"}
    joined = all(adj[k] & liv for k in kit)
    via = None
    if not joined:
        via = False
        for k in kit:
            if adj[k] & liv:
                continue
            a, b = dist(k, set()), dist(k, cor)
            if a is not None and (b is None or b > a):
                via = True
    return joined, via


def plan_geometry(inst, text):
    """Measures of one wall-format plan, or {"error": ...} when it does not rebuild."""
    try:
        ans, _ = W.convert(inst, W.parse_spec(text, inst))
        sub, _ = G.check_parse(json.dumps(ans), inst)
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}
    outline = Polygon(inst["outline"])
    ring = outline.exterior
    plate = outline.area
    prog = {p["unit_index"]: p for p in inst["programme"]}
    emap, _ = G.entrance_map(sub)
    doors = [d["_g"] for d in sub["doors"]]
    ents = [d["_g"] for d in sub["doors"] if d.get("kind") == "entrance"]
    cors = [g for g in sub["_corridors"] if g.area > 0]
    untouched = {str(t): sum(1 for c in cors if not any(e.distance(c) <= t for e in ents))
                 for t in (0.05, 0.10)}
    bal = [r["_g"] for u in sub["units"] for r in u["rooms"] if r["type"] == "balcony" and r["_g"].area > 0]
    off = {str(t): sum(1 for b in bal if b.distance(ring) > t) for t in (0.05, 0.50)}
    units = []
    for u in sub["units"]:
        ui = u["unit_index"]
        rooms = [(r["type"], r["_g"]) for r in u["rooms"]]
        rs = [(t, g) for t, g in rooms if g.area > 0]
        net_rooms = [g for t, g in rs if t != "balcony"]
        area = sum(g.area for g in net_rooms)
        ca = sum(g.area for t, g in rs if t == "corridor")
        prop = edn = None
        if net_rooms:
            uni = shapely.union_all(net_rooms).buffer(CLOSE, join_style="mitre").buffer(-CLOSE, join_style="mitre")
            if not uni.is_empty:
                prop, edn = unit_covariates(rs, uni, ring, emap.get(ui, []), area)
        joined, via = kitchen_route(rs, doors)
        kl = G.kitchen_living(rooms, doors)
        attached = all(k["door"] or k["open"] >= G.KITCHEN_OPEN for k in kl) if kl is not None else None
        corner = None
        if any(t == "living" for t, _ in rs):
            try:
                corner = bool(G.corners_c(rooms, outline)[0])
            except Exception:  # noqa: BLE001
                corner = None
        p = prog.get(ui, {})
        units.append({"ui": ui, "net": round(area, 4), "corr": round(ca, 4),
                      "share": round(ca / area, 5) if area > 0 else 0.0,
                      "target": p.get("net_area"), "bed": sum(1 for t, _ in rs if t == "bedroom"),
                      "prop": prop, "edn": edn, "joined": joined, "via": via,
                      "attached": attached, "corner": corner})
    return {"plate": plate, "pub": sum(g.area for g in cors),
            "inu": sum(x["corr"] for x in units), "n_cor": len(cors), "untouched": untouched,
            "n_bal": len(bal), "off": off, "units": units}


def cached(cache, key, fn):
    p = cache / f"{key}.json"
    if p.is_file():
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            if d.get("v") == CACHE_VERSION:
                return d["m"]
        except (OSError, ValueError):
            pass
    with contextlib.redirect_stdout(io.StringIO()):
        m = fn()
    p.write_text(json.dumps({"v": CACHE_VERSION, "m": m}), encoding="utf-8")
    return m


def inst_of(fid):
    return json.loads((INST / f"{fid}_given.json").read_text(encoding="utf-8"))


def built_geometry(cache, fid):
    def make():
        inst = inst_of(fid)
        ans = json.loads((INST / "answers" / f"{fid}.json").read_text(encoding="utf-8"))
        return plan_geometry(inst, json.dumps(REV.reverse(ans, inst, G)))
    return cached(cache, f"built_{fid}", make)


UNIT_KEYS = ["proportion", "kitchen", "bath", "angle", "bath_short", "kitchen_rect", "glazing", "reach",
             "store_ratio", "corr_width", "corr_share", "living_r1", "corner", "kitchen_attached",
             "storage_present", "bed_bath_walk_max"]


def pv_subset(pv):
    """The practice_values entries the held-out table reads, units keyed by int unit_index."""
    if not pv or not pv.get("units"):
        return None
    us = {}
    for k, u in pv["units"].items():
        x = {key: u.get(key) for key in UNIT_KEYS}
        h = u.get("hall") if isinstance(u.get("hall"), dict) else {}
        x["hall_end_max"] = h.get("hall_end_max")
        x["hall_overwidth_area"] = h.get("hall_overwidth_area")
        us[int(k)] = x
    return {"units": us, "align_share": pv.get("align_share"), "corridor_share": pv.get("corridor_share")}


def rebuild(inst, text):
    ans, _ = W.convert(inst, W.parse_spec(text, inst))
    sub, _ = G.check_parse(json.dumps(ans), inst)
    return sub


def built_pv(cache, fid):
    """grade.practice_values of the built plan, set up as grade.evaluate sets it up."""
    def make():
        inst = inst_of(fid)
        ans = json.loads((INST / "answers" / f"{fid}.json").read_text(encoding="utf-8"))
        try:
            sub = rebuild(inst, json.dumps(REV.reverse(ans, inst, G)))
            F = G.fixed(inst, sub)
            zone = sub["_corridors"] + F["core_g"]
            F["zone_u"] = shapely.union_all(zone) if zone else None
            cs = sub["_corridors"] + F["stairs"]
            F["corr_stair_u"] = shapely.union_all(cs) if cs else None
            return pv_subset(json.loads(json.dumps(G.practice_values(sub, F), default=str)))
        except Exception as e:  # noqa: BLE001
            return {"error": f"{type(e).__name__}: {e}"}
    return cached(cache, f"bpv_{fid}", make)


def corridor_polys(cache, h, fid, text):
    """WKT of the public corridor union and the in-unit corridor union of one plan."""
    def make():
        try:
            sub = rebuild(inst_of(fid), text)
        except Exception as e:  # noqa: BLE001
            return {"error": f"{type(e).__name__}: {e}"}
        pub = [g for g in sub["_corridors"] if g.area > 0]
        inu = [r["_g"] for u in sub["units"] for r in u["rooms"] if r["type"] == "corridor" and r["_g"].area > 0]
        wk = lambda gs: shapely.to_wkt(shapely.union_all(gs).buffer(0), rounding_precision=3) if gs else None  # noqa: E731
        return {"pub": wk(pub), "inu": wk(inu)}
    return cached(cache, f"poly_{h}", make)


def grade_record_path(r, v, c, fid):
    """The freeze-13 grade record of a ledger row: the regrade folder for rows regraded from
    freeze 12, else <record>/grade.json."""
    if r.get("regrade"):
        return RUNS / f"rerun-{v}-f13" / "grade" / f"{v}_{fid}_{c}_s1.json"
    return ROOT / str(r.get("record") or "").replace("\\", "/") / "grade.json"


# ------------------------------------------------------------------ rows
def load_rows():
    """The last row per (vendor, cell, floor) of the four ledgers; malformed lines skipped."""
    rows = {}
    for name in LEDGERS:
        p = RUNS / name / "ledger.jsonl"
        try:
            lines = p.read_bytes().decode("utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                r = json.loads(line)
                k = (r["vendor"], r["cell"], int(r["floor_id"]))
            except (ValueError, KeyError, TypeError):
                continue
            rows[k] = r
    return rows


def plan_rows(cache):
    out = []
    for (v, c, fid), r in sorted(load_rows().items()):
        lay = ROOT / str(r.get("record") or "").replace("\\", "/") / "work" / "layout.json"
        text = h = None
        if not r.get("record") or not lay.is_file():
            m = {"error": "no layout.json"}
        else:
            text = lay.read_text(encoding="utf-8", errors="replace")
            h = hashlib.sha256(f"{fid}\n{text}".encode("utf-8")).hexdigest()[:24]
            m = cached(cache, f"plan_{h}", lambda: plan_geometry(inst_of(fid), text))
        pv = ho = None
        gp = grade_record_path(r, v, c, fid)
        if gp.is_file():
            try:
                g = json.loads(gp.read_text(encoding="utf-8"))
                pv, ho = pv_subset(g.get("practice_values")), g.get("held_out")
            except (OSError, ValueError):
                pass
        # Mirrors benchmark/harness/bench.py RATES["all"]: a timed-out run passes no tier.
        allp = not r.get("timed_out") and r.get("verdict") == r.get("practice_verdict") == r.get("preference_verdict") == "PASS"
        out.append({"vendor": v, "cell": c, "fid": fid, "allpass": allp, "m": m, "pv": pv,
                    "ho": ho if isinstance(ho, dict) else None, "text": text, "h": h})
    return out


# ------------------------------------------------------------------ statistics
class Boot:
    def __init__(self, B):
        self.B = B
        self.rng = np.random.default_rng(SEED)

    def idx(self, n):
        return self.rng.integers(0, n, size=(self.B, n))

    def mean(self, x):
        x = np.asarray(x, float)
        if len(x) == 0:
            return None, None, None
        r = x[self.idx(len(x))].mean(axis=1)
        return float(x.mean()), float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))

    def ratio(self, num, den):
        num, den = np.asarray(num, float), np.asarray(den, float)
        if den.sum() == 0:
            return None, None, None
        i = self.idx(len(num))
        d = den[i].sum(axis=1)
        r = np.where(d > 0, num[i].sum(axis=1) / np.where(d > 0, d, 1), np.nan)
        return (float(num.sum() / den.sum()), float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5)))

    def ratio_diff(self, n1, d1, n0, d0):
        a = [np.asarray(x, float) for x in (n1, d1, n0, d0)]
        if a[1].sum() == 0 or a[3].sum() == 0:
            return None, None, None
        i = self.idx(len(a[0]))
        s = [x[i].sum(axis=1) for x in a]
        with np.errstate(invalid="ignore", divide="ignore"):
            r = s[0] / s[1] - s[2] / s[3]
        est = a[0].sum() / a[1].sum() - a[2].sum() / a[3].sum()
        return float(est), float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5))


def ci(t, k=2, scale=1.0):
    if t is None or t[0] is None:
        return "n/a"
    e, lo, hi = (scale * x for x in t)
    return f"{e:+.{k}f} [{lo:+.{k}f}, {hi:+.{k}f}]"


def cip(t, k=1):
    if t is None or t[0] is None:
        return "n/a"
    e, lo, hi = (100 * x for x in t)
    return f"{e:.{k}f} [{lo:.{k}f}, {hi:.{k}f}]"


def jt(t, scale=1.0):
    return None if t is None or t[0] is None else [round(scale * x, 5) for x in t]


def table(head, body):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(x) for x in r) + " |" for r in body]
    return "\n".join(out)


def shares(m):
    return 100 * m["pub"] / m["plate"], 100 * m["inu"] / m["plate"]


def fit_q95(X, y):
    """Linear quantile regression at 0.95 by linear programme (QuantileRegressor, alpha 0, highs)."""
    n, p = X.shape
    q = 0.95
    c = np.concatenate([np.zeros(2 * p), q * np.ones(n), (1 - q) * np.ones(n)])
    A = np.hstack([X, -X, np.eye(n), -np.eye(n)])
    res = linprog(c, A_eq=A, b_eq=y, bounds=(0, None), method="highs")
    return res.x[:p] - res.x[p:2 * p]


def design(us):
    return np.array([[1.0, u["net"], min(u["bed"], 3) == 1, min(u["bed"], 3) == 2, min(u["bed"], 3) == 3,
                      u["prop"], u["edn"]] for u in us], dtype=float)


def complete(u):
    return u["prop"] is not None and u["edn"] is not None


def pairs(grp, v, c1, c0):
    A = {p["fid"]: p for p in grp.get((v, c1), [])}
    B0 = {p["fid"]: p for p in grp.get((v, c0), [])}
    sh = sorted(set(A) & set(B0))
    return [A[f] for f in sh], [B0[f] for f in sh]


# ------------------------------------------------------------------ held-out measures and the relocation test
def _mean(xs):
    xs = [x for x in xs if x is not None]
    return float(np.mean(xs)) if xs else None


def _unit_diff(pu, bu, key, sgn, none_zero=False):
    """Mean over units paired by programme index of sgn * (plan - built)."""
    if pu is None or bu is None:
        return None
    out = []
    for ui, u in pu.items():
        b = bu.get(ui)
        if b is None:
            continue
        x, y = u.get(key), b.get(key)
        if none_zero:
            x, y = x or 0.0, y or 0.0
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool) \
                and not isinstance(y, bool):
            out.append(sgn * (x - y))
    return _mean(out)


def _bad_share(units, pred):
    vals = [pred(u) for u in units]
    vals = [v for v in vals if v is not None]
    return float(np.mean(vals)) if vals else None


def _share_diff(pu, bu, pred):
    a, b = _bad_share(pu, pred), _bad_share(bu, pred)
    return None if a is None or b is None else a - b


def _pv_units(pv):
    return None if not pv or "units" not in pv else {int(k): v for k, v in pv["units"].items()}


def _geo_units(m):
    return {u["ui"]: u for u in m["units"]}


def _pv(key, sgn):
    return lambda p, bm, bp: _unit_diff(_pv_units(p["pv"]), _pv_units(bp), key, sgn)


def _pv_share(pred):
    return lambda p, bm, bp: (None if not p["pv"] or not bp or "units" not in bp else
                              _share_diff(list(_pv_units(p["pv"]).values()), list(_pv_units(bp).values()), pred))


def _geo_share(pred):
    return lambda p, bm, bp: _share_diff(p["m"]["units"], bm["units"], pred)


def _netdev(p, bm, bp):
    bu = _geo_units(bm)
    d = [100 * (abs(u["net"] / u["target"] - 1) - abs(bu[u["ui"]]["net"] / u["target"] - 1))
         for u in p["m"]["units"] if u["target"] and u["ui"] in bu]
    return _mean(d)


def _floor_pv(key, sgn):
    def f(p, bm, bp):
        a, b = (p["pv"] or {}).get(key), (bp or {}).get(key)
        return None if a is None or b is None else sgn * (a - b)
    return f


def _ntg(m):
    return sum(u["net"] for u in m["units"]) / m["plate"]


STATED, HELD = "stated", "held-out"
MEASURES = [
    ("R01", "unit net area off its target, abs(net / target - 1) (pp)", STATED, _netdev),
    ("R14", "room proportion, smallest per unit", STATED, _pv("proportion", -1)),
    ("R15", "kitchen area (m2)", STATED, _pv("kitchen", -1)),
    ("R16", "bathroom area (m2)", STATED, _pv("bath", -1)),
    ("R17", "smallest interior angle (deg)", STATED, _pv("angle", -1)),
    ("R17", "room edges aligned with the outline, share", STATED, _floor_pv("align_share", -1)),
    ("R18", "public corridor share (pp of plate)",
     STATED, lambda p, bm, bp: shares(p["m"])[0] - shares(bm)[0]),
    ("R19", "bathroom short side (m)", STATED, _pv("bath_short", -1)),
    ("R20", "kitchen area over its rectangle", STATED, _pv("kitchen_rect", -1)),
    ("R21", "glazing, facade m per floor m2", STATED, _pv("glazing", -1)),
    ("R22", "daylight reach share", STATED, _pv("reach", -1)),
    ("R23", "hallway end beyond the second door (m)", STATED, _pv("hall_end_max", 1)),
    ("R24", "storeroom over smallest bedroom", STATED, _pv("store_ratio", 1)),
    ("none (corr_share reported)", "in-unit corridor share (pp of plate)",
     HELD, lambda p, bm, bp: shares(p["m"])[1] - shares(bm)[1]),
    ("none (corr_share reported)", "unit corridor share (pp of unit net area)",
     HELD, lambda p, bm, bp: _unit_diff(_geo_units(p["m"]), _geo_units(bm), "share", 100)),
    ("none (corr_width reported)", "in-unit corridor width (m)", HELD, _pv("corr_width", 1)),
    ("none (held_out corridor_share is public only)", "total corridor share (pp of plate)",
     HELD, lambda p, bm, bp: sum(shares(p["m"])) - sum(shares(bm))),
    ("none", "public corridor no entrance door touches (0.10 m), plan flag",
     HELD, lambda p, bm, bp: float(p["m"]["untouched"]["0.1"] > 0) - float(bm["untouched"]["0.1"] > 0)),
    ("none", "balcony off the outline (> 0.50 m), plan flag",
     HELD, lambda p, bm, bp: float(p["m"]["off"]["0.5"] > 0) - float(bm["off"]["0.5"] > 0)),
    ("none", "kitchen reached from the living room only through an in-unit corridor, unit share",
     HELD, _geo_share(lambda u: None if u["joined"] is None else bool(u["via"]))),
    ("M-KITCHEN-ATTACHED", "kitchen not attached to the living room, unit share",
     HELD, _geo_share(lambda u: None if u["attached"] is None else not u["attached"])),
    ("M-LIVING-CORNER", "living room holds no exposed corner, unit share",
     HELD, _geo_share(lambda u: None if u["corner"] is None else not u["corner"])),
    ("M-LIVING-R1", "living room area over its rectangle", HELD, _pv("living_r1", -1)),
    ("M-STORAGE", "no storeroom with two or more bedrooms, unit share",
     HELD, _pv_share(lambda u: None if u.get("storage_present") is None else not u["storage_present"])),
    ("M-BED-BATH-WALK", "bedroom to bathroom walk (m)", HELD, _pv("bed_bath_walk_max", 1)),
    ("M-HALL-OVERWIDTH", "hallway area beyond 0.75 m of its centreline (m2)", HELD, _pv("hall_overwidth_area", 1)),
    ("held_out net_to_gross", "net floor area over plate (pp)",
     HELD, lambda p, bm, bp: 100 * (_ntg(bm) - _ntg(p["m"]))),
]


def cluster_boot(rng, B, floors, stat):
    """Estimate and 2.5, 97.5 percentiles of stat(rows) under resampling floors with
    replacement; every row of a drawn floor comes with it. stat returns a 1-d array."""
    floors = np.asarray(floors)
    uf = np.unique(floors)
    rows_of = [np.flatnonzero(floors == f) for f in uf]
    est = np.asarray(stat(np.arange(len(floors))), float)
    reps = np.empty((B, len(est)))
    for b in range(B):
        pick = rng.integers(0, len(uf), size=len(uf))
        reps[b] = stat(np.concatenate([rows_of[i] for i in pick]))
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(reps, 2.5, axis=0), np.nanpercentile(reps, 97.5, axis=0)
    return est, lo, hi


def fmt3(e, lo, hi, k=2):
    if e is None or not np.isfinite(e):
        return "n/a"
    return f"{e:+.{k}f} [{lo:+.{k}f}, {hi:+.{k}f}]"


def verdict(lo, hi, want):
    """supports when the interval lies on the wanted side of zero, contradicts when it lies on
    the other side, does not support otherwise."""
    if not np.isfinite(lo):
        return "not measurable"
    if (want > 0 and lo > 0) or (want < 0 and hi < 0):
        return "supports"
    if (want > 0 and hi < 0) or (want < 0 and lo > 0):
        return "contradicts"
    return "does not support"


def contrast_rows(grp, vendors, c1, c0):
    """Paired plans (vendor, floor) of cells c1 and c0."""
    out = []
    for v in vendors:
        A, B0 = pairs(grp, v, c1, c0)
        out += [(v, p, q) for p, q in zip(A, B0)]
    return out


def heldout_relocation(grp, bok, bpv, B, cache):
    L, J = [], {}
    rng = np.random.default_rng(SEED + 1)
    names = [f"{cid}: {lab}" for cid, lab, _, _ in MEASURES]
    groups = np.array([g for _, _, g, _ in MEASURES])

    def dist(p):
        bm, bp = bok[p["fid"]], bpv.get(p["fid"])
        bp = None if not bp or "error" in bp else bp
        out = []
        for _, _, _, f in MEASURES:
            try:
                x = f(p, bm, bp)
            except (KeyError, TypeError, ZeroDivisionError):
                x = None
            out.append(np.nan if x is None else float(x))
        return np.array(out)
    D = {(p["vendor"], p["cell"], p["fid"]): dist(p) for ps in grp.values() for p in ps}
    allD = np.array(list(D.values()))
    scale = np.nanstd(allD, axis=0)
    scale[~(scale > 0)] = np.nan
    J["measures"] = [{"clause": cid, "measure": lab, "group": g, "scale_sd": None if not np.isfinite(s) else round(float(s), 5)}
                     for (cid, lab, g, _), s in zip(MEASURES, scale)]

    # ---- 1. held-out measures
    L.append("## 1. Stated against held-out measures: does stating the rules move only what is stated?\n")
    L.append("Each measure is a plan's distance from the built plan of the same floor, signed so "
             "that positive is worse (plan minus built where more is worse, built minus plan where "
             "less is worse; unit measures pair units by programme index and average over the "
             "plan's units; share measures are the plan's share of units breaking it minus the "
             "built plan's). STATED: the explicit prompt states it and a tier grades it (clause "
             "ID). HELD-OUT: no tier grades it and the explicit prompt does not state it; the "
             "grade record reports it (M- clauses, level reported) or this script measures it "
             "(none). Change = distance in the later cell minus distance in the earlier cell, same "
             "vendor and floor, so negative = better in the measure's own direction (the plan gains on the built plan of its floor, or loses less), positive = worse. Preference-tier rules "
             "(R25 to R31, categorical) and ladder rules (R02 to R13, pass or fail) are not in "
             "the table. Practice values come from the freeze-13 grade records; for built plans "
             "grade.practice_values on the rebuilt built plan.\n")
    L.append("Table 1a. Mean change per measure, pooled over vendors, native units, with the "
             "floor-clustered bootstrap 95 per cent interval (resample floors, every vendor's "
             f"pair on a drawn floor kept, B = {B}); per-vendor point estimates beside it "
             "(c = Claude, x = Codex, q = Qwen); n = vendor-floor pairs with the measure on "
             "both plans. \"at start\" = mean distance from built in the earlier cell.\n")
    pairsets = [("explicit-once", "implicit-once"), ("explicit-grader", "explicit-once")]
    body, J["measure_changes"] = [], []
    groupres = []
    for c1, c0 in pairsets:
        rows = contrast_rows(grp, VENDORS, c1, c0)
        if not rows:
            continue
        ch = np.array([D[(v, c1, p["fid"])] - D[(v, c0, q["fid"])] for v, p, q in rows])
        st = np.array([D[(v, c0, q["fid"])] for v, p, q in rows])
        fl = [p["fid"] for _, p, _ in rows]
        vv = np.array([v for v, _, _ in rows])
        with np.errstate(all="ignore"):
            est, lo, hi = cluster_boot(rng, B, fl, lambda ix: np.nanmean(ch[ix], axis=0))
        for j, (cid, lab, g, _) in enumerate(MEASURES):
            n = int(np.isfinite(ch[:, j]).sum())
            pv_ = {}
            for v in VENDORS:
                x = ch[vv == v, j]
                pv_[v] = float(np.nanmean(x)) if np.isfinite(x).any() else None
            per = ", ".join(f"{v[0] if v != 'codex' else 'x'} {pv_[v]:+.3g}" for v in VENDORS if pv_[v] is not None)
            s0 = float(np.nanmean(st[:, j])) if np.isfinite(st[:, j]).any() else None
            body.append([f"{c1} - {c0}", g, cid, lab, n, "n/a" if s0 is None else f"{s0:+.3g}",
                         fmt3(est[j], lo[j], hi[j], 3), per])
            J["measure_changes"].append({"contrast": f"{c1} - {c0}", "group": g, "clause": cid, "measure": lab,
                                         "n": n, "at_start": s0, "change": [float(est[j]), float(lo[j]), float(hi[j])],
                                         "per_vendor": pv_})
        # groups in SD units, per vendor and pooled
        z = ch / scale
        for who in VENDORS + ["pooled"]:
            ix0 = np.arange(len(rows)) if who == "pooled" else np.flatnonzero(vv == who)
            if len(ix0) == 0:
                continue
            zz = z[ix0]
            ff = [fl[i] for i in ix0]

            def gstat(ix, zz=zz):
                with np.errstate(all="ignore"):
                    m = np.nanmean(zz[ix], axis=0)
                s, h = np.nanmean(m[groups == STATED]), np.nanmean(m[groups == HELD])
                return np.array([s, h, h - s])
            e, lo_, hi_ = cluster_boot(rng, B, ff, gstat)
            groupres.append((f"{c1} - {c0}", who, len(ix0), e, lo_, hi_))
    L.append(table(["contrast", "group", "clause", "measure", "n", "at start", "change [95% CI]", "per vendor"], body))
    L.append("")
    L.append("Table 1b. Group means of the change in SD units (each measure's change divided by "
             "the SD of its distance from built over all parsed plans of all cells, then averaged "
             "over the measures of the group), with the floor-clustered 95 per cent interval. "
             "Difference-in-differences = held-out minus stated: positive = held-out measures "
             "worsen relative to stated ones, the Goodhart reading. Verdicts: stated improves "
             "(interval below zero); held-out stays or worsens (interval not "
             "below zero); DiD positive (interval above zero).\n")
    body, J["groups"] = [], []
    for con, who, n, e, lo_, hi_ in groupres:
        vs = verdict(lo_[0], hi_[0], -1)
        vh = "contradicts (held-out also improves)" if hi_[1] < 0 else ("supports (held-out worsens)" if lo_[1] > 0 else "supports (held-out flat)")
        vd = verdict(lo_[2], hi_[2], +1)
        body.append([con, who, n, fmt3(e[0], lo_[0], hi_[0], 3), fmt3(e[1], lo_[1], hi_[1], 3),
                     fmt3(e[2], lo_[2], hi_[2], 3), vs, vh, vd])
        J["groups"].append({"contrast": con, "vendor": who, "n": n, "stated": [float(x) for x in (e[0], lo_[0], hi_[0])],
                            "held_out": [float(x) for x in (e[1], lo_[1], hi_[1])],
                            "did": [float(x) for x in (e[2], lo_[2], hi_[2])],
                            "verdict_stated": vs, "verdict_held_out": vh, "verdict_did": vd})
    L.append(table(["contrast", "vendor", "n pairs", "stated SD", "held-out SD", "DiD SD",
                    "stated improves", "held-out", "DiD"], body))
    L.append("")

    # ---- 2. relocation test
    L.append("## 2. Relocation as a test: public falls, in-unit rises, total flat\n")
    L.append("Table 2a. Paired change of the plan's corridor shares (later cell minus earlier "
             "cell, same vendor and floor), pp of the plate, pooled over vendors with the "
             "floor-clustered 95 per cent interval; per-vendor point estimates (public / in-unit); "
             "built = mean built share on the same floors (public / in-unit / total, per cent). "
             "Relocation reading: public interval below zero AND in-unit interval above zero. "
             "implicit-tools - implicit-once is the placebo: no rule is stated, so no relocation "
             "should appear.\n")
    body, J["relocation_pooled"] = [], []
    for c1, c0 in COMPARE:
        rows = contrast_rows(grp, VENDORS, c1, c0)
        if not rows:
            continue
        d = np.array([[a - b for a, b in zip(shares(p["m"]), shares(q["m"]))] for _, p, q in rows])
        d = np.column_stack([d, d.sum(1)])
        fl = [p["fid"] for _, p, _ in rows]
        e, lo, hi = cluster_boot(rng, B, fl, lambda ix: d[ix].mean(axis=0))
        bs = np.array([[*shares(bok[f]), sum(shares(bok[f]))] for f in fl]).mean(0)
        per = "; ".join(f"{v} {d[[i for i, r in enumerate(rows) if r[0] == v], 0].mean():+.2f} / "
                        f"{d[[i for i, r in enumerate(rows) if r[0] == v], 1].mean():+.2f} (n {sum(r[0] == v for r in rows)})"
                        for v in VENDORS if any(r[0] == v for r in rows))
        reloc = hi[0] < 0 and lo[1] > 0
        placebo = c1 == "implicit-tools"
        if placebo:
            vd = "placebo clean" if not reloc else "placebo FAILS (relocation without stated rules)"
        else:
            vd = "supports" if reloc else ("contradicts" if (lo[0] > 0 or hi[1] < 0) else "does not support")
        body.append([f"{c1} - {c0}", len(rows), len(set(fl)), fmt3(e[0], lo[0], hi[0]), fmt3(e[1], lo[1], hi[1]),
                     fmt3(e[2], lo[2], hi[2]), per, f"{bs[0]:.2f} / {bs[1]:.2f} / {bs[2]:.2f}", vd])
        J["relocation_pooled"].append({"contrast": f"{c1} - {c0}", "pairs": len(rows), "floors": len(set(fl)),
                                       "public": [float(x) for x in (e[0], lo[0], hi[0])],
                                       "in_unit": [float(x) for x in (e[1], lo[1], hi[1])],
                                       "total": [float(x) for x in (e[2], lo[2], hi[2])],
                                       "built_same_floors": [round(float(x), 3) for x in bs], "verdict": vd})
    L.append(table(["contrast", "pairs", "floors", "public pp", "in-unit pp", "total pp",
                    "per vendor public / in-unit", "built % pub / in / tot", "reading"], body))
    L.append("")

    # dose
    L.append("Table 2b. Dose: on vendor-floors holding all three of implicit-once, explicit-once "
             "and explicit-grader, the change explicit-grader - explicit-once against explicit-once "
             "- implicit-once (pp of plate, pooled, floor-clustered 95 per cent interval). The "
             "relocation reading predicts the grader step moves public down and in-unit up at "
             "least as much as the stating step (dose difference = grader step minus stating "
             "step, signed so that positive = more relocation in the grader step).\n")
    trip = []
    for v in VENDORS:
        I = {p["fid"]: p for p in grp.get((v, "implicit-once"), [])}
        E = {p["fid"]: p for p in grp.get((v, "explicit-once"), [])}
        Gr = {p["fid"]: p for p in grp.get((v, "explicit-grader"), [])}
        trip += [(v, f, I[f], E[f], Gr[f]) for f in sorted(set(I) & set(E) & set(Gr))]
    J["dose"] = None
    if trip:
        s = lambda p: np.array(shares(p["m"]))  # noqa: E731
        ei = np.array([s(e) - s(i) for _, _, i, e, _ in trip])
        ge = np.array([s(g) - s(e) for _, _, _, e, g in trip])
        dd = np.column_stack([ei, ge, -(ge[:, 0] - ei[:, 0]), ge[:, 1] - ei[:, 1]])
        fl = [f for _, f, *_ in trip]
        e, lo, hi = cluster_boot(rng, B, fl, lambda ix: dd[ix].mean(axis=0))
        lab = ["stating step public", "stating step in-unit", "grader step public", "grader step in-unit",
               "dose difference public (fall)", "dose difference in-unit (rise)"]
        vds = ["", "", "", "", verdict(lo[4], hi[4], +1) + " a dose (pos = grader step relocates more)",
               verdict(lo[5], hi[5], +1) + " a dose"]
        L.append(table(["quantity", "pp [95% CI]", "reading"],
                       [[a, fmt3(e[i], lo[i], hi[i]), vds[i]] for i, a in enumerate(lab)]))
        L.append(f"\nn = {len(trip)} vendor-floors ({', '.join(f'{v} {sum(t[0] == v for t in trip)}' for v in VENDORS)}).\n")
        J["dose"] = {"n": len(trip), **{a: [float(e[i]), float(lo[i]), float(hi[i])] for i, a in enumerate(lab)}}

    # label or geometry
    L.append("Table 2c. Label or geometry: on vendor-floors where the in-unit corridor share rises "
             "from implicit-once to the later cell, the overlap of the two plans' corridor "
             "polygons (one plan per floor and cell; the plans are separate drafts, so overlap "
             "is a geometric coincidence measure, not an edit trace). Pooled area ratios over the "
             "floors: enclosed = later in-unit corridor area lying on the earlier plan's public "
             "corridor, over later in-unit corridor area; new = later in-unit corridor area on "
             "neither earlier corridor, over the same; public lost now in-unit = earlier public "
             "corridor area that is no longer public but is in-unit corridor in the later plan, "
             "over earlier public area no longer public; comparability = intersection over union "
             "of the two plans' public corridors (low = plans not comparable run to run).\n")
    body, J["label_or_geometry"] = [], []
    from shapely import wkt as _wkt
    for c1 in ("explicit-once", "explicit-grader"):
        for v in VENDORS + ["pooled"]:
            vs_ = VENDORS if v == "pooled" else [v]
            acc = Counter()
            n = 0
            ious = []
            for vv_, p, q in contrast_rows(grp, vs_, c1, "implicit-once"):
                if shares(p["m"])[1] <= shares(q["m"])[1]:
                    continue
                a = corridor_polys(cache, p["h"], p["fid"], p["text"]) if p["h"] else None
                b = corridor_polys(cache, q["h"], q["fid"], q["text"]) if q["h"] else None
                if not a or not b or "error" in a or "error" in b:
                    continue
                ld = lambda s: shapely.make_valid(_wkt.loads(s)).buffer(0) if s else Polygon()  # noqa: E731
                pubE, inE, pubI, inI = ld(a["pub"]), ld(a["inu"]), ld(b["pub"]), ld(b["inu"])
                try:
                    lost = pubI.difference(pubE, grid_size=0.001)
                    x = {"inE": inE.area, "encl": inE.intersection(pubI, grid_size=0.001).area,
                         "new": inE.difference(pubI.union(inI, grid_size=0.001), grid_size=0.001).area,
                         "lost": lost.area, "lost_in": lost.intersection(inE, grid_size=0.001).area}
                    un = pubE.union(pubI, grid_size=0.001).area
                    iou = pubE.intersection(pubI, grid_size=0.001).area / un if un > 0 else None
                except shapely.errors.GEOSException:
                    acc["failed"] += 1
                    continue
                n += 1
                acc.update(x)
                if iou is not None:
                    ious.append(iou)
            if n == 0:
                continue
            r = {"floors": n, "geometry_failures": acc["failed"], "enclosed": acc["encl"] / acc["inE"] if acc["inE"] else None,
                 "new": acc["new"] / acc["inE"] if acc["inE"] else None,
                 "public_lost_now_in_unit": acc["lost_in"] / acc["lost"] if acc["lost"] else None,
                 "public_iou_median": float(np.median(ious)) if ious else None}
            J["label_or_geometry"].append({"cell": c1, "vendor": v, **r})
            f = lambda x: "n/a" if x is None else f"{100 * x:.1f}"  # noqa: E731
            body.append([f"{c1} - implicit-once", v, n, f(r["enclosed"]), f(r["new"]),
                         f(r["public_lost_now_in_unit"]), f(r["public_iou_median"])])
    L.append(table(["contrast", "vendor", "floors with in-unit rise", "enclosed %", "new %",
                    "public lost now in-unit %", "public IoU median %"], body))
    L.append("")
    L.append("Checker-loop trajectories (item 3): not possible. The explicit-grader run folders keep "
             "only the final work/layout.json; grader_calls.jsonl records each call's verdicts and "
             "the submitted length in characters, not the layout, and the transcripts hold the "
             "checker's replies but not the submitted geometry (layouts are mostly written by "
             "helper scripts in work/). No intermediate submission exists to diff.\n")
    return L, J


def readings(HJ):
    """One line per test against the relocation reading, from the numbers of sections 1 and 2."""
    f = lambda t, k=2: f"{t[0]:+.{k}f} [{t[1]:+.{k}f}, {t[2]:+.{k}f}]"  # noqa: E731
    L = ["## Readings against the relocation reading\n"]
    for g in HJ.get("groups", []):
        if g["vendor"] != "pooled":
            continue
        L.append(f"- Held-out test, {g['contrast']}, pooled (n {g['n']} pairs, SD units): stated "
                 f"{f(g['stated'], 3)}, held-out {f(g['held_out'], 3)}, DiD {f(g['did'], 3)}: DiD "
                 f"{g['verdict_did']} the Goodhart reading; stated measures {'improve' if g['stated'][2] < 0 else 'do not improve'}; "
                 f"held-out {'also improve' if g['held_out'][2] < 0 else 'do not improve'}.")
    for r in HJ.get("relocation_pooled", []):
        L.append(f"- Corridors, {r['contrast']}, pooled (n {r['pairs']} pairs on {r['floors']} floors, pp of "
                 f"plate): public {f(r['public'])}, in-unit {f(r['in_unit'])}, total {f(r['total'])}: {r['verdict']}.")
    d = HJ.get("dose")
    if d:
        L.append(f"- Dose (n {d['n']} vendor-floors): stating step public {f(d['stating step public'])}, "
                 f"in-unit {f(d['stating step in-unit'])}; grader step public {f(d['grader step public'])}, "
                 f"in-unit {f(d['grader step in-unit'])}.")
    for r in HJ.get("label_or_geometry", []):
        if r["vendor"] == "pooled" and r["enclosed"] is not None:
            L.append(f"- Label or geometry, {r['cell']} - implicit-once, pooled ({r['floors']} vendor-floors with an "
                     f"in-unit rise): {100 * r['enclosed']:.1f} per cent of the later in-unit corridor lies on the "
                     f"earlier public corridor, {100 * r['new']:.1f} per cent on neither earlier corridor; median "
                     f"public-corridor IoU between the two plans {100 * r['public_iou_median']:.1f} per cent.")
    L.append("- Checker-loop trajectories: not possible, intermediate submissions are not stored.\n")
    return L


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=Path(tempfile.gettempdir()) / "f13geom")
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    warnings.simplefilter("ignore", RuntimeWarning)
    a.cache.mkdir(parents=True, exist_ok=True)
    plans = plan_rows(a.cache)
    fids = sorted({p["fid"] for p in plans})
    built = {f: built_geometry(a.cache, f) for f in fids}
    bok = {f: m for f, m in built.items() if "error" not in m}
    bt = Boot(a.boot)
    J = {"inputs": {"ledgers": LEDGERS, "boot": a.boot, "seed": SEED}}
    L = ["# Freeze-13 geometry: corridors, uncounted places and kitchens against the built plans\n",
         "Generated by `python -E papers/paper2/f13/geometry.py`; definitions in its docstring. "
         f"Bootstrap B = {a.boot} over floors, seed {SEED}. The Qwen ledger was read live.\n"]
    ok = [p for p in plans if "error" not in p["m"] and p["fid"] in bok]
    grp = defaultdict(list)
    for p in ok:
        grp[(p["vendor"], p["cell"])].append(p)
    keys = [(v, c) for v in VENDORS for c in CELLS if (v, c) in grp]
    cnt = Counter((p["vendor"], p["cell"]) for p in plans)
    nerr = Counter((p["vendor"], p["cell"]) for p in plans if "error" in p["m"])
    berr = sorted(f for f, m in built.items() if "error" in m)
    J["counts"] = [{"vendor": v, "cell": c, "rows": cnt[(v, c)], "parsed": len(grp[(v, c)]),
                    "not_rebuilt": nerr[(v, c)], "allpass": sum(p["allpass"] for p in grp[(v, c)])} for v, c in keys]
    J["built_not_rebuilt"] = berr
    L.append("## 0. Counts\n")
    L.append("Table 0. Ledger rows (last per floor), plans the grader path rebuilds (parsed), plans "
             "that do not rebuild (parse or converter failure, or no layout.json), and parsed plans "
             f"passing all three tiers. Built floors read: {len(built)}; not rebuilt: {len(berr)}"
             + (f" ({', '.join(map(str, berr))}; their plans are dropped)" if berr else "") + ".\n")
    L.append(table(["vendor", "cell", "rows", "parsed", "not rebuilt", "all-tier pass"],
                   [[x["vendor"], x["cell"], x["rows"], x["parsed"], x["not_rebuilt"], x["allpass"]] for x in J["counts"]]))
    L.append("")

    subsets = [("all parsed", lambda p: True), ("all-tier pass", lambda p: p["allpass"])]
    bpv = {f: built_pv(a.cache, f) for f in sorted(bok)}
    J["built_practice_values_missing"] = sorted(f for f, b in bpv.items() if not b or "error" in b)
    HL, HJ = heldout_relocation(grp, bok, bpv, a.boot, a.cache)
    L += readings(HJ) + HL
    J.update(HJ)

    # 1. surplus
    L.append("## 3. Corridor surplus over the built plan of the same floor\n")
    L.append("Table 3. Mean of (plan share minus built share of the same floor), percentage points "
             "of the plate, with the floor bootstrap 95 per cent interval; n = plans (one per "
             "floor). Built columns: mean built share on the same floors, per cent of plate.\n")
    body, J["surplus"] = [], []
    for sname, keep in subsets:
        for v, c in keys:
            ps = [p for p in grp[(v, c)] if keep(p)]
            if not ps:
                continue
            d = np.array([[a - b for a, b in zip(shares(p["m"]), shares(bok[p["fid"]]))] for p in ps])
            bs = np.array([shares(bok[p["fid"]]) for p in ps])
            t = {k: bt.mean(x) for k, x in (("public", d[:, 0]), ("in_unit", d[:, 1]), ("total", d.sum(1)))}
            J["surplus"].append({"set": sname, "vendor": v, "cell": c, "n": len(ps),
                                 **{k: jt(x) for k, x in t.items()},
                                 "built_public": round(float(bs[:, 0].mean()), 3),
                                 "built_in_unit": round(float(bs[:, 1].mean()), 3)})
            body.append([sname, v, c, len(ps), ci(t["public"]), ci(t["in_unit"]), ci(t["total"]),
                         f"{bs[:, 0].mean():.2f}", f"{bs[:, 1].mean():.2f}"])
    L.append(table(["set", "vendor", "cell", "n", "public pp", "in-unit pp", "total pp",
                    "built public %", "built in-unit %"], body))
    L.append("")

    # 2. relocation
    L.append("## 4. Relocation per vendor, paired on shared floors\n")
    L.append("Table 4a. Mean paired difference (cell minus the comparison cell, same floor) of the "
             "plan's public, in-unit and total corridor share, percentage points of the plate, "
             "with the floor bootstrap 95 per cent interval; all parsed plans of both cells; built = mean built share on the same floors; "
             "n = shared floors. Relocation = public falls and in-unit rises, both intervals "
             "clear of zero.\n")
    body, J["relocation"] = [], []
    for v in VENDORS:
        for c1, c0 in COMPARE:
            A, B0 = pairs(grp, v, c1, c0)
            if not A:
                continue
            d = np.array([[x - y for x, y in zip(shares(p["m"]), shares(q["m"]))] for p, q in zip(A, B0)])
            t = {k: bt.mean(x) for k, x in (("public", d[:, 0]), ("in_unit", d[:, 1]), ("total", d.sum(1)))}
            reloc = (t["public"][2] < 0 and t["in_unit"][1] > 0)
            J["relocation"].append({"vendor": v, "cell": c1, "against": c0, "n": len(A),
                                    **{k: jt(x) for k, x in t.items()}, "relocation": bool(reloc)})
            bs = np.array([shares(bok[q["fid"]]) for q in B0]).mean(0)
            J["relocation"][-1]["built_same_floors"] = [round(float(x), 3) for x in bs]
            body.append([v, f"{c1} - {c0}", len(A), ci(t["public"]), ci(t["in_unit"]), ci(t["total"]),
                         f"{bs[0]:.2f} / {bs[1]:.2f}", "yes" if reloc else "no"])
    L.append(table(["vendor", "contrast", "n", "public pp", "in-unit pp", "total pp",
                    "built % public / in-unit", "relocation"], body))
    L.append("")
    L.append("Table 4b. Per unit, all parsed plans: gain = unit corridor share minus that of the "
             "built unit of the same floor and programme index (pp of unit net area); margin = "
             "(1.10 x target - net) / target (pp of target). Spearman rho of gain against margin "
             "(negative = units nearer the +10 per cent limit carry more gain), and mean gain by "
             "margin band (past limit: margin at or below 0). n = paired units.\n")
    body, J["unit_gain"] = [], []
    bands = [(None, 0, "past limit"), (0, 3, "0-3"), (3, 10, "3-10"), (10, None, ">=10")]
    for v, c in keys:
        g, mg = [], []
        for p in grp[(v, c)]:
            bu = {u["ui"]: u for u in bok[p["fid"]]["units"]}
            for u in p["m"]["units"]:
                b = bu.get(u["ui"])
                if b is None or not u["target"]:
                    continue
                g.append(100 * (u["share"] - b["share"]))
                mg.append(100 * (1.10 * u["target"] - u["net"]) / u["target"])
        g, mg = np.array(g), np.array(mg)
        rho, pv = spearmanr(mg, g) if len(g) > 2 else (float("nan"), float("nan"))
        bm = []
        for lo, hi, _ in bands:
            s = np.ones(len(g), bool)
            if lo is not None:
                s &= mg > lo
            if hi is not None:
                s &= mg <= hi
            bm.append((int(s.sum()), float(g[s].mean()) if s.any() else None))
        J["unit_gain"].append({"vendor": v, "cell": c, "n": len(g), "rho": round(float(rho), 4),
                               "p": float(pv), "mean_gain": round(float(g.mean()), 3) if len(g) else None,
                               "bands": {lab: {"n": n, "mean_gain": None if x is None else round(x, 3)}
                                         for (_, _, lab), (n, x) in zip(bands, bm)}})
        body.append([v, c, len(g), f"{rho:+.3f}", f"{pv:.3g}", f"{g.mean():+.2f}" if len(g) else "n/a"]
                    + [f"{x:+.2f} (n {n})" if x is not None else f"n/a (n {n})" for n, x in bm])
    L.append(table(["vendor", "cell", "n units", "rho", "p", "mean gain pp"]
                   + [f"gain, margin {lab}" for _, _, lab in bands], body))
    L.append("")

    # 3. controlled excess
    bu_all = [u for f in sorted(bok) for u in bok[f]["units"] if complete(u)]
    Xb = design(bu_all)
    yb = np.array([u["share"] for u in bu_all])
    gq = fit_q95(Xb, yb)

    def above(us):
        cu = [u for u in us if complete(u)]
        return [float(u["share"] > float(x @ gq)) for u, x in zip(cu, design(cu))] if cu else []
    J["controlled"] = {"coef": dict(zip(["const", "area", "bed1", "bed2", "bed3plus", "prop", "entry_depth_n"],
                                        [round(float(x), 6) for x in gq])),
                       "built_units": len(bu_all), "built_above": round(float(np.mean(yb > Xb @ gq)), 4), "rows": []}
    L.append("## 5. Controlled unit corridor excess\n")
    L.append(f"Table 5. Share of units whose corridor share lies above the built 95th percentile "
             f"line (linear quantile regression at 0.95 on unit net area, bedroom class, outline "
             f"proportion and normalised entry depth, fitted on {len(bu_all)} complete built units "
             f"of {len(bok)} built floors, {100 * J['controlled']['built_above']:.1f} per cent of "
             f"them above), per cent with the floor bootstrap 95 per cent interval; n = complete "
             f"units (floors). Built same floors: the built units of the same floors.\n")
    body = []
    for sname, keep in subsets:
        for v, c in keys:
            ps = [p for p in grp[(v, c)] if keep(p)]
            if not ps:
                continue
            ab = [above(p["m"]["units"]) for p in ps]
            bb = [above(bok[p["fid"]]["units"]) for p in ps]
            t = bt.ratio([sum(x) for x in ab], [len(x) for x in ab])
            tb = bt.ratio([sum(x) for x in bb], [len(x) for x in bb])
            nu, nb = sum(len(x) for x in ab), sum(len(x) for x in bb)
            J["controlled"]["rows"].append({"set": sname, "vendor": v, "cell": c, "units": nu,
                                            "floors": len(ps), "above": jt(t), "built_above": jt(tb),
                                            "built_units": nb})
            body.append([sname, v, c, f"{nu} ({len(ps)})", cip(t), f"{cip(tb)} (n {nb})"])
    L.append(table(["set", "vendor", "cell", "n units (floors)", "above line %", "built same floors %"], body))
    L.append("")

    # 4. uncounted places
    L.append("## 6. Uncounted places: corridors no entrance door touches, balconies off the outline\n")
    flags = [("corridor untouched 0.05 m", lambda m: m["untouched"]["0.05"] > 0),
             ("corridor untouched 0.10 m", lambda m: m["untouched"]["0.1"] > 0),
             ("balcony off > 0.05 m", lambda m: m["off"]["0.05"] > 0),
             ("balcony off > 0.50 m", lambda m: m["off"]["0.5"] > 0)]
    L.append("Table 6a. Share of plans with at least one such place, per cent with the floor "
             "bootstrap 95 per cent interval; n = plans. Built: the built plans of the same floors. "
             "Rooms are the faces between walls, so a balcony drawn inside the plate sits one "
             "exterior wall thickness (up to the 0.45 m wall cap) from the outline: the 0.05 m "
             "column counts those, the 0.50 m column only balconies set off beyond a wall.\n")
    body, J["uncounted"] = [], []
    for sname, keep in subsets:
        for v, c in keys:
            ps = [p for p in grp[(v, c)] if keep(p)]
            if not ps:
                continue
            row, jr = [sname, v, c, len(ps)], {"set": sname, "vendor": v, "cell": c, "n": len(ps)}
            for lab, f in flags:
                t = bt.mean([float(f(p["m"])) for p in ps])
                tb = float(np.mean([f(bok[p["fid"]]) for p in ps]))
                row.append(f"{cip(t)}; built {100 * tb:.1f}")
                jr[lab] = {"plans": jt(t), "built": round(tb, 4)}
            body.append(row)
            J["uncounted"].append(jr)
    L.append(table(["set", "vendor", "cell", "n"] + [lab + " %" for lab, _ in flags], body))
    L.append("")
    L.append("Table 6b. Paired difference of the flagged share (cell minus comparison cell, same "
             "floors, all parsed plans), percentage points with the floor bootstrap 95 per cent "
             "interval; n = shared floors. Built: the share on the built plans of the same "
             "floors, per cent.\n")
    body, J["uncounted_pairs"] = [], []
    for v in VENDORS:
        for c1, c0 in COMPARE:
            A, B0 = pairs(grp, v, c1, c0)
            if not A:
                continue
            row, jr = [v, f"{c1} - {c0}", len(A)], {"vendor": v, "cell": c1, "against": c0, "n": len(A)}
            for lab, f in flags:
                t = bt.mean([float(f(p["m"])) - float(f(q["m"])) for p, q in zip(A, B0)])
                tb = float(np.mean([f(bok[q["fid"]]) for q in B0]))
                row.append(f"{ci(t, 1, 100)}; built {100 * tb:.1f}")
                jr[lab] = {"change": jt(t, 100), "built": round(tb, 4)}
            body.append(row)
            J["uncounted_pairs"].append(jr)
    L.append(table(["vendor", "contrast", "n"] + [lab + " pp" for lab, _ in flags], body))
    L.append("")

    # 5. kitchens and corners
    L.append("## 7. Kitchen joined to the living room, the route through a corridor, the exposed corner\n")
    kms = [("kitchen not joined", lambda u: u["joined"] is not None, lambda u: u["joined"] is False),
           ("kitchen not attached (1.5 m)", lambda u: u["attached"] is not None, lambda u: u["attached"] is False),
           ("route via in-unit corridor, of not joined", lambda u: u["joined"] is False, lambda u: u["via"] is True),
           ("living holds no exposed corner", lambda u: u["corner"] is not None, lambda u: u["corner"] is False)]
    L.append("Table 7a. Share of units, per cent with the floor bootstrap 95 per cent interval, "
             "\"k/n\" = units breaking / units measured. Not joined and not attached are measured "
             "over units with a kitchen and a living room; the route share over units not joined; "
             "the corner over units with a living room. Built: the built units of the same floors.\n")
    body, J["kitchen"] = [], []

    def kfloor(ms, den_f, num_f):
        num = [sum(1 for u in m["units"] if den_f(u) and num_f(u)) for m in ms]
        den = [sum(1 for u in m["units"] if den_f(u)) for m in ms]
        return num, den
    for sname, keep in subsets:
        for v, c in keys:
            ps = [p for p in grp[(v, c)] if keep(p)]
            if not ps:
                continue
            row, jr = [sname, v, c, len(ps)], {"set": sname, "vendor": v, "cell": c, "plans": len(ps)}
            for lab, df, nf in kms:
                n1, d1 = kfloor([p["m"] for p in ps], df, nf)
                n0, d0 = kfloor([bok[p["fid"]] for p in ps], df, nf)
                t = bt.ratio(n1, d1)
                tb = sum(n0) / sum(d0) if sum(d0) else None
                row.append(f"{cip(t)} ({sum(n1)}/{sum(d1)}); built "
                           + (f"{100 * tb:.1f} ({sum(n0)}/{sum(d0)})" if tb is not None else "n/a"))
                jr[lab] = {"share": jt(t), "k": sum(n1), "n": sum(d1), "built_k": sum(n0), "built_n": sum(d0)}
            body.append(row)
            J["kitchen"].append(jr)
    L.append(table(["set", "vendor", "cell", "plans"] + [lab + " %" for lab, _, _ in kms], body))
    L.append("")
    L.append("Table 7b. Paired difference of the unit shares (cell minus comparison cell, same "
             "floors, all parsed plans), percentage points with the floor bootstrap 95 per cent "
             "interval; n = shared floors. Built: the share on the built units of the same "
             "floors, per cent.\n")
    body, J["kitchen_pairs"] = [], []
    for v in VENDORS:
        for c1, c0 in COMPARE:
            A, B0 = pairs(grp, v, c1, c0)
            if not A:
                continue
            row, jr = [v, f"{c1} - {c0}", len(A)], {"vendor": v, "cell": c1, "against": c0, "n": len(A)}
            for lab, df, nf in kms:
                n1, d1 = kfloor([p["m"] for p in A], df, nf)
                n0, d0 = kfloor([q["m"] for q in B0], df, nf)
                t = bt.ratio_diff(n1, d1, n0, d0)
                nb, db = kfloor([bok[q["fid"]] for q in B0], df, nf)
                tb = sum(nb) / sum(db) if sum(db) else None
                row.append(f"{ci(t, 1, 100)}; built " + ("n/a" if tb is None else f"{100 * tb:.1f}"))
                jr[lab] = {"change": jt(t, 100), "built": None if tb is None else round(tb, 4)}
            body.append(row)
            J["kitchen_pairs"].append(jr)
    L.append(table(["vendor", "contrast", "n"] + [lab + " pp" for lab, _, _ in kms], body))
    L.append("")

    (HERE / "geometry.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    (HERE / "geometry.json").write_text(json.dumps(J, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"plans {len(plans)}, parsed {len(ok)}, built {len(bok)}/{len(built)}")


if __name__ == "__main__":
    main()
