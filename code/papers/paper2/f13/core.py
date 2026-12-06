"""Freeze-13 postmortem for paper 2: every number the paper may cite from the f13 reruns.

Reads the run ledgers under benchmark/harness/runs/ of the main checkout (rerun-claude-f13,
rerun-codex-f13, rerun-codex-once-f13, rerun-qwen-f13; untracked, found as the first folder at or
above this file that holds them), the freeze-13 grade record of every row, the manifest and
instance files under benchmark/instances/rerun150 and the built plan of every floor, graded through
benchmark/grade.py grade_built and cached one JSON file per floor in $F13_BUILT_CACHE (default
<system temp>/f13built). A half-written last ledger line is skipped; every
batch is complete and each n is printed. Writes core.md and core.json next to itself; single
process; the bootstrap has a fixed seed, so two runs over the same ledgers and cache write
identical files.

Run from the repository root with the main checkout's interpreter:
    python -E papers/paper2/f13/core.py
"""
import contextlib, io, json, math, os, re, statistics as st, sys, tempfile, time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
MAIN = next(p for p in (HERE, *HERE.parents) if (p / "benchmark/harness/runs/rerun-claude-f13").is_dir())
RUNS = MAIN / "benchmark/harness/runs"
INSTANCES = MAIN / "benchmark/instances/rerun150"
CACHE = Path(os.environ.get("F13_BUILT_CACHE") or Path(tempfile.gettempdir()) / "f13built")
os.environ.setdefault("MSD_V2_DATA", str(MAIN / "data/msd/v2"))

LEDGERS = [("claude", "rerun-claude-f13"), ("codex", "rerun-codex-f13"),
           ("codex", "rerun-codex-once-f13"), ("qwen", "rerun-qwen-f13")]
VENDORS = ["claude", "codex", "qwen"]
CELLS = ["implicit-once", "implicit-tools", "explicit-once", "explicit-grader"]
AB = {"implicit-once": "io", "implicit-tools": "it", "explicit-once": "eo", "explicit-grader": "eg"}
TIERS = ["code", "practice", "preference", "ALL"]
# Rules 1 to 31 in benchmark/prompt_rules.md order, by the check names the grader writes.
RULES = ["programme", "geometry admission", "wall thickness", "tiling", "demising", "unit access",
         "entrance door width", "room door width", "corridor width", "escape length", "exit count",
         "room minimum", "window wall",
         "room proportion", "kitchen area", "bath area", "angle regularity", "corridor share", "bath width",
         "kitchen shape", "glazing area", "daylight reach", "hallway end", "storeroom ratio",
         "circulation", "bedroom entry", "kitchen size", "kitchen proportion", "living split",
         "bathroom count", "bathroom facing"]
NUM = {r: i + 1 for i, r in enumerate(RULES)}
TIER_OF = {r: ("code" if NUM[r] <= 13 else "practice" if NUM[r] <= 24 else "preference") for r in RULES}
NBOOT, SEED = 2000, 20261123
MIN_N = 10  # agent judgment: a rate on fewer than 10 graded plans moves 10 points per plan, too coarse to class
# Rule class thresholds (agent judgment: they sort rules by whether stating them in the prompt removes
# the failure; per cent failure rates of one vendor).
T_TACIT_IO, T_TACIT_EO, T_SKILL, T_RESID_EO = 10, 3, 3, 8
CLASSES = ["tacit", "skill", "residue", "other"]


# ------------------------------------------------------------------ loading
def ledger_rows():
    for vendor, d in LEDGERS:
        for i, line in enumerate((RUNS / d / "ledger.jsonl").read_text(encoding="utf-8").splitlines()):
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue  # a half-written last line of a running batch
            if r.get("vendor") == vendor:
                r["_order"] = i
                yield r


def grade_path(r):
    g = RUNS / "rerun-claude-f13/grade" / f"claude_{r['floor_id']}_{r['cell']}_s1.json"
    if r["vendor"] == "claude" and g.is_file():
        return g
    return MAIN / r["record"].replace("\\", "/") / "grade.json"


def ensure_built(fids):
    CACHE.mkdir(parents=True, exist_ok=True)
    todo = [f for f in sorted(fids) if not (CACHE / f"{f}.json").is_file()]
    if not todo:
        return
    sys.path.insert(0, str(MAIN / "benchmark"))
    import grade as G
    G.OUT_ROOT = CACHE / "_gradeout"
    for d in ("out", "figures"):
        (G.OUT_ROOT / d).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for i, fid in enumerate(todo):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rec = G.grade_built(fid, "given", quiet=True)
            rec = json.loads(json.dumps(rec, default=str))
        except Exception as e:  # noqa: BLE001
            rec = {"error": f"{type(e).__name__}: {e}"}
        (CACHE / f"{fid}.json").write_text(json.dumps(rec), encoding="utf-8")
        print(f"built {fid} {i + 1}/{len(todo)} {time.time() - t0:.0f}s", file=sys.stderr, flush=True)


def statuses(rec):
    return {c["check"]: (c["status"], c.get("detail") or "")
            for t in ("checks", "practice", "preference") for c in rec.get(t) or []}


def tier_pass(rec, timed_out=False):
    # Mirrors benchmark/harness/bench.py RATES: a run stopped at the time limit passes no tier,
    # whatever the answer it left grades; the per-rule tables still read that answer's statuses.
    ok = not timed_out
    t = {"code": ok and rec.get("verdict") == "PASS", "practice": ok and rec.get("practice_verdict") == "PASS",
         "preference": ok and rec.get("preference_verdict") == "PASS"}
    t["ALL"] = all(t.values())
    return t


def fl(xs):
    return [x for x in xs if isinstance(x, (int, float)) and not isinstance(x, bool)]


def margins(rec, s):
    """Binding (worst-unit) margin of the eight numeric rules; positive = inside the line."""
    m = {}
    units = list(((rec.get("practice_values") or {}).get("units") or {}).values())
    devs = [abs(float(x)) for x in re.findall(r"\(([+-]?\d+\.?\d*)%\)", s.get("programme", ("", ""))[1])]
    if devs:
        m["programme"] = 10 - max(devs)
    x = re.search(r"thickest ([\d.]+) m \(cap ([\d.]+)", s.get("wall thickness", ("", ""))[1])
    if x:
        m["wall thickness"] = float(x[2]) - float(x[1])
    x = re.search(r"coverage ([\d.]+)", s.get("tiling", ("", ""))[1])
    if x:
        m["tiling"] = float(x[1]) - 0.95
    for name, k, thr in (("room proportion", "proportion", 0.37), ("kitchen area", "kitchen", 3.2),
                         ("bath width", "bath_short", 1.26)):
        v = fl(u.get(k) for u in units)
        if v:
            m[name] = min(v) - thr
    he = fl((u.get("hall") or {}).get("hall_end_max") for u in units)
    if he:
        m["hallway end"] = 4.31 - max(he)
    cs = (rec.get("practice_values") or {}).get("corridor_share")
    if cs is None:
        cs = (rec.get("held_out") or {}).get("corridor_share")
    if isinstance(cs, (int, float)):
        m["corridor share"] = 0.087 - cs
    return m


