"""In-unit corridor share controlled for unit type, size, outline proportion and entry depth.

Generated layouts that pass both the code ladder and the built-practice rules (graded_verdict and
practice_verdict PASS; five model-mode groups) against the built floors of the same instances,
unit by unit. Lives at paper2/corridor/. Reads the tracked run files and instances under
tools/probes/frontier/v1 and the git-ignored archive data/probes-archive, found as in
paper2/tables.py (the first one at or above the repository root). Read-only on the repository;
writes only units.csv, result.json and summary.md (the values paper2/draft.md prints, rounded as
the paper rounds them) next to itself. Single process; two runs write identical files.

Run from the repository root (or the worktree root): python -E paper2/corridor/controlled.py
"""
import csv, gzip, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[2]
V1 = REPO / "tools" / "probes" / "frontier" / "v1"
ARCH = next(p for p in (b / "data" / "probes-archive" for b in (REPO, *REPO.parents)) if p.is_dir())
sys.path.insert(0, str(V1))
import grade as G  # noqa: E402
import shapely  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402
from sklearn.linear_model import QuantileRegressor  # noqa: E402

OUT = Path(__file__).resolve().parent
FILES = [V1 / "full" / "results.jsonl.gz", V1 / "full" / "results-tu2.jsonl.gz"]
GROUPS = ["opus_zs", "opus_tu", "opus_tup", "sonnet_tu", "sonnet_tup"]
CLOSE = 0.30       # m, room union closed by this (grow then shrink, mitre) across wall gaps
Q95 = 0.209        # built 95th percentile of corr_share (measure.py)
MIN_STRATUM = 20
SEED, NBOOT = 20261111, 1000


# ------------------------------------------------------------------ selection (as measure.py)
def key(r):
    return (r["model"], r["floor_id"], r["condition"], r["mode"], r["sample"])


def load_rows():
    joined = {}
    for p in FILES:
        for line in gzip.open(p, "rt", encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                joined[key(r)] = r
    return list(joined.values())


def output_path(r):
    run = r["output"].split("/")[2]
    arch = {"full": "full-run", "full-tu2": "full-tu2"}[run]
    name = f"{r['floor_id']}_{r['condition']}_rules_{r['model']}_{r['mode']}_s{r['sample']}"
    return ARCH / arch / "tools/probes/frontier/v1/harness/runs" / run / "graded" / f"{name}_output.json"


def inst_of(fid, cond):
    return json.loads((V1 / "instances" / f"{fid}_{cond}.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ per-unit geometry
def unit_table(text, inst, log):
    """One dict per unit of a submission (parsed with the grader)."""
    sub, _ = G.check_parse(text, inst)
    outline = Polygon(inst["outline"])
    ring = outline.exterior
    emap, _ = G.entrance_map(sub)
    prog = {p["unit_index"]: p for p in inst["programme"]}
    rows = []
    for u in sub["units"]:
        ui = u["unit_index"]
        rs = [(r["type"], r["_g"]) for r in u["rooms"] if r["_g"].area > 0]
        cw, cs = G.corridor_values(rs)
        net_rooms = [g for t, g in rs if t != "balcony"]
        area = sum(g.area for g in net_rooms)
        ca = sum(g.area for t, g in rs if t == "corridor")
        uni = shapely.union_all(net_rooms).buffer(CLOSE, join_style="mitre").buffer(-CLOSE, join_style="mitre")
        if uni.geom_type != "Polygon":
            uni_main = max(G.parts(uni), key=lambda q: q.area) if G.parts(uni) else uni
            n_parts = len(G.parts(uni))
        else:
            uni_main, n_parts = uni, 1
        s_short, s_long = G.mrr_sides(uni)
        mrr_area = uni.minimum_rotated_rectangle.area
        types = Counter(t for t, _ in rs)
        # facade of the unit (window proxy): outline ring within WIN_TOL of the unit's rooms,
        # plus the edge its own balconies share with its rooms (glazed door to the balcony)
        zone = uni.buffer(G.WIN_TOL, join_style="mitre")
        fac = [ring.intersection(zone)]
        for t, g in rs:
            if t == "balcony":
                fac.append(g.exterior.intersection(zone))
        fac = [f for f in fac if not f.is_empty and f.length > 0]
        fac_u = shapely.union_all(fac) if fac else None
        fac_len = fac_u.length if fac_u is not None else 0.0
        ds = emap.get(ui, [])
        if ds and fac_u is not None:
            depth = min(d["_g"].centroid.distance(fac_u) for d in ds)
        else:
            depth = None
        p = prog.get(ui, {})
        rows.append({
            "unit_index": ui, "area": area, "zimmer_prog": p.get("rooms"), "net_area_prog": p.get("net_area"),
            "zimmer": G.zimmer([t for t, _ in rs]), "n_rooms": sum(v for t, v in types.items() if t != "balcony"),
            "bedrooms": types["bedroom"], "living": types["living"], "has_corridor": types["corridor"] > 0,
            "prop": s_long / s_short if s_short > 0 else None,
            "rect": area / mrr_area if mrr_area > 0 else None,
            "ipq": 4 * math.pi * uni.area / uni.length ** 2 if uni.length > 0 else None,
            "n_parts": n_parts, "facade_len": fac_len, "n_entrance": len(ds),
            "entry_depth": depth, "entry_depth_n": depth / math.sqrt(area) if depth is not None and area > 0 else None,
            "corr_area": ca, "corr_share": cs if cs is not None else 0.0, "corr_width": cw,
        })
    return rows


# ------------------------------------------------------------------ statistics helpers
def bedclass(b):
    return min(int(b), 3)


def design(U):
    """Covariates: area, bedroom class dummies (1, 2, 3+ against 0), proportion, normalised entry depth."""
    X = []
    for u in U:
        bc = bedclass(u["bedrooms"])
        X.append([1.0, u["area"], bc == 1, bc == 2, bc == 3, u["prop"], u["entry_depth_n"]])
    return np.array(X, dtype=float)


XNAMES = ["const", "area", "bed1", "bed2", "bed3plus", "prop", "entry_depth_n"]


def complete(u):
    return u["prop"] is not None and u["entry_depth_n"] is not None


def pct(x):
    return round(100 * float(np.mean(x)), 1) if len(x) else None


def r3(x):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), 4)


def terc_medians(xs, ys, cuts):
    xs, ys = np.asarray(xs), np.asarray(ys)
    out = []
    for lo, hi in ((-np.inf, cuts[0]), (cuts[0], cuts[1]), (cuts[1], np.inf)):
        m = (xs > lo) & (xs <= hi)
        out.append({"n": int(m.sum()), "median_share": r3(np.median(ys[m])) if m.any() else None,
                    "p95_share": r3(np.percentile(ys[m], 95)) if m.any() else None,
                    "pct_with_corridor": pct(ys[m] > 0) if m.any() else None})
    return out


# ------------------------------------------------------------------ paper summary
def summary(res):
    """The values that paper2/draft.md prints, rounded as the paper rounds them: shares of unit
    area to three decimals, Spearman coefficients to two, percentages and interval ends to one.
    Every value is read from res, the content of result.json."""
    f1 = lambda x: f"{x:.1f}"  # noqa: E731
    f2 = lambda x: f"{x:.2f}"  # noqa: E731
    f3 = lambda x: f"{x:.3f}"  # noqa: E731
    i3 = res["item3"]
    L = ["# In-unit corridor share, controlled: values printed in paper2/draft.md",
         "", "Generated by paper2/corridor/controlled.py from the values of result.json.", "",
         "## Built units by bedroom class (n, median share, 95th percentile share)", ""]
    for k, v in i3["by_bedrooms"].items():
        L.append(f"- {k}: n {v['n']}, median {f3(v['median'])}, p95 {f3(v['p95'])}")
    L += ["", "## Spearman coefficients on built units (rho, p)", ""]
    for nm in ("bedrooms", "area", "prop", "entry_depth", "entry_depth_n"):
        s = i3[f"spearman_{nm}"]
        L.append(f"- {nm}: rho {f2(s['rho'])}, p {s['p']}, n {s['n']}")
    L += ["", "## Within bedroom class (n, rho of normalised entry depth, rho of proportion)", ""]
    for k, v in i3["within_bedroom_class_spearman"].items():
        L.append(f"- {k}: n {v['n']}, entry depth {f2(v['rho_entry_depth_n'])}, proportion {f2(v['rho_prop'])}")
    L += ["", "## Generated against built, per group", "",
          "group: layouts, unit pairs, mean share generated / built, above the conditional 95th "
          "percentile generated / built (%), excess (points, 95 per cent interval), stratified "
          "generated / built (%), explained part of the mean difference (interval)", ""]
    for g, v in res["item4"].items():
        ci, ce = v["ci95"]["qr_excess"], v["ci95"]["explained"]
        L.append(f"- {g}: {v['layouts']}, {v['units_g']}, {f3(v['mean_g'])} / {f3(v['mean_b'])}, "
                 f"{f1(v['qr_pct_g'])} / {f1(v['qr_pct_b'])}, {f1(v['qr_excess'])} ({f1(ci[0])} to {f1(ci[1])}), "
                 f"{f1(v['strat_pct_g'])} / {f1(v['strat_pct_b'])}, {f3(v['explained'])} ({f3(ce[0])} to {f3(ce[1])})")
    L += ["", f"Built units above the fitted 95th percentile, in-sample: {f1(res['models']['qr95_built_pct_above'])} "
          f"per cent of {res['models']['n_built_fit']}.", ""]
    return "\n".join(L)


# ------------------------------------------------------------------ main
def main():
    log = {"parse_fail": [], "door_kinds_built": Counter()}
    rows = load_rows()
    instances = sorted({(r["floor_id"], r["condition"]) for r in rows})
    # built units per instance
    built = {}
    for fid, cond in instances:
        inst = inst_of(fid, cond)
        ans = json.loads((V1 / "answers" / f"{fid}.json").read_text(encoding="utf-8"))
        for d in ans["doors"]:
            log["door_kinds_built"][d["kind"]] += 1
        for u in ans["units"]:
            for r in u["rooms"]:
                log.setdefault("built_room_keys", set()).update(r.keys())
        us = unit_table(json.dumps(G.answer_to_output(ans, cond)), inst, log)
        for u in us:
            u.update(inst=f"{fid}_{cond}", group="built", layout="built")
        built[(fid, cond)] = us
    # generated units, layouts passing both levels
    gen = defaultdict(list)
    nlay = Counter()
    for r in rows:
        g = f"{r['model']}_{r['mode']}"
        if g not in GROUPS or not r.get("parse_ok"):
            continue
        if not (r.get("graded_verdict") == "PASS" and r.get("practice_verdict") == "PASS"):
            continue
        inst = inst_of(r["floor_id"], r["condition"])
        try:
            us = unit_table(output_path(r).read_text(encoding="utf-8"), inst, log)
        except Exception as e:  # noqa: BLE001
            log["parse_fail"].append([g, r["floor_id"], repr(e)[:120]]); continue
        nlay[g] += 1
        for u in us:
            u.update(inst=f"{r['floor_id']}_{r['condition']}", group=g, layout=f"s{r['sample']}")
        gen[g].extend(us)
    log["layouts"] = dict(nlay)
    log["door_kinds_built"] = dict(log["door_kinds_built"])
    log["built_room_keys"] = sorted(log.get("built_room_keys", []))

    B = [u for us in built.values() for u in us]
    allU = B + [u for g in GROUPS for u in gen[g]]
    cols = ["inst", "group", "layout", "unit_index", "area", "zimmer_prog", "net_area_prog", "zimmer", "n_rooms",
            "bedrooms", "living", "prop", "rect", "ipq", "n_parts", "facade_len", "n_entrance", "entry_depth",
            "entry_depth_n", "corr_area", "corr_share", "corr_width", "has_corridor"]
    with open(OUT / "units.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for u in allU:
            w.writerow({k: (round(v, 4) if isinstance(v, float) else v) for k, v in u.items()})
    log["units"] = {"built": len(B), **{g: len(gen[g]) for g in GROUPS}}
    log["missing_cov"] = {g: sum(not complete(u) for u in (B if g == "built" else gen[g])) for g in ["built"] + GROUPS}
    log["multi_part_units"] = {g: sum(u["n_parts"] > 1 for u in (B if g == "built" else gen[g])) for g in ["built"] + GROUPS}
    log["entrance_not_one"] = {g: sum(u["n_entrance"] != 1 for u in (B if g == "built" else gen[g])) for g in ["built"] + GROUPS}

    res = {"log": log}

    # ---------------- item 2: partition and pairing
    pair = {}
    for g in GROUPS:
        d_share, d_prop, d_depth, d_area, same_bed, n = [], [], [], [], 0, 0
        for u in gen[g]:
            fid, cond = u["inst"].split("_")
            bmap = {b["unit_index"]: b for b in built[(int(fid), cond)]}
            b = bmap.get(u["unit_index"])
            if b is None:
                continue
            n += 1
            same_bed += u["bedrooms"] == b["bedrooms"]
            d_share.append(u["corr_share"] - b["corr_share"]); d_area.append(u["area"] - b["area"])
            if u["prop"] and b["prop"]:
                d_prop.append(u["prop"] - b["prop"])
            if u["entry_depth_n"] is not None and b["entry_depth_n"] is not None:
                d_depth.append(u["entry_depth_n"] - b["entry_depth_n"])
        pair[g] = {"paired_units": n, "same_bedroom_count_pct": round(100 * same_bed / n, 1) if n else None,
                   "mean_d_share": r3(np.mean(d_share)), "median_d_share": r3(np.median(d_share)),
                   "pct_gen_share_higher": pct(np.array(d_share) > 0),
                   "median_d_prop": r3(np.median(d_prop)), "median_d_entry_depth_n": r3(np.median(d_depth)),
                   "median_d_area": r3(np.median(d_area))}
    res["item2"] = {
        "answer": "Partition drawn by the model. The instance gives the plate outline, cores (given condition), "
                  "structural walls and a per-unit programme (unit_index, Swiss room count, target net area); "
                  "no unit outline. Units pair one to one by unit_index (same programme row), so type and target "
                  "area are fixed per pair but outline, position and entry are the model's.",
        "evidence": ["tools/probes/frontier/v1/prompt_rules.md:14 (programme: unit_index, rooms, net_area)",
                     "instance keys: floor_id, units, outline, plate_area, condition, cores|core_brief, structural_walls, programme",
                     "tools/probes/frontier/v1/grade.py:355-382 check_programme (unit_index set, room count, net area within PROG_TOL)"],
        "paired_per_unit": pair}

    # ---------------- item 3: architect's statements on built units
    s = np.array([u["corr_share"] for u in B])
    bc = np.array([bedclass(u["bedrooms"]) for u in B])
    by_type = {}
    for k in range(4):
        m = bc == k
        by_type[["0", "1", "2", "3+"][k]] = {"n": int(m.sum()), "median": r3(np.median(s[m])), "p95": r3(np.percentile(s[m], 95)),
                                            "pct_with_corridor": pct(s[m] > 0), "pct_above_0.209": pct(s[m] > Q95)}
    BC = [u for u in B if complete(u)]
    sc = np.array([u["corr_share"] for u in BC])
    item3 = {"by_bedrooms": by_type}
    for nm in ("bedrooms", "zimmer", "area", "prop", "rect", "ipq", "entry_depth", "entry_depth_n"):
        x = np.array([u[nm] for u in BC], dtype=float)
        rho, p = spearmanr(x, sc)
        item3[f"spearman_{nm}"] = {"rho": r3(rho), "p": float(f"{p:.2g}"), "n": len(x)}
    pc = np.percentile([u["prop"] for u in BC], [100 / 3, 200 / 3])
    dc = np.percentile([u["entry_depth_n"] for u in BC], [100 / 3, 200 / 3])
    item3["prop_tercile_cuts"] = [r3(c) for c in pc]
    item3["prop_terciles"] = terc_medians([u["prop"] for u in BC], sc, pc)
    item3["entry_depth_n_tercile_cuts"] = [r3(c) for c in dc]
    item3["entry_depth_n_terciles"] = terc_medians([u["entry_depth_n"] for u in BC], sc, dc)
    # within bedroom class: does proportion and depth still rank share?
    within = {}
    for k in range(4):
        sub_ = [u for u in BC if bedclass(u["bedrooms"]) == k]
        if len(sub_) >= 20:
            y = [u["corr_share"] for u in sub_]
            within[["0", "1", "2", "3+"][k]] = {
                "n": len(sub_),
                "rho_prop": r3(spearmanr([u["prop"] for u in sub_], y)[0]),
                "rho_entry_depth_n": r3(spearmanr([u["entry_depth_n"] for u in sub_], y)[0]),
                "rho_area": r3(spearmanr([u["area"] for u in sub_], y)[0])}
    item3["within_bedroom_class_spearman"] = within
    res["item3"] = item3

    # ---------------- models fitted on built units (complete cases)
    Xb = design(BC); yb = sc
    beta, *_ = np.linalg.lstsq(Xb, yb, rcond=None)
    resid_b = yb - Xb @ beta
    qr = QuantileRegressor(quantile=0.95, alpha=0.0, fit_intercept=False, solver="highs").fit(Xb, yb)
    gq = qr.coef_
    res["models"] = {"ols_coef": dict(zip(XNAMES, map(r3, beta))),
                     "ols_r2": r3(1 - resid_b.var() / yb.var()),
                     "qr95_coef": dict(zip(XNAMES, map(r3, gq))),
                     "qr95_built_pct_above": pct(yb > Xb @ gq),
                     "n_built_fit": len(yb)}

    # ---------------- strata (bedroom class x proportion tercile, cuts from built units)
    def stratum_raw(u):
        t = 0 if u["prop"] <= pc[0] else (1 if u["prop"] <= pc[1] else 2)
        return (bedclass(u["bedrooms"]), t)
    cnt = Counter(stratum_raw(u) for u in BC)
    smap, merges = {}, []
    classes = list(range(4))
    cls_map = {}
    # bedroom classes with fewer than MIN_STRATUM built units merge into the class below
    for k in classes:
        tot = sum(cnt[(k, t)] for t in range(3))
        cls_map[k] = k if tot >= MIN_STRATUM or k == 0 else cls_map[k - 1]
        if cls_map[k] != k:
            merges.append(f"bedroom class {k} ({tot} built) merged into {cls_map[k]}")
    ccnt = Counter((cls_map[a], t) for (a, t), v in cnt.items() for _ in range(v))
    for k in set(cls_map.values()):
        if any(ccnt[(k, t)] < MIN_STRATUM for t in range(3)):
            merges.append(f"bedroom class {k}: proportion terciles merged ({[ccnt[(k, t)] for t in range(3)]} built)")
            for t in range(3):
                smap[(k, t)] = (k, -1)
        else:
            for t in range(3):
                smap[(k, t)] = (k, t)

    def stratum(u):
        a, t = stratum_raw(u)
        return smap[(cls_map[a], t)]
    sq95 = {}
    for st in set(smap.values()):
        v = [u["corr_share"] for u in BC if stratum(u) == st]
        sq95[st] = float(np.percentile(v, 95))
    res["strata"] = {"merges": merges, "q95": {str(k): r3(v) for k, v in sorted(sq95.items())},
                     "built_counts": {str(k): sum(stratum(u) == k for u in BC) for k in sorted(sq95)}}

    # ---------------- item 4 and 5 per group
    def metrics(Gu, Bu):
        """Gu, Bu: complete-case unit lists. Returns headline metrics."""
        ys_g = np.array([u["corr_share"] for u in Gu]); ys_b = np.array([u["corr_share"] for u in Bu])
        Xg, Xbp = design(Gu), design(Bu)
        out = {"raw_pct_g": pct(ys_g > Q95), "raw_pct_b": pct(ys_b > Q95),
               "strat_pct_g": pct(np.array([u["corr_share"] > sq95[stratum(u)] for u in Gu])),
               "strat_pct_b": pct(np.array([u["corr_share"] > sq95[stratum(u)] for u in Bu])),
               "qr_pct_g": pct(ys_g > Xg @ gq), "qr_pct_b": pct(ys_b > Xbp @ gq),
               "mean_g": float(ys_g.mean()), "mean_b": float(ys_b.mean()),
               "res_mean_g": float((ys_g - Xg @ beta).mean()), "res_mean_b": float((ys_b - Xbp @ beta).mean()),
               "res_med_g": float(np.median(ys_g - Xg @ beta)), "res_med_b": float(np.median(ys_b - Xbp @ beta)),
               "pred_g": float((Xg @ beta).mean()), "pred_b": float((Xbp @ beta).mean())}
        for a in ("raw", "strat", "qr"):
            out[f"{a}_excess"] = out[f"{a}_pct_g"] - out[f"{a}_pct_b"]
        out["res_mean_excess"] = out["res_mean_g"] - out["res_mean_b"]
        out["raw_mean_diff"] = out["mean_g"] - out["mean_b"]
        out["explained"] = out["pred_g"] - out["pred_b"]
        out["unexplained"] = out["raw_mean_diff"] - out["explained"]
        return out

    rng = np.random.default_rng(SEED)
    item4, item5 = {}, {}
    for g in GROUPS:
        Gall = gen[g]
        insts = sorted({u["inst"] for u in Gall})
        Ball = [u for i in insts for u in built[tuple([int(i.split("_")[0]), i.split("_")[1]])]]
        Gc = [u for u in Gall if complete(u)]
        Bc = [u for u in Ball if complete(u)]
        M = metrics(Gc, Bc)
        # bootstrap over instances
        gi, bi = defaultdict(list), defaultdict(list)
        for u in Gc:
            gi[u["inst"]].append(u)
        for u in Bc:
            bi[u["inst"]].append(u)
        keys_ = ["raw_excess", "strat_excess", "qr_excess", "res_mean_excess", "raw_mean_diff", "explained", "unexplained"]
        boot = {k: [] for k in keys_}
        for _ in range(NBOOT):
            pick = rng.choice(insts, size=len(insts), replace=True)
            gg = [u for i in pick for u in gi[i]]; bb = [u for i in pick for u in bi[i]]
            if not gg or not bb:
                continue
            m = metrics(gg, bb)
            for k in keys_:
                boot[k].append(m[k])
        ci = {k: [r3(np.percentile(v, 2.5)), r3(np.percentile(v, 97.5))] for k, v in boot.items()}
        # stratum table
        st_tab = {}
        for st in sorted(sq95):
            gs = [u["corr_share"] for u in Gc if stratum(u) == st]
            bs = [u["corr_share"] for u in Bc if stratum(u) == st]
            st_tab[str(st)] = {"n_g": len(gs), "n_b": len(bs),
                               "pct_above_g": pct(np.array(gs) > sq95[st]) if gs else None,
                               "pct_above_b": pct(np.array(bs) > sq95[st]) if bs else None,
                               "median_g": r3(np.median(gs)) if gs else None,
                               "median_b": r3(np.median(bs)) if bs else None}
        item4[g] = {"layouts": nlay[g], "instances": len(insts), "units_g": len(Gall), "units_b": len(Ball),
                    "complete_g": len(Gc), "complete_b": len(Bc),
                    "raw_pct_above_0.209_all_units": [pct(np.array([u["corr_share"] for u in Gall]) > Q95),
                                                      pct(np.array([u["corr_share"] for u in Ball]) > Q95)],
                    **{k: r3(v) for k, v in M.items()}, "ci95": ci, "strata": st_tab}
        # item 5: covariates
        cov = {}
        for nm in ("area", "bedrooms", "zimmer", "n_rooms", "prop", "rect", "ipq", "entry_depth", "entry_depth_n", "facade_len"):
            a = [u[nm] for u in Gall if u[nm] is not None]; b = [u[nm] for u in Ball if u[nm] is not None]
            cov[nm] = {"median_g": r3(np.median(a)), "median_b": r3(np.median(b)),
                       "mean_g": r3(np.mean(a)), "mean_b": r3(np.mean(b))}
        cov["pct_with_corridor"] = [pct([u["has_corridor"] for u in Gall]), pct([u["has_corridor"] for u in Ball])]
        cov["pct_prop_above_built_top_tercile"] = [pct([u["prop"] > pc[1] for u in Gall if u["prop"]]),
                                                   pct([u["prop"] > pc[1] for u in Ball if u["prop"]])]
        cov["pct_depth_above_built_top_tercile"] = [pct([u["entry_depth_n"] > dc[1] for u in Gall if u["entry_depth_n"] is not None]),
                                                    pct([u["entry_depth_n"] > dc[1] for u in Ball if u["entry_depth_n"] is not None])]
        item5[g] = cov
    res["item4"] = item4
    res["item5"] = item5
    res["decomposition"] = {g: {"raw_mean_diff": item4[g]["raw_mean_diff"], "explained_by_covariates": item4[g]["explained"],
                                "within_type_and_shape": item4[g]["unexplained"],
                                "ci95_explained": item4[g]["ci95"]["explained"],
                                "ci95_unexplained": item4[g]["ci95"]["unexplained"]} for g in GROUPS}
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    (OUT / "summary.md").write_text(summary(res), encoding="utf-8")
    print(json.dumps({"log": {k: v for k, v in log.items() if k != "parse_fail"}, "parse_fail": len(log["parse_fail"]),
                      "models": res["models"], "strata": res["strata"]}, default=str))


if __name__ == "__main__":
    main()