def load(block_of):
    runs, first_host = [], None
    for r in ledger_rows():
        rec = json.loads(grade_path(r).read_text(encoding="utf-8"))
        s = statuses(rec)
        host = None
        if r["vendor"] == "qwen":  # the vendor file changed with the host switch (fix e792a80)
            first_host = first_host or r.get("vendor_sha256")
            host = 1 if r.get("vendor_sha256") == first_host else 2
        parsed = s.get("parse", ("fail",))[0] == "pass"
        runs.append(dict(vendor=r["vendor"], cell=r["cell"], fid=int(r["floor_id"]), led=r, rec=rec, st=s,
                         parsed=parsed, timed_out=bool(r.get("timed_out")), valid=parsed and not r.get("timed_out"),
                         block=block_of[int(r["floor_id"])], host=host, order=r["_order"],
                         tp=tier_pass(rec, bool(r.get("timed_out"))), m=margins(rec, s)))
    runs.sort(key=lambda x: (VENDORS.index(x["vendor"]), CELLS.index(x["cell"]), x["fid"]))
    return runs


def load_built(fids):
    built, errors = {}, {}
    for f in sorted(fids):
        p = CACHE / f"{f}.json"
        rec = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"error": "not in the cache"}
        if "error" in rec:
            errors[f] = rec["error"]
            continue
        s = statuses(rec)
        built[f] = dict(fid=f, rec=rec, st=s, tp=tier_pass(rec), m=margins(rec, s), parsed=True)
    return built, errors


# ------------------------------------------------------------------ statistics
def wilson(k, n, z=1.959964):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (round(100 * max(0.0, c - h), 1), round(100 * min(1.0, c + h), 1))


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n
    return round(min(1.0, 2 * tail), 6)


_IDX = {}


def draws(n, salt=0):
    """Floor resampling indices: NBOOT draws of n floors with replacement, fixed seed."""
    if (n, salt) not in _IDX:
        _IDX[(n, salt)] = np.random.default_rng(SEED + salt).integers(0, n, (NBOOT, n))
    return _IDX[(n, salt)]


def _ci(x):
    x = x[np.isfinite(x)]
    if not len(x):
        return (None, None)
    lo, hi = np.percentile(x, [2.5, 97.5])
    return (round(100 * float(lo), 1) + 0.0, round(100 * float(hi), 1) + 0.0)  # + 0.0 clears a -0.0


def boot_rate(num, den):
    """Ratio of sums over floors with a floor-resampling 95 per cent interval (per cent)."""
    num, den = np.asarray(num, float), np.asarray(den, float)
    if den.sum() == 0:
        return dict(pct=None, lo=None, hi=None)
    idx = draws(len(num))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = num[idx].sum(1) / den[idx].sum(1)
    lo, hi = _ci(b)
    return dict(pct=round(100 * num.sum() / den.sum(), 1), lo=lo, hi=hi)


def boot_diff(nA, dA, nB, dB):
    """B minus A, ratio of sums over the same floors, resampled together (percentage points)."""
    nA, dA, nB, dB = (np.asarray(x, float) for x in (nA, dA, nB, dB))
    if dA.sum() == 0 or dB.sum() == 0:
        return dict(a=None, b=None, d=None, lo=None, hi=None)
    idx = draws(len(nA))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = nB[idx].sum(1) / dB[idx].sum(1) - nA[idx].sum(1) / dA[idx].sum(1)
    lo, hi = _ci(b)
    a_, b_ = nA.sum() / dA.sum(), nB.sum() / dB.sum()
    return dict(a=round(100 * a_, 1), b=round(100 * b_, 1), d=round(100 * (b_ - a_), 1) + 0.0, lo=lo, hi=hi)


def boot_diff_unpaired(xA, xB):
    """Rate of B minus rate of A over two independent sets of runs (percentage points)."""
    xA, xB = np.asarray(xA, float), np.asarray(xB, float)
    if not len(xA) or not len(xB):
        return dict(a=None, b=None, d=None, lo=None, hi=None)
    b = xB[draws(len(xB), 2)].mean(1) - xA[draws(len(xA), 1)].mean(1)
    lo, hi = _ci(b)
    return dict(a=round(100 * xA.mean(), 1), b=round(100 * xB.mean(), 1), d=round(100 * (xB.mean() - xA.mean()), 1),
                lo=lo, hi=hi)


def pct(k, n, d=1):
    return round(100 * k / n, d) if n else None


def fp(x, d=1):
    return "-" if x is None else f"{x:.{d}f}"


def fpv(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def fci(x):
    return "-" if x.get("lo") is None else f"[{x['lo']:.1f}, {x['hi']:.1f}]"


def fdiff(x):
    return "-" if x.get("d") is None else f"{x['d']:+.1f} {fci(x)}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def rate_kn(xs):
    """xs: per-floor 0/1 (one run per floor in a vendor and cell). Bootstrap primary, Wilson secondary."""
    k, n = int(sum(xs)), len(xs)
    b = boot_rate(xs, [1] * n)
    return dict(k=k, n=n, pct=pct(k, n), lo=b["lo"], hi=b["hi"], wlo=wilson(k, n)[0], whi=wilson(k, n)[1])


def fmt_kn(x):
    if not x["n"]:
        return "-"
    return f"{x['k']}/{x['n']} {x['pct']:.1f} [{x['lo']:.1f}, {x['hi']:.1f}] W[{x['wlo']:.1f}, {x['whi']:.1f}]"


def rule_counts(r, rules):
    """(failures, graded) of a run over a rule set; pass and fail count, n/a and skip do not."""
    if r is None:
        return (0, 0)
    f = g = 0
    for rule in rules:
        s = r["st"].get(rule, ("",))[0]
        if s in ("pass", "fail"):
            g += 1
            f += s == "fail"
    return (f, g)


# ------------------------------------------------------------------ context
class Ctx:
    def __init__(self, runs, built, errors, inst, block_of):
        self.runs, self.built, self.errors, self.inst, self.block_of = runs, built, errors, inst, block_of
        self.by = {(r["vendor"], r["cell"], r["fid"]): r for r in runs}
        g = defaultdict(list)
        for r in runs:
            g[(r["vendor"], r["cell"])].append(r)
        self.G = [(k, g[k]) for k in ((v, c) for v in VENDORS for c in CELLS) if g.get(k)]
        self.cell_floors = {k: sorted(r["fid"] for r in rs) for k, rs in self.G}

    def shared(self, v, a, b):
        return sorted(set(self.cell_floors.get((v, a), [])) & set(self.cell_floors.get((v, b), [])))


# ------------------------------------------------------------------ sections
def headline(C):
    res, rows = [], []
    for (v, c), rs in C.G:
        d = dict(vendor=v, cell=c, n=len(rs), parse_fail=sum(not r["parsed"] for r in rs),
                 timed_out=sum(r["timed_out"] for r in rs),
                 **{t: rate_kn([r["tp"][t] for r in rs]) for t in TIERS})
        res.append(d)
        rows.append([v, c, d["n"], d["parse_fail"], d["timed_out"]] + [fmt_kn(d[t]) for t in TIERS])
    cap = ("Headline per vendor and cell. n = ledger rows (runs, one per floor: no floor repeats within a "
           "vendor and cell); parse fail = runs whose answer did not parse (no file, or a parse error), counted "
           "as failing every tier; timeout = runs stopped at the time limit, counted "
           "as failing every tier as in benchmark/harness/bench.py RATES; the answer such a run left is graded "
           "and enters only the per-rule tables, and the valid-runs-only tables exclude the run. "
           "Each tier entry is passes/n, per cent, the floor-resampling bootstrap 95 per cent interval ("
           f"{NBOOT} draws, fixed seed; primary) and the Wilson 95 per cent interval (W, secondary). ALL = "
           "code, practice and preference verdicts all PASS on the freeze-13 grade record of a run that did not time out. A bootstrap interval "
           "of a 0/n or n/n rate collapses to a point; read the Wilson interval there.")
    tabs = [(cap, table(["vendor", "cell", "n", "parse fail", "timeout", "code", "practice", "preference", "ALL"],
                        rows))]
    vres, vrows = [], []
    for (v, c), rs in C.G:
        ok = [r for r in rs if r["valid"]]
        d = dict(vendor=v, cell=c, n=len(rs), invalid=len(rs) - len(ok),
                 **{f"{t}_all": rate_kn([r["tp"][t] for r in rs]) for t in TIERS},
                 **{f"{t}_valid": rate_kn([r["tp"][t] for r in ok]) for t in TIERS})
        vres.append(d)
        vrows.append([v, c, len(rs), d["invalid"]] + [f"{fp(d[t + '_all']['pct'])} / {fp(d[t + '_valid']['pct'])} "
                                                       f"{fci(d[t + '_valid'])}" for t in TIERS])
    tabs.append(("Two denominators. Per tier: rate with timeouts and invalid outputs counted as failures (all "
                 "runs, as in the headline) / rate with them excluded (valid runs only: parsed and not timed out), "
                 "with the bootstrap interval of the second. invalid = runs that timed out or did not parse.",
                 table(["vendor", "cell", "runs", "invalid"] + [f"{t} all / valid" for t in TIERS], vrows)))
    hres, hrows = [], []
    for (v, c), rs in C.G:
        if v != "qwen":
            continue
        h1 = [r for r in sorted(rs, key=lambda r: r["order"]) if r["host"] == 1]
        h2 = [r for r in sorted(rs, key=lambda r: r["order"]) if r["host"] == 2]
        if not h1 or not h2:
            hres.append(dict(cell=c, host1=len(h1), host2=len(h2)))
            continue
        for t in TIERS:
            d = boot_diff_unpaired([r["tp"][t] for r in h1], [r["tp"][t] for r in h2])
            d.update(cell=c, tier=t, host1=len(h1), host2=len(h2))
            hres.append(d)
            hrows.append([c, t, len(h1), len(h2), fp(d["a"]), fp(d["b"]), fdiff(d)])
    span = [d["cell"] for d in hres if "tier" not in d]
    q = [r for r in C.runs if r["vendor"] == "qwen"]
    tabs.append(("Qwen host switch. The Qwen batch changed its API host mid-batch (harness fix e792a80; the "
                 "vendor file's hash changes with it): the first host serves the first "
                 f"{sum(r['host'] == 1 for r in q)} ledger rows, the second the remaining "
                 f"{sum(r['host'] == 2 for r in q)}. Cells with runs on both hosts, rate on each and second minus "
                 "first (percentage points) with an unpaired bootstrap interval (runs resampled within each host; "
                 "the floors differ between the two parts, since a cell runs its floors in manifest order). "
                 f"Cells on one host only: {span or 'none'}.",
                 table(["cell", "tier", "runs host 1", "runs host 2", "host 1 %", "host 2 %", "difference"], hrows)))
    return dict(headline=res, denominators=vres, qwen_host=hres), tabs


def rule_rates(C):
    cols = [(f"{v[:2]}-{AB[c]}", [r["st"] for r in rs]) for (v, c), rs in C.G]
    cols.append(("built", [b["st"] for b in C.built.values()]))
    rate, rows, nrows, skip = {}, [], [], []
    for rule in RULES:
        row, nrow, srow = [NUM[rule], rule], [NUM[rule], rule], [NUM[rule], rule]
        for name, sts in cols:
            xs = [s[rule][0] for s in sts if rule in s]
            f, p = xs.count("fail"), xs.count("pass")
            sk = sum(1 for s in sts if rule in s and s[rule][0] == "skip" and s.get("parse", ("",))[0] == "pass")
            rate[(name, rule)] = dict(fail=f, n=f + p, pct=pct(f, f + p), na=xs.count("n/a"), skip_after_parse=sk)
            row.append(fp(pct(f, f + p), 0))
            nrow.append(f + p)
            srow.append(sk)
        rows.append(row)
        nrows.append(nrow)
        if any(srow[2:]):
            skip.append(srow)
    head = ["#", "rule"] + [n for n, _ in cols]
    tabs = [("Failure rate per rule, per cent = fail / (pass + fail) over the graded plans of each vendor and cell "
             "(io implicit-once, it implicit-tools, eo explicit-once, eg explicit-grader; cl Claude, co Codex, qw "
             "Qwen) and over the built plans of all ledger floors. Excluded from the denominator: n/a (the rule "
             "does not apply: no such room, or rule 8 on floors of 8 units or fewer) and skip (the plan did not "
             "parse, or for rules 9 to 11 a precondition failed; counts in the skip table below). Every tier is "
             "graded on every parsed plan, so a code failure does not hide a practice or preference rate. "
             "Rule 'area order' (lenient level only, not in the prompt) is not listed.", table(head, rows)),
            ("Denominators of the per-rule failure rates (pass + fail).", table(head, nrows)),
            ("Rules skipped on a parsed plan because a precondition failed (counts of plans).", table(head, skip))]
    return rate, tabs


def vendor_class(rate, v, rule):
    def r(c):
        x = rate.get((f"{v[:2]}-{AB[c]}", rule))
        return x["pct"] if x and x["n"] >= MIN_N else None
    io, it, eo = r("implicit-once"), r("implicit-tools"), r("explicit-once")
    if eo is not None and eo >= T_RESID_EO:
        return "residue"
    if io is not None and eo is not None and io >= T_TACIT_IO and eo <= T_TACIT_EO:
        return "tacit"
    if io is not None and it is not None and io <= T_SKILL and it <= T_SKILL:
        return "skill"
    if io is None or eo is None or it is None:
        return None
    return "other"


def classes(C, rate):
    per = {rule: {v: vendor_class(rate, v, rule) for v in VENDORS} for rule in RULES}
    pooled, lovo = {}, {}
    for rule in RULES:
        cs = [c for c in per[rule].values() if c]
        top = Counter(cs).most_common(1)
        pooled[rule] = top[0][0] if top and top[0][1] >= 2 else None
        for v in VENDORS:
            o = [per[rule][w] for w in VENDORS if w != v]
            lovo[(v, rule)] = o[0] if o[0] and o[0] == o[1] else None
    full = [r for r in RULES if all(per[r][v] for v in VENDORS)]
    same = [r for r in full if len({per[r][v] for v in VENDORS}) == 1]
    rows = []
    for rule in RULES:
        rr = lambda v, c: rate.get((f"{v[:2]}-{AB[c]}", rule), {}).get("pct")  # noqa: E731
        rows.append([NUM[rule], rule] + [fp(rr(v, "implicit-once")) for v in VENDORS]
                    + [fp(rr(v, "explicit-once")) for v in VENDORS]
                    + [per[rule][v] or "n/d" for v in VENDORS] + [pooled[rule] or "-"])
    cap = (f"Rule classes, per vendor. Criterion (agent judgment, set to sort rules by whether stating them "
           f"removes the failure; failure rates in per cent of one vendor's graded plans, the per-rule rate table): "
           f"residue = explicit-once >= {T_RESID_EO}; else tacit = implicit-once >= {T_TACIT_IO} and explicit-once "
           f"<= {T_TACIT_EO}; else skill = implicit-once <= {T_SKILL} and implicit-tools <= {T_SKILL}; else other. "
           f"n/d = a needed rate rests on fewer than {MIN_N} graded plans (agent judgment: one plan then moves it "
           "by over 10 points). pooled = the class at least two vendors share (used only by the decomposition "
           "table); the intervention, induced-failure and counterfactual tables use, for each vendor, the class "
           "the two other vendors share (leave one vendor out), so a vendor's own rates never define the class "
           f"they are tested on. Agreement: {len(same)} of the {len(full)} rules with a class for all three "
           f"vendors land in the same class for all three ({', '.join(f'{NUM[r]} {per[r][VENDORS[0]]}' for r in same)}); "
           f"{len(RULES) - len(full)} rules are n/d for at least one vendor.")
    tabs = [(cap, table(["#", "rule"] + [f"io {v[:2]}" for v in VENDORS] + [f"eo {v[:2]}" for v in VENDORS]
                        + [f"class {v[:2]}" for v in VENDORS] + ["pooled"], rows))]
    srows, sres = [], {}
    names = [f"{v[:2]}-{AB[c]}" for v in VENDORS for c in ("implicit-once",)]
    for c in ("implicit-once", "implicit-tools"):
        cols = [f"{v[:2]}-{AB[c]}" for v in VENDORS] + ["built"]
        row = [c]
        for i, a in enumerate(cols):
            for b in cols[i + 1:]:
                ks = [r for r in RULES if rate[(a, r)]["n"] >= MIN_N and rate[(b, r)]["n"] >= MIN_N]
                rho = spearmanr([rate[(a, r)]["pct"] for r in ks], [rate[(b, r)]["pct"] for r in ks])
                d = dict(rho=round(float(rho.statistic), 3), p=round(float(rho.pvalue), 6), rules=len(ks))
                sres[f"{c}|{a}|{b}"] = d
                row.append(f"{d['rho']:.2f} (p {fpv(d['p'])}, {d['rules']})")
        srows.append(row)
    pairs = [f"{a[:5]} vs {b[:5]}" for i, a in enumerate(["cl", "co", "qw", "built"]) for b in ["cl", "co", "qw", "built"][i + 1:]]
    tabs.append(("Is which rule is missed a property of the rule? Spearman correlation, across rules, of the "
                 "per-rule failure rates without the rules stated (implicit-once; implicit-tools as a second row) "
                 "between each pair of vendors and between each vendor and the built plans (all ledger floors). "
                 f"Each entry: rho (p, rules with at least {MIN_N} graded plans on both sides).",
                 table(["cell"] + pairs, srows)))
    del names
    return dict(per_vendor=per, pooled=pooled, lovo={f"{v}|{r}": c for (v, r), c in lovo.items()},
                same_class_all_vendors=same, classed_for_all=full, spearman=sres), lovo, pooled, tabs


INTERVENTIONS = [("statement", "implicit-once", "explicit-once"), ("own tools", "implicit-once", "implicit-tools"),
                 ("checker", "explicit-once", "explicit-grader")]


def class_by_intervention(C, lovo):
    res, rows = [], []
    for cls in CLASSES:
        for name, a, b in INTERVENTIONS:
            pool = defaultdict(lambda: [0, 0, 0, 0])
            nrules = {}
            for v in VENDORS:
                rules = [r for r in RULES if lovo[(v, r)] == cls]
                nrules[v] = len(rules)
                fs = C.shared(v, a, b)
                if not rules or not fs:
                    continue
                ca = [rule_counts(C.by.get((v, a, f)), rules) for f in fs]
                cb = [rule_counts(C.by.get((v, b, f)), rules) for f in fs]
                d = boot_diff([x[0] for x in ca], [x[1] for x in ca], [x[0] for x in cb], [x[1] for x in cb])
                d.update(vendor=v, cls=cls, intervention=name, rules=len(rules), floors=len(fs))
                res.append(d)
                rows.append([cls, name, v, len(rules), len(fs), fp(d["a"]), fp(d["b"]), fdiff(d)])
                for f, x, y in zip(fs, ca, cb):
                    p = pool[f]
                    p[0] += x[0]; p[1] += x[1]; p[2] += y[0]; p[3] += y[1]
            if pool:
                fs = sorted(pool)
                d = boot_diff(*[[pool[f][i] for f in fs] for i in range(4)])
                d.update(vendor="pooled", cls=cls, intervention=name, rules=sum(nrules.values()), floors=len(fs))
                res.append(d)
                rows.append([cls, name, "pooled", "/".join(str(nrules[v]) for v in VENDORS), len(fs), fp(d["a"]),
                             fp(d["b"]), fdiff(d)])
    cap = ("Rule class by intervention. For each vendor, the rules of a class are those the two other vendors "
           "both place in it (leave one vendor out; rule counts per vendor in the rules column, pooled as "
           "claude/codex/qwen). Failure rate = failed rule checks / graded rule checks (pass + fail) over the "
           "class's rules in the plans of the floors both cells share; change = B minus A in percentage points with "
           "a floor-resampling bootstrap interval. Interventions: statement = implicit-once to explicit-once; own "
           "tools = implicit-once to implicit-tools; checker = explicit-once to explicit-grader. Pooled sums the "
           "three vendors' counts per floor and resamples floors. Prediction under test: statement lowers tacit, "
           "tools lower skill and not tacit, the checker lowers residue.")
    return res, [(cap, table(["class", "intervention", "vendor", "rules", "floors", "A %", "B %", "change"], rows))]


def induced(C):
    res, rows = [], []
    for v in VENDORS:
        for name, a, b in (INTERVENTIONS[0], INTERVENTIONS[2]):
            fs = C.shared(v, a, b)
            for rule in RULES:
                ca = [rule_counts(C.by.get((v, a, f)), [rule]) for f in fs]
                cb = [rule_counts(C.by.get((v, b, f)), [rule]) for f in fs]
                d = boot_diff([x[0] for x in ca], [x[1] for x in ca], [x[0] for x in cb], [x[1] for x in cb])
                if d["d"] is not None and d["d"] > 0:
                    d.update(vendor=v, intervention=name, rule=rule, n_a=sum(x[1] for x in ca),
                             n_b=sum(x[1] for x in cb), clear=d["lo"] > 0)
                    res.append(d)
                    rows.append([v, name, f"{NUM[rule]} {rule}", d["n_a"], d["n_b"], fp(d["a"]), fp(d["b"]), fdiff(d),
                                 "yes" if d["clear"] else ""])
    tabs = [("Induced failures: every rule whose failure rate rises under statement (implicit-once to "
             "explicit-once) or under the checker (explicit-once to explicit-grader), per vendor, on the floors "
             "both cells share. n A, n B = graded plans for the rule; change in percentage points with a "
             "floor-resampling bootstrap interval; clear = the interval lies above zero.",
             table(["vendor", "intervention", "rule", "n A", "n B", "A %", "B %", "change", "clear"], rows))]
    trows, tres = [], []
    for v in VENDORS:
        for name, a, b in INTERVENTIONS:
            fs = C.shared(v, a, b)
            if not fs:
                continue
            for t in TIERS:
                xa = [C.by[(v, a, f)]["tp"][t] for f in fs]
                xb = [C.by[(v, b, f)]["tp"][t] for f in fs]
                d = boot_diff(xa, [1] * len(fs), xb, [1] * len(fs))
                d.update(vendor=v, intervention=name, tier=t, floors=len(fs))
                tres.append(d)
                trows.append([v, name, t, len(fs), fp(d["a"]), fp(d["b"]), fdiff(d)])
    tabs.append(("Tier pass rate change under each intervention (the code tier under statement is the tier-level "
                 "form of the induced failures above), paired on the floors both cells share; change in percentage "
                 "points, floor-resampling bootstrap interval.",
                 table(["vendor", "intervention", "tier", "floors", "A pass %", "B pass %", "change"], trows)))
    return dict(rules=res, tiers=tres), tabs


def counterfactual(C, lovo, pooled):
    res, rows = [], []
    for v in VENDORS:
        for label, T in (("leave-one-out tacit", {r for r in RULES if lovo[(v, r)] == "tacit"}),
                         ("pooled tacit", {r for r in RULES if pooled[r] == "tacit"})):
            fs = C.shared(v, "implicit-once", "explicit-once")
            lo_, hi_ = [], []
            for f in fs:
                r = C.by[(v, "implicit-once", f)]
                failed = {k for k, (s, _) in r["st"].items() if s == "fail"}
                skips = any(s == "skip" for s, _ in r["st"].values())
                only = r["parsed"] and failed and failed <= T
                lo_.append(int(r["tp"]["ALL"] or (only and not skips)))
                hi_.append(int(r["tp"]["ALL"] or only))
            obs = [int(C.by[(v, "implicit-once", f)]["tp"]["ALL"]) for f in fs]
            eo = [int(C.by[(v, "explicit-once", f)]["tp"]["ALL"]) for f in fs]
            one = [1] * len(fs)
            d = boot_diff(lo_, one, eo, one)
            d.update(vendor=v, tacit_set=label, tacit_rules=sorted(T, key=NUM.get), floors=len(fs),
                     io_observed=pct(sum(obs), len(fs)), cf_upper=pct(sum(hi_), len(fs)))
            res.append(d)
            rows.append([v, label, ", ".join(str(NUM[r]) for r in sorted(T, key=NUM.get)) or "-", len(fs),
                         fp(d["io_observed"]), fp(d["a"]), fp(d["cf_upper"]), fp(d["b"]), fdiff(d)])
    cap = ("Counterfactual: the implicit-once ALL pass rate if every failure of a tacit rule were removed and "
           "nothing else changed, beside the observed explicit-once rate on the same floors. A plan counts as a "
           "counterfactual pass when it passes ALL or when it parsed and every rule it fails is tacit and no rule "
           "was skipped; upper = also counting plans whose failures are all tacit but which skipped a rule on a "
           "failed precondition (outcome undetermined). Tacit set: the leave-one-vendor-out class (primary) or the "
           "pooled class (rule numbers listed). explicit-once minus counterfactual = the interaction cost (negative) "
           "or gain (positive) of stating the rules beyond fixing the tacit rules, floor-resampling bootstrap "
           "interval.")
    return res, [(cap, table(["vendor", "tacit set", "rules", "floors", "io observed %", "counterfactual %",
                              "upper %", "eo observed %", "eo minus counterfactual"], rows))]


def decomposition(C, pooled):
    tacit = {r for r in RULES if pooled[r] == "tacit"}
    res, rows = [], []
    for (v, c), rs in C.G:
        if c not in ("implicit-once", "implicit-tools"):
            continue
        fails = [r for r in rs if not r["tp"]["ALL"]]
        d = dict(vendor=v, cell=c, n=len(rs), fail_all=len(fails), parse_fail=0, only_tacit=0,
                 only_tacit_with_skips=0, other=0)
        for r in fails:
            if not r["parsed"]:
                d["parse_fail"] += 1
                continue
            failed = {k for k, (s, _) in r["st"].items() if s == "fail"}
            skips = any(s == "skip" for s, _ in r["st"].values())
            if failed and failed <= tacit:
                d["only_tacit_with_skips" if skips else "only_tacit"] += 1
            else:
                d["other"] += 1
        res.append(d)
        rows.append([v, c, d["n"], d["fail_all"], d["parse_fail"], d["only_tacit"], d["only_tacit_with_skips"],
                     d["other"]])
    cap = ("Decomposition of the implicit plans that fail ALL, against the pooled tacit rules ("
           + ", ".join(f"{NUM[r]} {r}" for r in RULES if r in tacit) + "). only tacit = every failed rule is "
           "tacit and no rule was skipped (the plan would pass ALL with the tacit rules met); only tacit, with "
           "skips = every failed rule is tacit but a rule was skipped on a failed precondition; other = at least "
           "one non-tacit rule fails. implicit-tools rows are added for reference.")
    return dict(tacit_rules=sorted(tacit, key=NUM.get), rows=res), [(cap, table(
        ["vendor", "cell", "n", "fail ALL", "parse fail", "only tacit", "only tacit, with skips", "other"], rows))]


PAIRS = [("implicit-once", "implicit-tools"), ("implicit-once", "explicit-once"),
         ("explicit-once", "explicit-grader")]


def paired(C):
    res, rows = [], []
    for v in VENDORS:
        for a, b in PAIRS:
            fs = C.shared(v, a, b)
            if not fs:
                continue
            for t in TIERS:
                A = [C.by[(v, a, f)]["tp"][t] for f in fs]
                B = [C.by[(v, b, f)]["tp"][t] for f in fs]
                only_a = sum(x and not y for x, y in zip(A, B))
                only_b = sum(y and not x for x, y in zip(A, B))
                d = boot_diff(A, [1] * len(fs), B, [1] * len(fs))
                d.update(vendor=v, a_cell=a, b_cell=b, tier=t, n=len(fs), pass_a=sum(A), pass_b=sum(B),
                         only_a=only_a, only_b=only_b, p=mcnemar(only_a, only_b))
                res.append(d)
                rows.append([v, f"{a} vs {b}", t, len(fs), sum(A), sum(B), only_a, only_b, fdiff(d), fpv(d["p"])])
    cap = ("Paired cell comparisons on the floors both cells of a vendor share. Each vendor ran each floor once "
           "per cell, and a block is a fixed set of 30 floors, so pairing on (floor, block) is pairing on floor. "
           "pass A, pass B = passes; A only, B only = discordant floors; change = B minus A pass rate (percentage "
           "points) with a floor-resampling bootstrap interval (primary); p = exact two-sided McNemar test on the "
           "discordant floors (secondary), not corrected for multiple comparisons.")
    return res, [(cap, table(["vendor", "A vs B", "tier", "floors", "pass A", "pass B", "A only", "B only",
                              "change B-A", "McNemar p"], rows))]


def built_section(C, all_fids):
    res, rows = [], []
    sets = [("all ledger floors", "-", sorted(all_fids))] + [(v, c, C.cell_floors[(v, c)]) for (v, c), _ in C.G]
    for v, c, fids in sets:
        fs = [f for f in fids if f in C.built]
        d = dict(vendor=v, cell=c, floors=len(fids), graded=len(fs),
                 **{t: rate_kn([C.built[f]["tp"][t] for f in fs]) for t in TIERS})
        res.append(d)
        rows.append([v, c, len(fs)] + [fmt_kn(d[t]) for t in TIERS])
    tabs = [("Built baseline: the built (MSD) plan of each floor, graded by the same freeze-13 grader through "
             "grade_built (the wall path), on all ledger floors and on each vendor and cell's own floor set. "
             "Entries as in the headline (bootstrap primary, Wilson W secondary)."
             + (f" Built plans that could not be graded, left out: {sorted(C.errors)}." if C.errors else
                " Every built plan was graded."),
             table(["floor set (vendor)", "cell", "floors", "code", "practice", "preference", "ALL"], rows))]
    pres, prow = [], []
    for (v, c), rs in C.G:
        rs = [r for r in rs if r["fid"] in C.built]
        for t in TIERS:
            M = [r["tp"][t] for r in rs]
            B = [C.built[r["fid"]]["tp"][t] for r in rs]
            om = sum(x and not y for x, y in zip(M, B))
            ob = sum(y and not x for x, y in zip(M, B))
            d = boot_diff(B, [1] * len(rs), M, [1] * len(rs))
            d.update(vendor=v, cell=c, tier=t, n=len(rs), model=sum(M), built=sum(B), model_only=om, built_only=ob,
                     p=mcnemar(om, ob))
            pres.append(d)
            prow.append([v, c, t, len(rs), sum(M), sum(B), om, ob, fdiff(d), fpv(d["p"])])
    tabs.append(("Model against built on the same floors (each run paired with the built plan of its floor). "
                 "model only, built only = discordant floors; change = model minus built pass rate (percentage "
                 "points), floor-resampling bootstrap interval; p = exact two-sided McNemar.",
                 table(["vendor", "cell", "tier", "floors", "model pass", "built pass", "model only", "built only",
                        "model minus built", "McNemar p"], prow)))
    return {"sets": res, "paired": pres}, tabs


MRULES = [("wall thickness", 0.045, "m"), ("programme", 1.0, "pct points"), ("corridor share", 0.0087, "share"),
          ("hallway end", 0.431, "m"), ("kitchen area", 0.32, "m2"), ("bath width", 0.126, "m"),
          ("room proportion", 0.037, "ratio"), ("tiling", 0.005, "coverage")]


def _near(r, rule, band):
    """(near, passing) of one plan for one numeric rule."""
    if r is None or rule not in r["m"] or r["st"].get(rule, ("",))[0] != "pass":
        return (0, 0)
    return (int(0 <= r["m"][rule] <= band), 1)


def margin_section(C):
    groups = [(f"{v[:2]}-{AB[c]}", (v, c), rs) for (v, c), rs in C.G]
    res, rows, drows, neg = {}, [], [], []
    for name, key, rs in groups + [("built", None, list(C.built.values()))]:
        row = [name]
        for rule, band, _ in MRULES:
            xs = [r["m"][rule] for r in rs if rule in r["m"] and r["st"].get(rule, ("",))[0] == "pass"]
            near = sum(0 <= x <= band for x in xs)
            q = np.percentile(xs, [10, 50, 90]) if xs else [None] * 3
            d = dict(n=len(xs), near=near, near_pct=pct(near, len(xs)),
                     median=round(st.median(xs), 4) if xs else None,
                     p10=round(float(q[0]), 4) if xs else None, p90=round(float(q[2]), 4) if xs else None,
                     below_zero=sum(x < 0 for x in xs))
            res[f"{name}|{rule}"] = d
            row.append(f"{fp(d['near_pct'], 0)} / {fp(d['median'], 3)} ({d['n']})")
            if d["below_zero"]:
                neg.append(f"{name} {rule} {d['below_zero']}")
        rows.append(row)
        if key is None:
            continue
        drow = [name]
        for rule, band, _ in MRULES:
            fs = sorted(r["fid"] for r in rs if r["fid"] in C.built)
            m = [_near(C.by[(*key, f)], rule, band) for f in fs]
            b = [_near(C.built[f], rule, band) for f in fs]
            d = boot_diff([x[0] for x in b], [x[1] for x in b], [x[0] for x in m], [x[1] for x in m])
            res[f"{name}|{rule}|minus_built"] = d
            drow.append(fdiff(d))
        drows.append(drow)
    built_ref = [[rule, res[f"built|{rule}"]["n"], fp(res[f"built|{rule}"]["p10"], 3),
                  fp(res[f"built|{rule}"]["median"], 3), fp(res[f"built|{rule}"]["p90"], 3),
                  fp(res[f"built|{rule}"]["near_pct"], 0)] for rule, _, _ in MRULES]
    cap = ("Threshold margins of the eight numeric rules, in the plans that pass the rule. Margin = distance of "
           "the binding (worst) unit or wall from the line, positive inside: wall thickness 0.45 m less the "
           "thickest wall; programme 10 less the largest absolute net-area deviation (per cent); corridor share "
           "0.087 less the public corridor share of plate_area; hallway end 4.31 m less the longest hallway end; "
           "kitchen area smallest kitchen less 3.2 m2; bath width narrowest bathroom less 1.26 m; room proportion "
           "smallest bedroom or living-room ratio less 0.37; tiling coverage less 0.95. Entry: near % / median "
           "margin (n passing plans); near = margin within one tenth of the threshold (agent judgment: one "
           "relative band across units; tiling's band is one tenth of its 0.05 slack): "
           + ", ".join(f"{r} {b} {u}" for r, b, u in MRULES) + ". "
           + ("Passing plans with a negative computed margin: " + "; ".join(neg) + "." if neg else
              "No passing plan has a negative computed margin."))
    tabs = [(cap, table(["group"] + [r for r, _, _ in MRULES], rows)),
            ("Built reference for the margins: the built plans' margin distribution over all ledger floors (plans "
             "passing the rule): 10th, 50th and 90th percentile and the near share, in the units of the margin "
             "table.", table(["rule", "n", "p10", "median", "p90", "near %"], built_ref)),
            ("Pile-up against built: near share of the model's passing plans minus near share of the built plans "
             "passing the same rule on the same floors (percentage points), floor-resampling bootstrap interval. "
             "Positive = the model sits closer to the line than built practice does.",
             table(["group"] + [r for r, _, _ in MRULES], drows))]
    return res, tabs


def grader_loop(C):
    res, rows = [], []
    for (v, c), rs in C.G:
        if c != "explicit-grader":
            continue
        calls, first, last, hist, derivable = [], 0, 0, Counter(), 0
        for r in rs:
            p = MAIN / r["led"]["record"].replace("\\", "/") / "grader_calls.jsonl"
            if not p.is_file():
                continue
            derivable += 1
            cs = []
            for line in p.read_text(encoding="utf-8").splitlines():
                try:
                    cs.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
            calls.append(len(cs))
            hist[len(cs)] += 1
            ok = [all(x.get(k) == "PASS" for k in ("verdict", "practice_verdict", "preference_verdict")) for x in cs]
            first += bool(ok and ok[0])
            last += bool(ok and ok[-1])
        d = dict(vendor=v, n=len(rs), with_call_log=derivable, mean_calls=round(st.mean(calls), 2) if calls else None,
                 median_calls=st.median(calls) if calls else None, max_calls=max(calls) if calls else None,
                 hist={str(k): hist[k] for k in sorted(hist)}, all_pass_first_call=first, all_pass_last_call=last,
                 all_pass_final=sum(r["tp"]["ALL"] for r in rs))
        res.append(d)
        rows.append([v, d["n"], derivable, d["mean_calls"], d["median_calls"], d["max_calls"],
                     ", ".join(f"{k}:{n}" for k, n in d["hist"].items()), first, last, d["all_pass_final"]])
    cap = ("Grader loop in the explicit-grader cells. Calls per run from the run folder's grader_calls.jsonl (one "
           "line per call to the grader tool, with the three verdicts of the plan submitted at that call); "
           "distribution as calls:runs. ALL at first call = the first call's plan passes all three tiers; ALL at "
           "last call = the last call's plan does; ALL final = the graded answer file (the headline record), which "
           "can differ from the last call's plan if the agent edited after it.")
    return res, [(cap, table(["vendor", "runs", "with call log", "mean calls", "median", "max", "distribution",
                              "ALL at first call", "ALL at last call", "ALL final"], rows))]


def retest(C):
    note = ("Test-retest is not measurable on these ledgers: each vendor ran each floor once per cell (seed 1), and "
            "the blocks are disjoint sets of 30 floors in manifest order, so no floor has two runs of one vendor "
            "in one cell. In its place: agreement across vendors on the same floor, and a split of the ALL "
            "outcome's variance into block, floor-within-block, vendor and residual parts.")
    res, rows = [], []
    for c in CELLS:
        fs = sorted(set.intersection(*[set(C.cell_floors.get((v, c), [])) for v in VENDORS]))
        if not fs:
            continue
        Y = np.array([[int(C.by[(v, c, f)]["tp"]["ALL"]) for v in VENDORS] for f in fs], float)
        m = Y.mean()
        sst = ((Y - m) ** 2).sum()
        ssv = len(fs) * ((Y.mean(0) - m) ** 2).sum()
        fm = Y.mean(1)
        ssf = len(VENDORS) * ((fm - m) ** 2).sum()
        blocks = np.array([C.block_of[f] for f in fs])
        bm = {b: fm[blocks == b].mean() for b in set(blocks.tolist())}
        ssb = len(VENDORS) * sum((bm[b] - m) ** 2 for b in blocks.tolist())
        ssr = sst - ssv - ssf
        agree = int(((Y.sum(1) == 0) | (Y.sum(1) == len(VENDORS))).sum())
        sh = (lambda x: round(100 * x / sst, 1) if sst else None)  # noqa: E731
        d = dict(cell=c, floors=len(fs), blocks=sorted(bm), all_vendors_agree=agree,
                 agree_pct=pct(agree, len(fs)), all_pass=int((Y.sum(1) == len(VENDORS)).sum()),
                 ss_total=round(float(sst), 3), block_pct=sh(ssb), floor_within_block_pct=sh(ssf - ssb),
                 vendor_pct=sh(ssv), residual_pct=sh(ssr))
        res.append(d)
        rows.append([c, len(fs), len(bm), f"{agree} ({fp(d['agree_pct'])}%)", d["all_pass"], fp(d["block_pct"]),
                     fp(d["floor_within_block_pct"]), fp(d["vendor_pct"]), fp(d["residual_pct"])])
    cap = (note + " Floors = floors every vendor ran in the cell ("
           "explicit-grader keeps the 30 floors all three ran). agree = floors on which all three vendors reach "
           "the same ALL verdict (all fail or all pass). Variance split of the 0/1 ALL outcome over the floor by "
           "vendor table (two-way, one observation per cell): shares of the total sum of squares; the residual is "
           "the floor by vendor interaction.")
    return dict(note=note, rows=res), [(cap, table(["cell", "floors", "blocks", "all vendors agree",
                                                   "all pass", "block %", "floor within block %", "vendor %",
                                                   "residual %"], rows))]


def in_tokens(u):
    u = u or {}
    if "cache_creation_input_tokens" in u:  # Claude reports uncached, cache-write and cache-read apart
        return sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return u.get("input_tokens") or 0  # Codex and Qwen count cached input inside input_tokens


def cost(C):
    res, rows = [], []
    for (v, c), rs in C.G:
        w = [r["led"].get("wall_s") or 0 for r in rs]
        o = [(r["led"].get("usage") or {}).get("output_tokens") or 0 for r in rs]
        i = [in_tokens(r["led"].get("usage")) for r in rs]
        k = sum(r["tp"]["ALL"] for r in rs)
        d = dict(vendor=v, cell=c, n=len(rs), all_pass=k,
                 wall_median_s=round(st.median(w), 1), wall_mean_s=round(st.mean(w), 1),
                 out_median=round(st.median(o)), out_mean=round(st.mean(o)),
                 in_median=round(st.median(i)), in_mean=round(st.mean(i)),
                 wall_h_per_all=round(sum(w) / 3600 / k, 2) if k else None,
                 out_per_all=round(sum(o) / k) if k else None, in_per_all=round(sum(i) / k) if k else None)
        res.append(d)
        rows.append([v, c, len(rs), round(d["wall_median_s"] / 60, 1), round(d["wall_mean_s"] / 60, 1),
                     f"{d['out_median'] / 1e3:.0f}", f"{d['out_mean'] / 1e3:.0f}", f"{d['in_median'] / 1e3:.0f}",
                     f"{d['in_mean'] / 1e3:.0f}", k, fp(d["wall_h_per_all"], 2),
                     "-" if k == 0 else f"{d['out_per_all'] / 1e3:.0f}",
                     "-" if k == 0 else f"{d['in_per_all'] / 1e3:.0f}"])
    cap = ("Appendix. Cost per run over every ledger row (timeouts and parse failures included). Wall time in "
           "minutes; tokens in thousands as each CLI reports them: output tokens include reasoning or thinking "
           "tokens; input tokens are all prompt tokens processed, cached or not (Claude: input + cache creation + "
           "cache read; Codex and Qwen: input_tokens, which already counts cached input). Per ALL pass = the "
           "cell's sum divided by its ALL passes (wall time in hours).")
    return res, [(cap, table(["vendor", "cell", "n", "wall med min", "wall mean min", "out med k", "out mean k",
                              "in med k", "in mean k", "ALL", "wall h / ALL", "out k / ALL", "in k / ALL"], rows))]


def difficulty(C, all_fids):
    inst = C.inst
    imp = defaultdict(list)
    for r in C.runs:
        if r["cell"] in ("implicit-once", "implicit-tools"):
            imp[r["fid"]].append(r)
    fids = sorted(imp)
    share = [sum(r["tp"]["ALL"] for r in imp[f]) / len(imp[f]) for f in fids]
    rho_u = spearmanr(share, [inst[f]["units"] for f in fids])
    rho_a = spearmanr(share, [inst[f]["plate_area"] for f in fids])
    bf = [f for f in fids if f in C.built]
    rho_b = spearmanr([share[fids.index(f)] for f in bf], [int(C.built[f]["tp"]["ALL"]) for f in bf])
    none = [f for f in fids if not any(r["tp"]["ALL"] for r in imp[f])]
    every = [f for f in fids if all(r["tp"]["ALL"] for r in imp[f])]
    each_vendor = [f for f in fids if all(any(r["tp"]["ALL"] for r in imp[f] if r["vendor"] == v)
                                          for v in VENDORS if any(r["vendor"] == v for r in imp[f]))]

    def desc(fs):
        if not fs:
            return dict(n=0)
        return dict(n=len(fs), units_median=st.median(inst[f]["units"] for f in fs),
                    area_median=round(st.median(inst[f]["plate_area"] for f in fs), 1),
                    built_all_pass=sum(C.built[f]["tp"]["ALL"] for f in fs if f in C.built), floors=fs)
    sp = lambda x: dict(rho=round(float(x.statistic), 3), p=round(float(x.pvalue), 6))  # noqa: E731
    res = dict(floors=len(fids), runs_per_floor=dict(Counter(len(imp[f]) for f in fids)),
               spearman_units=sp(rho_u), spearman_area=sp(rho_a), spearman_built_all=sp(rho_b),
               no_pass=desc(none), every_run_passes=desc(every), each_vendor_passes=desc(each_vendor),
               all_floors=desc(fids))
    rows = [[k, d["n"], d.get("units_median", "-"), d.get("area_median", "-"), d.get("built_all_pass", "-")]
            for k, d in (("all floors", res["all_floors"]), ("no implicit run passes ALL", res["no_pass"]),
                         ("each vendor passes ALL in some implicit run", res["each_vendor_passes"]),
                         ("every implicit run passes ALL", res["every_run_passes"]))]
    cap = ("Appendix. Floor difficulty. Per floor, the ALL-pass share over its implicit runs (implicit-once and "
           f"implicit-tools, every vendor; runs per floor: floors {dict(sorted(res['runs_per_floor'].items()))}). "
           f"Spearman of that share with the unit count: rho {res['spearman_units']['rho']} (p "
           f"{fpv(res['spearman_units']['p'])}); with plate area: rho {res['spearman_area']['rho']} (p "
           f"{fpv(res['spearman_area']['p'])}); with the built plan's ALL pass (0 or 1): rho "
           f"{res['spearman_built_all']['rho']} (p {fpv(res['spearman_built_all']['p'])}); n = {len(fids)} floors "
           f"({len(bf)} with a graded built plan). Groups below with median units, median plate area (m2) and how "
           f"many of their built plans pass ALL. Floors with no passing implicit run: "
           f"{res['no_pass'].get('floors', [])}. Floors where every implicit run passes: "
           f"{res['every_run_passes'].get('floors', [])}.")
    return res, [(cap, table(["floors", "n", "units median", "plate area median", "built ALL pass"], rows))]


# ------------------------------------------------------------------ main
SANITY = {("claude", "implicit-once"): 16, ("claude", "implicit-tools"): 17, ("claude", "explicit-once"): 68,
          ("claude", "explicit-grader"): 30, ("codex", "implicit-once"): 4, ("codex", "implicit-tools"): 18,
          ("codex", "explicit-once"): 52, ("codex", "explicit-grader"): 30}


def consistency(runs, built):
    """Tier verdict FAIL exactly when a rule of that tier fails, on parsed plans."""
    bad = Counter()
    for r in [*runs, *built.values()]:
        if r["st"].get("parse", ("",))[0] != "pass":
            continue
        for t in ("code", "practice", "preference"):
            anyfail = any(s == "fail" for k, (s, _) in r["st"].items() if TIER_OF.get(k) == t)
            if anyfail == r["tp"][t]:
                bad[t] += 1
    return dict(bad)


def main():
    manifest = json.loads((INSTANCES / "manifest.json").read_text(encoding="utf-8"))
    block_of = {r["floor_id"]: i // 30 + 1 for i, r in enumerate(manifest["order"])}  # cells.BLOCK_SIZE 30
    rows = list(ledger_rows())
    all_fids = {int(r["floor_id"]) for r in rows}
    ensure_built(all_fids)
    inst = {f: json.loads((INSTANCES / f"{f}_given.json").read_text(encoding="utf-8")) for f in sorted(all_fids)}
    runs = load(block_of)
    built, errors = load_built(all_fids)
    C = Ctx(runs, built, errors, inst, block_of)
    out = {"inputs": {d: sum(1 for _ in (RUNS / d / "ledger.jsonl").open(encoding="utf-8")) for _, d in LEDGERS},
           "runs_per_cell": {f"{v}|{c}": len(rs) for (v, c), rs in C.G}}
    sanity = {f"{v}|{c}": [sum(r["tp"]["ALL"] for r in rs), SANITY.get((v, c))] for (v, c), rs in C.G
              if (v, c) in SANITY}
    out["sanity_all_pass_vs_expected"] = sanity
    out["tier_rule_inconsistencies"] = consistency(runs, built)
    sections = []
    out["headline"], t = headline(C); sections.append(("1. Headline", t))
    rate, rtabs = rule_rates(C)
    out["rule_rates"] = {f"{k[0]}|{k[1]}": v for k, v in rate.items()}
    out["classes"], lovo, pooled, t = classes(C, rate); sections.append(("2. Rule classes: rule or model?", t))
    out["class_by_intervention"], t = class_by_intervention(C, lovo)
    sections.append(("3. Which intervention fixes which class", t))
    out["induced"], t = induced(C); sections.append(("4. Induced failures", t))
    out["counterfactual"], t = counterfactual(C, lovo, pooled)
    out["decomposition"], t2 = decomposition(C, pooled)
    sections.append(("5. Counterfactual and decomposition", t + t2))
    out["paired"], t = paired(C); sections.append(("6. Paired cell comparisons", t))
    out["built"], t = built_section(C, all_fids); sections.append(("7. Built baseline", t))
    sections.append(("8. Per-rule failure rates", rtabs))
    out["margins"], t = margin_section(C); sections.append(("9. Threshold margins", t))
    out["grader_loop"], t = grader_loop(C); sections.append(("10. Grader loop", t))
    out["retest"], t = retest(C); sections.append(("11. Retest and variance", t))
    out["cost"], t = cost(C); sections.append(("A1. Appendix: cost", t))
    out["difficulty"], t = difficulty(C, all_fids); sections.append(("A2. Appendix: floor difficulty", t))
    qn = {c: len(rs) for (v, c), rs in C.G if v == "qwen"}
    mism = {k: v for k, v in sanity.items() if v[0] != v[1]}
    head = ("# Freeze-13 postmortem: core numbers\n\n"
            "Generated by core.py in this folder (`python -E papers/paper2/f13/core.py`); do not edit by hand. "
            "Sources: the f13 run ledgers and freeze-13 grade records in the main checkout's "
            "benchmark/harness/runs/, the manifest and instances in benchmark/instances/rerun150 and the built "
            "plans graded by benchmark/grade.py grade_built. Rules are numbered as in benchmark/prompt_rules.md "
            "(1 to 13 code, 14 to 24 practice, 25 to 31 preference). Sections are ordered by how much they bear "
            "on the argument that the gap is knowledge, not skill; the appendix sections come last.\n\n"
            "Statistical unit: the floor. Every vendor ran each floor at most once per cell (seed 1); blocks are "
            "disjoint sets of 30 floors. Intervals are floor-resampling bootstrap 95 per cent intervals "
            f"({NBOOT} draws, seed {SEED}), resampling the floors of a comparison together, so paired comparisons "
            "keep their pairing; Wilson intervals are given beside single rates as a secondary column.\n\n"
            f"Rule class criterion (agent judgment, applied to each vendor separately on its own per-rule failure "
            f"rates, per cent): residue = explicit-once >= {T_RESID_EO}; otherwise tacit = implicit-once >= "
            f"{T_TACIT_IO} and explicit-once <= {T_TACIT_EO}; otherwise skill = implicit-once <= {T_SKILL} and "
            f"implicit-tools <= {T_SKILL}; otherwise other; a rate on fewer than {MIN_N} graded plans leaves the "
            "rule unclassed for that vendor. A vendor's interventions are tested on the classes the two other "
            "vendors agree on.\n\n"
            f"Every batch is complete; Qwen runs per cell {qn}. Sanity check against the known ALL-pass "
            "counts of Claude and Codex: " + ("all match." if not mism else f"MISMATCH {mism}.")
            + " Tier verdicts that disagree with their rule statuses on parsed plans: "
            + (str(out["tier_rule_inconsistencies"]) if out["tier_rule_inconsistencies"] else "none") + ".\n")
    body, n = [], 0
    for title, tabs in sections:
        body.append(f"## {title}")
        for cap, tab in tabs:
            n += 1
            body.append(f"Table {n}. {cap}\n\n{tab}")
    (HERE / "core.md").write_text(head + "\n" + "\n\n".join(body) + "\n", encoding="utf-8", newline="\n")
    (HERE / "core.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=str) + "\n",
                                    encoding="utf-8", newline="\n")
    print(head)


if __name__ == "__main__":
    main()
