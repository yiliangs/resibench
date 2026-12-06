"""Core numbers for paper 2 (the folder keeps its freeze-16 name): every number the paper may cite from the
freeze-16 records and the freeze-17 batch with the rules unstated (the result of record for those two
conditions since 2026-12-03), with every verdict, statement status, unit row and plan validity read from the
freeze-18 grades of every stored plan (F18; verdicts by clause, author decisions of 2026-12-03).

Reads only committed files of the repository: the records under records/benchmark-studies/ named
below, the instance manifest benchmark/instances/rerun150/manifest.json and the corrections and score
records. The record of the batch with the rules stated (STATED) may be absent; every table that needs
its cells then carries a row "not yet recorded" and the script still exits with 0. When the folder
appears, a rerun fills those tables with no code change. Writes core.md and core.json next to itself;
single process; the bootstrap has a fixed seed, so two runs over the same files write identical files.

Run from the repository root:
    python -E -B papers/paper2/f16/core.py
"""
import gzip, json, math, os, statistics as st, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "benchmark"))
import tables as TB  # noqa: E402  (tables.all_three, the clause function of clause:V2-ALL-THREE)

REC = ROOT / "records/benchmark-studies"
# The rules-unstated conditions of record: the freeze-17 batch (author decision, 2026-12-03); its
# ledgers in F17 give the run facts (time-out, plan found, time, tokens, grader calls).
F17 = REC / "freeze17-batch-2026-12-03"
# Every stored plan graded under freeze 18 (clause:V2-VERDICT-LAW, clause:V2-VERDICT-PRACTICE,
# clause:V2-VERDICT-ARCHITECTS, clause:V2-ALL-THREE): the one source of every verdict, statement status, unit
# row and plan validity below (sets built, batch, stated, round1, earlier). The ledgers give run facts only.
F18 = REC / "freeze18-regrade-2026-12-03"
# The earlier request (the rules-unstated runs of freezes 12 and 13, regraded under freeze 16): read only
# where an input exists for those plans alone (round 1 pairing, the first rule set's verdicts, the unit score).
A = REC / "rules-unstated-regrade-freeze16-2026-11-30"
B = REC / "built-plans-per-statement-freeze16-2026-12-01"
C = REC / "architect-score-corrections-2026-12-01"
D = REC / "architect-score-blind-test-2026-12-01"
G = REC / "architect-score-graded-definition-2026-11-30"
R26 = REC / "blind-unit-review-results-2026-11-26-tables.json"
# F16_STATED_RECORD points the loader at a test copy of that record's layout; unset in every real run.
STATED = Path(os.environ.get("F16_STATED_RECORD") or REC / "rules-stated-batch-freeze16-final-2026-12-01")
INSTANCES = ROOT / "benchmark/instances/rerun150"

VENDORS = ["claude", "codex", "qwen"]
CELLS = ["implicit-once", "implicit-tools", "explicit-once", "explicit-grader"]
AB = {"implicit-once": "io", "implicit-tools": "it", "explicit-once": "eo", "explicit-grader": "eg"}
# Runs per cell when a cell is complete: the block caps of benchmark/harness/cells.py (3, 3, 1 blocks of 30)
# for the stated cells and implicit-once; implicit-tools ran blocks 1 to 3 in the freeze-17 batch (the first author's
# decision, 2026-12-02, clause:C-BLOCK-CAP). The earlier request's implicit-tools cell ran the freeze-16 cap of 5 blocks.
EXPECTED = {"implicit-once": 90, "implicit-tools": 90, "explicit-once": 90, "explicit-grader": 30}
EXPECTED_EARLIER = {"implicit-once": 90, "implicit-tools": 150}
UNSTATED_CELLS = ("implicit-once", "implicit-tools")
EARLIER = "rules unstated, earlier request"
F17_TAGS = ["freeze17-claude", "freeze17-codex", "freeze17-qwen"]
STATED_CELLS = ("explicit-once", "explicit-grader")
VERDICTS = [("law", "verdict", 1), ("practice", "practice_verdict", 2), ("standards", "preference_verdict", 3),
            ("architects", "architect_verdict", 4)]
TIERS = [v[0] for v in VERDICTS] + ["all four"]
# Section 18: the three verdicts other than the published standards (tier 3) passing together.
TRIO_OF = ("law", "practice", "architects")
TRIO = "all three"
TRIO_COLS = TRIO_OF + (TRIO, "all four")
UNSTATED_TAGS = ["rerun-claude-f13", "rerun-codex-f13", "rerun-codex-once-f13", "rerun-qwen-f13"]
STATED_TAGS = ["rerun-claude-f16", "rerun-codex-f16", "rerun-qwen-f16"]
NBOOT, SEED = 2000, 20261201  # agent judgment: 2000 draws as in f13/core.py; the seed is the build date
ACCEPT = 7  # author decision, 2026-11-26: a unit rating of 7 to 10 is a clear accept
NOT_YET = "not yet recorded"
PAIRS = [("stating", "implicit-once", "explicit-once"), ("tools", "implicit-once", "implicit-tools"),
         ("grader", "explicit-once", "explicit-grader")]


# ------------------------------------------------------------------ reading
def rd(p):
    p = Path(p)
    if not p.is_file():
        return None
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def rel(p):
    p = Path(p)
    return p.relative_to(ROOT).as_posix() if p.is_relative_to(ROOT) else "F16_STATED_RECORD test copy"


def sref(f=""):
    """A file of the rules-stated batch record; named without a path while the record is absent."""
    if STATED.is_dir():
        return f"{rel(STATED)}/{f}" if f else rel(STATED)
    return f"the rules-stated batch record {STATED.name}, {NOT_YET}"


def passes(s):
    return isinstance(s, str) and s.startswith("PASS")


def first_fail(s):
    if s is None:
        return "no grade"
    return s.replace("FAIL at ", "")


# ------------------------------------------------------------------ statistics (as f13/core.py)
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


def draws(n):
    """Floor resampling indices: NBOOT draws of n floors with replacement, fixed seed."""
    if n not in _IDX:
        _IDX[n] = np.random.default_rng(SEED).integers(0, n, (NBOOT, n))
    return _IDX[n]


def _ci(x):
    x = x[np.isfinite(x)]
    if not len(x):
        return (None, None)
    lo, hi = np.percentile(x, [2.5, 97.5])
    return (round(100 * float(lo), 1) + 0.0, round(100 * float(hi), 1) + 0.0)


def boot_diff(xa, xb):
    """B minus A over the same floors (0/1 each), floors resampled together, percentage points."""
    a, b = np.asarray(xa, float), np.asarray(xb, float)
    idx = draws(len(a))
    lo, hi = _ci(b[idx].mean(1) - a[idx].mean(1))
    return dict(a=round(100 * a.mean(), 1), b=round(100 * b.mean(), 1), d=round(100 * (b.mean() - a.mean()), 1) + 0.0,
                lo=lo, hi=hi)


def pct(k, n, d=1):
    return round(100 * k / n, d) if n else None


def rate_kn(xs):
    k, n = int(sum(xs)), len(xs)
    if not n:
        return dict(k=0, n=0, pct=None, lo=None, hi=None, wlo=None, whi=None)
    lo, hi = _ci(np.asarray(xs, float)[draws(n)].mean(1))
    w = wilson(k, n)
    return dict(k=k, n=n, pct=pct(k, n), lo=lo, hi=hi, wlo=w[0], whi=w[1])


def fp(x, d=1):
    return "-" if x is None else f"{x:.{d}f}"


def fmt_kn(x):
    if not x["n"]:
        return "-"
    return f"{x['k']}/{x['n']} {x['pct']:.1f} [{x['lo']:.1f}, {x['hi']:.1f}] W[{x['wlo']:.1f}, {x['whi']:.1f}]"


def fdiff(x):
    return "-" if x.get("d") is None else f"{x['d']:+.1f} [{x['lo']:.1f}, {x['hi']:.1f}]"


def fpv(p):
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def q(xs, p):
    return float(np.percentile(np.asarray(xs, float), p)) if xs else None


# ------------------------------------------------------------------ loading
def grades18(name):
    """The freeze-18 grade rows of one set of the regrade record, by (column, floor)."""
    return {(g["column"], g["floor"]): g for g in rd(F18 / f"grades-{name}.jsonl.gz")}


def parsed(g):
    """A freeze-18 grade row of a plan that converted: the plan is valid unless its run timed out."""
    return g is not None and g.get("format_error") is None and g.get("statements") is not None


def statuses(g):
    return {s["id"]: s for s in g["statements"]} if parsed(g) else {}


def tier_pass(g, timed_out):
    """The verdicts of a freeze-18 grade row; as benchmark/harness/bench.py counts it, a run stopped at the time
    limit or without a converted plan passes no verdict. All three is tables.all_three (clause:V2-ALL-THREE)."""
    ok = (not timed_out) and parsed(g)
    t = {name: ok and passes(g.get(key)) for name, key, _ in VERDICTS}
    t["all four"] = all(t.values())
    t[TRIO] = ok and TB.all_three(g)
    assert t[TRIO] == all(t[n] for n in TRIO_OF), g and (g["column"], g["floor"])
    return t


# The strict reading: the plan breaks no rule of a source (status fail or skip on no statement of type rule of
# its tiers; the two door-width rules, of level reported, count here). It measures how fully a plan meets a
# stated list (Table F22, Section 5.3); it is not a verdict and enters none.
STRICT = {"every law rule": (1,), "every practice rule": (2,), "every architects' rule": (4,),
          "every rule of the three sources": (1, 2, 4)}


def strict(st_, timed_out):
    ok = (not timed_out) and bool(st_)
    return {name: ok and not any(s["status"] in ("fail", "skip") for s in st_.values()
                                 if s["type"] == "rule" and s["tier"] in tiers)
            for name, tiers in STRICT.items()}


def units18(rows, name):
    """The unit rows of freeze-18 grade rows in the layout of the stored corrected unit rows (column, agent,
    floor, unit_index, score, score_uncapped, disqualified, cuts as family and kind, missing from the
    programme cuts); a unit the score could not measure gives a row with its error. A plan of a run that timed out
    (graded on the text it left, as regrade.py grades it) is no valid plan and adds no unit row."""
    out = []
    for g in rows:
        if g.get("timed_out"):
            continue
        for u in g.get("unit_scores") or []:
            base = dict(column=g["column"], agent=g["agent"], floor=g["floor"], unit_index=u["unit"], set=name)
            if "error" in u:
                out.append(dict(base, error=u["error"]))
                continue
            cuts = [dict(k, family=k["id"].split(".", 1)[0], kind=k["id"].split(".", 1)[1]) for k in u["cuts"]]
            miss = [k["id"].split("missing_", 1)[1] for k in u["cuts"] if k["id"].startswith("programme.missing_")]
            out.append(dict(base, score=u["score"], score_uncapped=u["score_uncapped"],
                            disqualified=u["disqualified"], cuts=cuts, **({"missing": miss} if miss else {})))
    return out


class Data:
    def __init__(self):
        man = json.loads((INSTANCES / "manifest.json").read_text(encoding="utf-8"))
        # benchmark/harness/bench.py blocks(): the manifest order cut into blocks of 30 (cells.BLOCK_SIZE)
        self.order = [r["floor_id"] for r in man["order"]]
        self.block = {f: i // 30 + 1 for i, f in enumerate(self.order)}
        self.inst = {r["floor_id"]: r for r in man["instances"]}
        self.F150 = sorted(self.order)
        self.F90 = sorted(f for f in self.order if self.block[f] <= 3)
        self.F30 = sorted(f for f in self.order if self.block[f] == 1)
        self.stated_present = STATED.is_dir()
        self.dups, self.dupsE = Counter(), Counter()
        self.runs = []
        self.g18 = {name: grades18(name) for name in ("built", "batch", "stated", "round1", "earlier")}
        for tag in F17_TAGS:
            self.runs += self._ledger(F17 / f"ledger-{tag}.jsonl", tag, self.g18["batch"], self.dups)
        if self.stated_present:
            for tag in STATED_TAGS:
                p = STATED / f"ledger-{tag}.jsonl"
                if p.is_file():
                    self.runs += self._ledger(p, tag, self.g18["stated"], self.dups)
        self.G, self.by = self._group(self.runs, CELLS)
        # The earlier request: the same loader over its ledgers, kept apart from the runs of record.
        self.runsE = []
        for tag in UNSTATED_TAGS:
            self.runsE += self._ledger(A / f"ledger-{tag}.jsonl", tag, self.g18["earlier"], self.dupsE)
        self.E, self.byE = self._group(self.runsE, UNSTATED_CELLS)
        self.built = {}
        for g_ in self.g18["built"].values():
            st_ = statuses(g_)
            self.built[g_["floor"]] = dict(fid=g_["floor"], col="built", grade=g_, vd=g_, st=st_,
                                           tp=tier_pass(g_, False), strict=strict(st_, False), valid=True)
        b0 = self.built[min(self.built)]
        self.meta = [(s["id"], s["tier"], s["type"]) for s in b0["grade"]["statements"]]
        # unit rows of the architects' unit score per set, freeze 18 (equal to the stored corrected rows wherever
        # both exist: check B of the regrade record)
        # (the stated set only for the runs the loaded ledgers hold, as a test copy of that record holds fewer)
        loaded = {(r["col"], r["fid"]) for r in self.runs if r["cell"] in STATED_CELLS}
        self.units = {name: units18([g for k, g in self.g18[name].items() if name != "stated" or k in loaded], name)
                      for name in self.g18}

    @staticmethod
    def _group(runs, cells):
        g = defaultdict(list)
        for r in runs:
            g[(r["vendor"], r["cell"])].append(r)
        G = {k: sorted(g.get(k, []), key=lambda r: r["fid"]) for k in ((v, c) for v in VENDORS for c in cells)}
        return G, {(r["vendor"], r["cell"], r["fid"]): r for r in runs}

    def _ledger(self, path, tag, grades, dups):
        seen, out = set(), []
        for r in rd(path):
            if r["cell"] not in CELLS:
                continue
            k = (r["vendor"], r["cell"], int(r["floor_id"]))
            if k in seen:  # one run per floor and cell; a repeated row is counted and left out
                dups[f"{tag}|{r['cell']}"] += 1
                continue
            seen.add(k)
            col, fid, to = f"{tag}|{r['cell']}", int(r["floor_id"]), bool(r.get("timed_out"))
            g = grades.get((col, fid))
            valid = (not to) and parsed(g)
            kind = None if valid else ("time-out" if to else "no plan" if not r.get("output_found") else "parse")
            st_ = statuses(g) if valid else {}
            # vd: where a verdict's first failure is read; the ledger's own for a run with no freeze-18 grade
            out.append(dict(vendor=r["vendor"], cell=r["cell"], fid=fid, col=col, tag=tag, led=r,
                            timed_out=to, valid=valid, invalid=kind, block=self.block[fid],
                            grade=g if valid else None, vd=g if g is not None else r, st=st_,
                            tp=tier_pass(g, to), strict=strict(st_, to)))
        return out

    def label(self, v, c):
        n = len(self.G[(v, c)])
        if not n:
            return NOT_YET
        return "" if n >= EXPECTED[c] else f"provisional, {n} of {EXPECTED[c]}"

    def labelE(self, v, c):
        """label() for a cell of the earlier request."""
        n = len(self.E[(v, c)])
        if not n:
            return NOT_YET
        return "" if n >= EXPECTED_EARLIER[c] else f"provisional, {n} of {EXPECTED_EARLIER[c]}"

    def mark(self, v, c):
        lab = self.label(v, c)
        return c if not lab else f"{c} ({lab})"


# ------------------------------------------------------------------ 1. runs
def s_runs(X):
    res, rows = [], []
    for (v, c), rs in X.G.items():
        if not rs:
            res.append(dict(vendor=v, cell=c, status=NOT_YET))
            rows.append([v, c, NOT_YET, "", "", "", "", "", ""])
            continue
        k = Counter(r["invalid"] for r in rs if r["invalid"])
        d = dict(vendor=v, cell=c, runs=len(rs), expected=EXPECTED[c], valid=sum(r["valid"] for r in rs),
                 time_out=k["time-out"], no_plan=k["no plan"], parse=k["parse"],
                 blocks=sorted({r["block"] for r in rs}), status=X.label(v, c) or "complete")
        res.append(d)
        rows.append([v, c, d["runs"], d["valid"], d["time_out"], d["no_plan"], d["parse"],
                     ", ".join(map(str, d["blocks"])), d["status"]])
    cap = (f"Source: {rel(F17)}/ledger-freeze17-*.jsonl and {rel(F18)}/grades-batch.jsonl.gz (rules unstated, the "
           f"freeze-17 batch); {sref('ledger-*.jsonl')} and {rel(F18)}/grades-stated.jsonl.gz (rules stated). Runs "
           "per agent and condition. valid = a run with no time-out whose plan converted (a freeze-18 grade row "
           "with no format error). Invalid runs by kind, each run counted "
           "once in this order: time-out (stopped at the time limit), no plan (no answer file), parse (an answer "
           "that does not convert). Blocks are the 30-floor blocks of the manifest order "
           "(benchmark/harness/bench.py blocks). A cell with fewer runs than its block cap is provisional. "
           f"Repeated ledger rows left out: {dict(X.dups) or 'none'}.")
    return res, [(cap, table(["agent", "condition", "runs", "valid plans", "time-out", "no plan", "parse",
                              "blocks", "status"], rows))]


# ------------------------------------------------------------------ 2. pass rates
def s_pass(X):
    res, tabs = {}, []
    for setname, F, cells in (("cell floors", None, CELLS), ("90 shared floors", X.F90, CELLS[:3]),
                              ("30 floors of block 1", X.F30, CELLS)):
        out, rows = [], []
        for v in VENDORS:
            for c in cells:
                rs = X.G[(v, c)]
                if F is not None:
                    rs = [r for r in rs if r["fid"] in set(F)]
                if not rs:
                    out.append(dict(vendor=v, cell=c, status=NOT_YET))
                    rows.append([v, c, NOT_YET] + [""] * len(TIERS))
                    continue
                d = dict(vendor=v, cell=c, n=len(rs), status=X.label(v, c) or "complete",
                         **{t: rate_kn([r["tp"][t] for r in rs]) for t in TIERS})
                out.append(d)
                rows.append([v, X.mark(v, c), len(rs)] + [fmt_kn(d[t]) for t in TIERS])
        res[setname] = out
        held = [f"{r['vendor']} {r['cell']} floor {r['fid']}: {name}" for r in X.runs if r["timed_out"]
                and (F is None or r["fid"] in set(F)) for name, key, _ in VERDICTS if passes(r["led"].get(key))]
        res[setname + " time-outs with a passing field"] = held
        cap = (f"Source: {rel(F17)}/ledger-freeze17-*.jsonl; {sref('ledger-*.jsonl')}. Pass rate per verdict on the "
               f"{setname}" + ("" if F is None else f" ({len(F)} floors; a condition enters when its block cap "
                                                     "covers them)")
               + ". Entry: passes/runs, per cent, floor-resampling bootstrap 95 per cent interval "
               f"({NBOOT} draws, seed {SEED}; primary) and Wilson 95 per cent interval (W, secondary). Every run is "
               "in the denominator; a run that timed out or left no gradable plan passes no verdict, as "
               "benchmark/harness/bench.py counts it. law = verdict (tier 1), practice = practice_verdict (tier 2), "
               "standards = preference_verdict (tier 3), architects = architect_verdict (tier 4); a verdict passes "
               "when its ledger field begins with PASS. A bootstrap interval of 0/n or n/n is a point; read the "
               "Wilson interval there. Time-outs whose ledger field reads PASS, counted here as failing (a count "
               f"of the field as written, as some records give it, adds them): {'; '.join(held) or 'none'}.")
        tabs.append((cap, table(["agent", "condition", "runs"] + TIERS, rows)))
    return res, tabs


# ------------------------------------------------------------------ 3. built
def unit_counts(s):
    """(failing units, applying units) of one statement record; None for a floor test."""
    bu = s.get("by_unit")
    if bu is None:
        return None
    vals = list(bu.values())
    return sum(x == "fail" for x in vals), sum(x not in ("n/a", "reported") for x in vals)


def floor_fails(s):
    return s["status"] in ("fail", "skip")  # as the built-plans record counts a failing floor


def rule_fails(s):
    """A failure as the draft's Section 4 counts it: the rule was checked and failed. A rule skipped because an
    earlier law check failed (status skip) was not reached and is not a failure."""
    return s["status"] == "fail"


def not_reached(s):
    return s["status"] == "skip"


def s_built(X):
    res, tabs, rows = {}, [], []
    for name, F in (("150 floors", X.F150), ("90 shared floors", X.F90), ("30 floors of block 1", X.F30)):
        bs = [X.built[f] for f in F if f in X.built]
        d = dict(floors=len(bs), **{t: sum(b["tp"][t] for b in bs) for t in TIERS})
        res[name] = d
        rows.append([name, d["floors"]] + [d[t] for t in TIERS])
    tabs.append((f"Source: {rel(F18)}/grades-built.jsonl.gz. Built plans: floors passing each verdict and all four, "
                 "on the 150 floors, on the 90 floors that the one-attempt conditions share and on block 1.",
                 table(["floor set", "floors"] + TIERS, rows)))
    per, rows = [], []
    nb = len(X.built)
    for sid, tier, typ in X.meta:
        if tier == 0:
            continue
        ff = sum(floor_fails(b["st"][sid]) for b in X.built.values() if sid in b["st"])
        uc = [u for u in (unit_counts(b["st"][sid]) for b in X.built.values() if sid in b["st"]) if u is not None]
        if not uc:
            fu = au = sh = None
        else:
            fu, au = sum(u[0] for u in uc), sum(u[1] for u in uc)
            sh = round(fu / au, 3) if au else None
        per.append(dict(id=sid, tier=tier, type=typ, floors_failing=ff, units_failing=fu, units_applying=au,
                        unit_share=sh, floor_share=round(ff / nb, 3)))
        rows.append([sid, tier, typ, ff, "floor test" if fu is None else fu, "floor test" if au is None else au,
                     f"floor {ff / nb:.3f}" if fu is None else fp(sh, 3)])
    res["statements"] = per
    tabs.append((f"Source: {rel(F18)}/grades-built.jsonl.gz. Built plans per statement (tiers 1 to 4; tier 0 states "
                 "no requirement). A floor fails a statement when its status is fail or skip; a unit fails when "
                 "its by_unit entry is fail and applies when that entry is neither n/a nor reported (the "
                 "definitions of the built-plans record). share = failing units over applying units; a floor "
                 "test gives the share of the 150 floors.",
                 table(["statement", "tier", "type", "floors failing", "units failing", "units applying", "share"],
                       rows)))
    return res, tabs


# ------------------------------------------------------------------ 4. changes
def s_changes(X):
    res, rows = [], []
    for name, a, b in PAIRS:
        for v in VENDORS:
            fs = sorted({r["fid"] for r in X.G[(v, a)]} & {r["fid"] for r in X.G[(v, b)]})
            if not fs:
                res.append(dict(change=name, vendor=v, a_cell=a, b_cell=b, status=NOT_YET))
                rows.append([name, v, f"{a} to {b}", NOT_YET] + [""] * 7)
                continue
            prov = X.label(v, a) or X.label(v, b)
            for t in TIERS:
                xa = [X.by[(v, a, f)]["tp"][t] for f in fs]
                xb = [X.by[(v, b, f)]["tp"][t] for f in fs]
                oa = sum(x and not y for x, y in zip(xa, xb))
                ob = sum(y and not x for x, y in zip(xa, xb))
                d = boot_diff(xa, xb)
                d.update(change=name, vendor=v, a_cell=a, b_cell=b, verdict=t, floors=len(fs), pass_a=sum(xa),
                         pass_b=sum(xb), a_only=oa, b_only=ob, p=mcnemar(oa, ob), status=prov or "complete")
                res.append(d)
                rows.append([name, v, f"{a} to {b}" + (f" ({prov})" if prov else ""), t, len(fs), sum(xa),
                             sum(xb), oa, ob, fdiff(d), fpv(d["p"])])
    cap = (f"Source: {rel(F17)}/ledger-freeze17-*.jsonl; {sref('ledger-*.jsonl')}. Changes between conditions on the "
           "floors both conditions of an agent share: stating = rules unstated, one attempt to rules stated, one "
           "attempt; tools = rules unstated, one attempt to rules unstated, own tools; grader = rules stated, one "
           "attempt to rules stated, grader. change = second minus first pass rate in percentage points with a "
           "paired floor-resampling bootstrap 95 per cent interval (primary); p = exact two-sided McNemar test on "
           "the discordant floors (secondary, not corrected for multiple comparisons).")
    return res, [(cap, table(["change", "agent", "conditions", "verdict", "floors", "pass first", "pass second",
                              "first only", "second only", "change", "McNemar p"], rows))]


# ------------------------------------------------------------------ 5. statement failure rates
def s_statements(X):
    meta = [(s, t) for s, t, ty in X.meta if t in (1, 2, 3, 4) and ty == "rule"]
    cols = [(v, c) for v in VENDORS for c in CELLS]
    res, rows, nrows, skips = [], [], [], {}
    nb = len(X.built)
    for sid, tier in meta:
        row, d = [sid, tier], dict(id=sid, tier=tier, cells={}, falls_by_half=[])
        for v, c in cols:
            ok = [r for r in X.G[(v, c)] if r["valid"]]
            if not ok:
                row.append("-")
                continue
            f = sum(rule_fails(r["st"][sid]) for r in ok if sid in r["st"])
            sk = sum(not_reached(r["st"][sid]) for r in ok if sid in r["st"])
            d["cells"][f"{v}|{c}"] = dict(fail=f, n=len(ok), pct=pct(f, len(ok)), not_reached=sk)
            row.append(fp(pct(f, len(ok))))
            if sk:
                skips.setdefault(sid, []).append(f"{v[:2]}-{AB[c]} {sk}")
        bf = sum(rule_fails(b["st"][sid]) for b in X.built.values() if sid in b["st"])
        d["built"] = dict(fail=bf, n=nb, pct=pct(bf, nb))
        row.append(fp(pct(bf, nb)))
        b90 = sum(rule_fails(X.built[f]["st"][sid]) for f in X.F90 if f in X.built and sid in X.built[f]["st"])
        n90 = sum(f in X.built for f in X.F90)
        d["built90"] = dict(fail=b90, n=n90, pct=pct(b90, n90))
        row.append(fp(pct(b90, n90)))
        for v in VENDORS:
            a, b = d["cells"].get(f"{v}|implicit-once"), d["cells"].get(f"{v}|explicit-once")
            if a and b and a["pct"] and b["pct"] < a["pct"] / 2:
                d["falls_by_half"].append(v)
        row.append(", ".join(d["falls_by_half"]) or "-")
        row.append("; ".join(skips.get(sid, [])) or "-")
        res.append(d)
        rows.append(row)
    for v, c in cols:
        ok = [r for r in X.G[(v, c)] if r["valid"]]
        nrows.append([v, X.mark(v, c), len(ok) if ok else NOT_YET])
    short = [f"{v[:2]}-{AB[c]}" for v, c in cols]
    cap = (f"Source: {rel(F18)}/grades-batch.jsonl.gz, grades-built.jsonl.gz and grades-stated.jsonl.gz. Failure rate per statement of type rule (tiers 1 to 4), per cent = runs where the statement fails "
           "(status fail: in any unit, or as a floor test) over the runs with a valid plan of each agent "
           "and condition, as Section 4 of the draft defines a per-rule rate (cl Claude, co Codex, qw Qwen; io rules "
           "unstated, one attempt; it rules unstated, own tools; eo rules stated, one attempt; eg rules stated, "
           "grader); built = failing built floors over the 150; built 90 = failing built floors over the 90 floors "
           "of blocks 1 to 3, which the one-attempt conditions share (the count of Figure 5). A rule skipped "
           "because an earlier law check failed (status skip) is not reached and not counted as a failure; the "
           "column 'not reached' gives those runs per agent and condition. '-' = no runs recorded. The column "
           "'falls by more than half' names the agents whose rate falls by more than half from "
           "io to eo (the marker the orchestrating agent's brief of 2026-12-01 set for a rule met once stated). "
           "Denominators (valid plans) in the table after.")
    tabs = [(cap, table(["statement", "tier"] + short + ["built", "built 90", "falls by more than half",
                                                        "not reached"], rows)),
            ("Denominators of the per-statement failure rates: runs with a valid plan.",
             table(["agent", "condition", "valid plans"], nrows))]
    ures, urows = [], []
    for sid in [s for s, t in meta if t == 3]:
        row, d = [sid], dict(id=sid, cells={})
        for v, c in cols:
            ok = [r for r in X.G[(v, c)] if r["valid"] and sid in r["st"]]
            uc = [u for u in (unit_counts(r["st"][sid]) for r in ok) if u is not None]
            if not uc:
                row.append("-")
                continue
            fu, au = sum(u[0] for u in uc), sum(u[1] for u in uc)
            d["cells"][f"{v}|{c}"] = dict(fail=fu, applying=au, share=round(fu / au, 3) if au else None)
            row.append(f"{fu}/{au} {fu / au:.3f}" if au else "0/0")
        uc = [u for u in (unit_counts(b["st"][sid]) for b in X.built.values() if sid in b["st"]) if u is not None]
        fu, au = sum(u[0] for u in uc), sum(u[1] for u in uc)
        d["built"] = dict(fail=fu, applying=au, share=round(fu / au, 3) if au else None)
        row.append(f"{fu}/{au} {fu / au:.3f}" if au else "0/0")
        ures.append(d)
        urows.append(row)
    tabs.append(("Source: as the table before. Unit-level rate of every tier 3 rule, bedroom.first among them: "
                 "failing units / applying units and their share, per agent and condition, and over the built "
                 "units of the 150 floors. Unit definitions as in Section 3; a plan whose statement record has no "
                 "per-unit entries (a skip before the units were read) adds no units.",
                 table(["statement"] + short + ["built"], urows)))
    return dict(runs=res, units=ures), tabs


# ------------------------------------------------------------------ 6. tier 3 and the bedroom entry
def same_units(col):
    """True when the stated batch's sealed unit rows of a column equal the interim rows of the corrections record."""
    fin = rd(STATED / "units-batch.jsonl") or []
    tmp = rd(C / "units-batch-sealed.jsonl") or []

    def key(rows):
        return sorted((u["floor"], u["unit_index"], round(u.get("score", -1), 4)) for u in rows
                      if u["column"] == col and "error" not in u)
    a = key(fin)
    return bool(a) and a == key(tmp)


def s_tier3(X):
    t3 = [s for s, t, ty in X.meta if t == 3 and ty == "rule"]
    t4 = [s for s, t, ty in X.meta if t == 4 and ty == "rule"]
    by_plan = defaultdict(list)
    for name in ("built", "record", "batch"):
        for x in rd(C / f"bedroom-door-log-{name}.jsonl") or []:
            by_plan[(x["column"], x["floor"])].append(x)

    def fails(r, ids):
        return [s for s in ids if s in r["st"] and floor_fails(r["st"][s])]

    # The bedroom-door log covers the built plans, the earlier request's plans ("record") and the stated batch's
    # interim plans ("batch"); the freeze-17 plans have no log, so their rows say so and the earlier request's
    # rows follow in the second table, marked.
    sets = ([("built", "built", list(X.built.values()), False)]
            + [(v, c, X.G[(v, c)], False) for v in VENDORS for c in CELLS]
            + [(v, c, X.E[(v, c)], True) for v in VENDORS for c in UNSTATED_CELLS])
    res, rows, brows = [], [], []
    for v, c, rs, early in sets:
        name = f"{v}|{c}" + (" (earlier request)" if early else "")
        if not rs:
            res.append(dict(set=name, status=NOT_YET))
            rows.append([v, c, NOT_YET, "", "", "", ""])
            brows.append([v, c, NOT_YET, "", "", "", "", "", ""])
            continue
        ok = [r for r in rs if r["valid"]]
        graded = sum(r["tp"]["standards"] for r in rs)
        without = sum(not [s for s in fails(r, t3) if s != "bedroom.first"] for r in ok)
        only = sum(fails(r, t3) == ["bedroom.first"] for r in ok)
        any_be = [r for r in ok if "arch.bedroom_entry" in fails(r, t4)]
        only_be = [r for r in any_be if fails(r, t4) == ["arch.bedroom_entry"]]
        d = dict(set=name, runs=len(rs), valid=len(ok), tier3_pass=graded,
                 tier3_pass_without_bedroom_first=without, bedroom_first_only=only,
                 arch_fail_bedroom_entry=len(any_be), arch_fail_only_bedroom_entry=len(only_be))
        if v == "built" or early or (c in STATED_CELLS and same_units(rs[0]["col"])):
            def tally(plans):
                cov = good = 0
                for r in plans:  # arch.bedroom_entry is a floor test: the plan's logged units decide
                    lg = by_plan.get((r["col"], r["fid"]), [])
                    if lg:
                        cov += 1
                        good += all(x["outcome"] != "no_entry" for x in lg)
                return cov, good
            ca, ga = tally(any_be)
            co, go = tally(only_be)
            d.update(any_covered=ca, any_every_bedroom_correct_entry=ga, only_covered=co,
                     only_every_bedroom_correct_entry=go)
            be = [len(any_be), ca, ga, len(only_be), co, go]
        else:
            d.update(any_covered=None, any_every_bedroom_correct_entry=None, only_covered=None,
                     only_every_bedroom_correct_entry=None)
            be = [len(any_be), "link data not given for this set", "-", len(only_be), "-", "-"]
        d["status"] = "complete" if v == "built" else ((X.labelE if early else X.label)(v, c) or "complete")
        res.append(d)
        lab = c if v == "built" else (f"{c} ({EARLIER})" if early else X.mark(v, c))
        if not early:
            rows.append([v, lab, len(rs), len(ok), graded, without, only])
        brows.append([v, lab, len(ok)] + be)
    cap1 = (f"Source: {rel(F18)}/grades-built.jsonl.gz, grades-batch.jsonl.gz and grades-stated.jsonl.gz, and the "
            "ledgers. Tier 3 (published standards) with and without bedroom.first: runs passing the "
            "standards verdict as graded (freeze 18; a time-out passes nothing); valid plans with no failing tier 3 "
            "rule other than bedroom.first; valid plans whose only failing tier 3 rule is bedroom.first.")
    cap2 = (f"Source: as above and {rel(C)}/bedroom-door-log-built.jsonl, -record.jsonl and -batch.jsonl (one line "
            "per unit with the sealed bedroom-entry cut; outcome no_entry = a bedroom with no correct entry). "
            "Valid plans that fail arch.bedroom_entry (with any other tier 4 rule), and those that fail the "
            "architects' verdict only for it (no other tier 4 rule fails). arch.bedroom_entry is graded per floor, "
            "so for each group: plans with lines in the log (covered) and, of those, plans in which every logged "
            "unit has a correct entry to every bedroom, so that the failure is a further bedroom door only. The link "
            "data of the stated conditions come from the corrections record's interim measurement of 2026-12-01; "
            "they are used only where the batch record's sealed unit rows of the condition equal that record's "
            "rows (the same plans), else the set is marked not given. The log has no lines for the freeze-17 "
            "plans with the rules unstated, so those rows are marked not given; the last six rows use the plans of "
            f"the earlier request ({rel(A)}), which the log ('-record') covers. The frozen grader keeps the strict "
            "rule.")
    return res, [(cap1, table(["agent", "condition", "runs", "valid", "tier 3 pass as graded",
                               "tier 3 pass without bedroom.first", "bedroom.first the only failing tier 3 rule"],
                              rows)),
                 (cap2, table(["agent", "condition", "valid", "fail arch.bedroom_entry", "covered",
                               "every bedroom has a correct entry", "fail architects only for it", "covered",
                               "every bedroom has a correct entry"], brows))]


# ------------------------------------------------------------------ 7. first failures
def s_first(X):
    res, rows = [], []
    for (v, c), rs in X.G.items():
        if not rs:
            rows.append([v, c, NOT_YET, ""])
            res.append(dict(vendor=v, cell=c, status=NOT_YET))
            continue
        d = dict(vendor=v, cell=c, runs=len(rs), status=X.label(v, c) or "complete")
        for name, key, _ in VERDICTS:
            cnt = Counter(first_fail(r["vd"].get(key)) for r in rs if not passes(r["vd"].get(key)))
            top = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[:5]
            d[name] = [[k, n] for k, n in top]
            rows.append([v, X.mark(v, c), name, "; ".join(f"{k} {n}" for k, n in top) or "-"])
        res.append(d)
    cap = (f"Source: the ledgers ({rel(F17)}/ledger-freeze17-*.jsonl; {sref('ledger-*.jsonl')}). The first failing "
           "statement of each verdict as the ledger writes it (FAIL at <statement>), the five most frequent per "
           "agent and condition with their counts of runs; 'no grade' = the run left no plan the grader read. "
           "Ties are ordered by name.")
    return res, [(cap, table(["agent", "condition", "verdict", "first failing statement and runs"], rows))]


# ------------------------------------------------------------------ 8. grader
def s_grader(X):
    res, rows = [], []
    for v in VENDORS:
        rs = X.G[(v, "explicit-grader")]
        if not rs:
            res.append(dict(vendor=v, status=NOT_YET))
            rows.append([v, NOT_YET, "", "", "", "", "", "", ""])
            continue
        calls, first, have_first = [], 0, 0
        for r in rs:
            gc = r["led"].get("grader_calls")
            if isinstance(gc, list):
                calls.append(len(gc))
                if gc and isinstance(gc[0], dict) and all(k in gc[0] for _, k, _ in VERDICTS):
                    have_first += 1
                    first += all(passes(gc[0][k]) for _, k, _ in VERDICTS)
            elif isinstance(gc, (int, float)) and not isinstance(gc, bool):
                calls.append(int(gc))
        hist = Counter(calls)
        d = dict(vendor=v, runs=len(rs), with_calls=len(calls), min=min(calls) if calls else None,
                 median=st.median(calls) if calls else None, max=max(calls) if calls else None,
                 hist={str(k): hist[k] for k in sorted(hist)},
                 all_four_first_call=first if have_first == len(rs) else None,
                 all_four_final=sum(r["tp"]["all four"] for r in rs), status=X.label(v, "explicit-grader") or "complete")
        res.append(d)
        rows.append([v, len(rs), len(calls), fp(d["min"], 0), fp(d["median"], 1), fp(d["max"], 0),
                     ", ".join(f"{k}:{n}" for k, n in d["hist"].items()) or "-",
                     "not available in the ledger" if d["all_four_first_call"] is None else d["all_four_first_call"],
                     d["all_four_final"]])
    cap = (f"Source: {sref('ledger-*.jsonl')}, field grader_calls. Rules stated, grader: calls to the grader "
           "per run (minimum, median, maximum; distribution as calls:runs). All four at the first call needs the "
           "verdicts of each call in the ledger; where the field holds a count only, it is not available. All "
           "four final = the graded answer.")
    return res, [(cap, table(["agent", "runs", "runs with a call count", "min", "median", "max", "distribution",
                              "all four at first call", "all four final"], rows))]


# ------------------------------------------------------------------ 9. time and tokens
def in_tokens(u):
    u = u or {}
    if "cache_creation_input_tokens" in u:  # Claude reports uncached, cache-write and cache-read apart
        return sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    return u.get("input_tokens") or 0  # Codex and Qwen count cached input inside input_tokens


def s_cost(X):
    res, rows = [], []
    for (v, c), rs in X.G.items():
        if not rs:
            res.append(dict(vendor=v, cell=c, status=NOT_YET))
            rows.append([v, c, NOT_YET] + [""] * 10)
            continue
        w = [(r["led"].get("wall_s") or 0) / 60 for r in rs]
        o = [((r["led"].get("usage") or {}).get("output_tokens") or 0) / 1e3 for r in rs]
        i = [in_tokens(r["led"].get("usage")) / 1e3 for r in rs]

        def sm(xs):
            return dict(median=round(st.median(xs), 1), p90=round(q(xs, 90), 1), max=round(max(xs), 1))
        d = dict(vendor=v, cell=c, runs=len(rs), wall_min=sm(w), out_k=sm(o), in_k=sm(i),
                 no_plan=sum(not r["led"].get("output_found") for r in rs), status=X.label(v, c) or "complete")
        res.append(d)
        rows.append([v, X.mark(v, c), len(rs)] + [d[k][s] for k in ("wall_min", "out_k", "in_k")
                                                   for s in ("median", "p90", "max")] + [d["no_plan"]])
    cap = (f"Source: the ledgers ({rel(F17)}/ledger-freeze17-*.jsonl; {sref('ledger-*.jsonl')}), fields wall_s, usage, "
           "output_found. Time and tokens per run over every run (time-outs included): wall time in minutes, "
           "output and input tokens in thousands as each command-line agent reports them (output includes "
           "reasoning tokens; input counts cached input: Claude input + cache creation + cache read, Codex and "
           "Qwen input_tokens); median, 90th percentile (linear interpolation) and maximum. no plan = runs whose "
           "answer file was not found.")
    return res, [(cap, table(["agent", "condition", "runs", "wall med", "wall p90", "wall max", "out med",
                              "out p90", "out max", "in med", "in p90", "in max", "no plan"], rows))]


# ------------------------------------------------------------------ 10. unit score
def score_sets(X):
    """(name, sealed rows, rows with both corrections, source line) per set of scored units. The sealed rows are
    the score of 2026-11-30, which only its records hold; the rows with both corrections are the unit rows of the
    freeze-18 grades (the unit score is in the instrument since freeze 18, clause:C-UNIT-SCORE)."""
    out = [("built", rd(C / "units-built-sealed.jsonl"), X.units["built"],
            f"{rel(C)}/units-built-sealed.jsonl and {rel(F18)}/grades-built.jsonl.gz"),
           (EARLIER, rd(A / "units-record.jsonl"), X.units["earlier"],
            f"{rel(A)}/units-record.jsonl; {rel(F18)}/grades-earlier.jsonl.gz")]
    if X.stated_present:
        out.append(("rules stated", rd(STATED / "units-batch.jsonl"), X.units["stated"],
                    f"{rel(STATED)}/units-batch.jsonl and {rel(F18)}/grades-stated.jsonl.gz"))
    return out


def col_key(col):
    if col == "built":
        return ("built", "built")
    tag, cell = col.split("|")[:2]
    return (tag.split("-")[1], cell)


def score_summary(rows):
    rows = [u for u in rows if "error" not in u]
    if not rows:
        return None
    plans = defaultdict(list)
    for u in rows:
        plans[(u["column"], u["floor"])].append(u)
    ps = [st.mean(x["score"] for x in us) for us in plans.values()]
    pdq = [any(x["disqualified"] for x in us) for us in plans.values()]
    n = len(rows)
    return dict(plans=len(plans), units=n, disqualified=round(sum(u["disqualified"] for u in rows) / n, 3),
                at_least_7=round(sum(u["score"] >= ACCEPT for u in rows) / n, 3),
                mean_unit=round(st.mean(u["score"] for u in rows), 2), mean_plan=round(st.mean(ps), 2),
                plans_disqualified=round(sum(pdq) / len(pdq), 3))


def s_score(X):
    res, rows, mrows, srcs = [], [], [], []
    sets = score_sets(X)
    order = lambda k: (k[0] != "built", VENDORS.index(k[0]) if k[0] in VENDORS else -1,  # noqa: E731
                       CELLS.index(k[1]) if k[1] in CELLS else -1)
    for name, sealed, corr, src in sets:
        srcs.append(src)
        groups = defaultdict(lambda: ([], []))
        for u in sealed or []:
            groups[col_key(u["column"])][0].append(u)
        for u in corr or []:
            groups[col_key(u["column"])][1].append(u)
        for v, c in sorted(groups, key=order):
            su, pu = groups[(v, c)]
            s, p = score_summary(su), score_summary(pu)
            pok = [u for u in pu if "error" not in u]
            has_m = True  # the programme correction writes the field only on a unit that lacks a room
            miss = {k: sum(k in (u.get("missing") or []) for u in pok) for k in ("kitchen", "living", "bathroom")}
            anym = sum(bool(u.get("missing")) for u in pok)
            lab = "" if v == "built" else (X.labelE if name == EARLIER else X.label)(v, c)
            res.append(dict(set=name, vendor=v, cell=c, sealed=s, corrected=p, status=lab or "complete",
                            lacking=dict(miss, any=anym) if has_m else None))
            cells = []
            for k in ("disqualified", "at_least_7", "mean_unit", "mean_plan", "plans_disqualified"):
                dg = 2 if k.startswith("mean") else 3
                cells.append(f"{fp(s and s[k], dg)} / {fp(p and p[k], dg)}")
            rows.append([name, v, c + (f" ({lab})" if lab else ""), (s or p)["plans"], (s or p)["units"]] + cells)
            mrows.append([name, v, c, len(pok)] + ([miss["kitchen"], miss["living"], miss["bathroom"], anym]
                                                   if has_m else ["not in the data"] * 4))
    if not X.stated_present:
        for v in VENDORS:
            for c in STATED_CELLS:
                res.append(dict(set="rules stated", vendor=v, cell=c, status=NOT_YET))
                rows.append(["rules stated", v, c, NOT_YET, "", "", "", "", "", ""])
                mrows.append(["rules stated", v, c, NOT_YET, "", "", "", ""])
    cap = ("Source: " + "; ".join(srcs) + ("" if X.stated_present else f"; {sref()}")
           + ". The architects' unit score per set, sealed / with both corrections (the programme correction and "
           "the bedroom-door correction of the corrections record). Shares over the units or plans of the set; "
           f"units >= {ACCEPT} is the clear-accept line of author decision, 2026-11-26; plan score = mean of its "
           "unit scores; a plan is disqualified when one of its units is. Unit rows with an error are left out. "
           f"The set '{EARLIER}' uses the plans of the earlier request ({rel(A)}); the freeze-17 batch has no "
           "unit score record.")
    cap2 = ("Source: the corrected unit rows of the table before (field missing, which the programme correction "
            "writes from the grader's room types on a unit that lacks a room; no field = lacks none). Units that "
            "lack a kitchen, a living room or a bathroom.")
    return res, [(cap, table(["set", "agent", "condition", "plans", "units", "units disqualified",
                              f"units >= {ACCEPT}", "mean unit score", "mean plan score", "plans disqualified"], rows)),
                 (cap2, table(["set", "agent", "condition", "units", "no kitchen", "no living", "no bathroom",
                               "any of the three"], mrows))]


# ------------------------------------------------------------------ 11. ratings
def figures(y, s, dq):
    """The five criteria of the blind test, computed as apply_programme.figures of the corrections record."""
    y, s = np.asarray(y, float), np.asarray(s, float)
    e = s - y
    return dict(n=len(y), spearman=round(float(spearmanr(s, y).statistic), 3), mae=round(float(np.abs(e).mean()), 2),
                agree=int(((s >= 7) == (y >= 7)).sum()),
                dq7=[sum(1 for d_, r in zip(dq, y) if d_ and r >= 7), int(sum(dq))], signed=round(float(e.mean()), 2))


def rating_stats(xs):
    return dict(n=len(xs), mean=round(st.mean(xs), 2), median=st.median(xs),
                at_least_7=round(sum(x >= ACCEPT for x in xs) / len(xs), 3))


def generic_table(x):
    if isinstance(x, list) and x and isinstance(x[0], dict):
        head = list(dict.fromkeys(k for r in x for k in r))
        return table(head, [[json.dumps(r.get(k)) if isinstance(r.get(k), (dict, list)) else r.get(k, "")
                             for k in head] for r in x])
    if isinstance(x, dict) and x and all(isinstance(v, dict) for v in x.values()):
        head = list(dict.fromkeys(k for v in x.values() for k in v))
        return table(["key"] + head, [[k] + [json.dumps(v.get(h)) if isinstance(v.get(h), (dict, list))
                                             else v.get(h, "") for h in head] for k, v in x.items()])
    return "```\n" + json.dumps(x, indent=1, sort_keys=True) + "\n```"


def s_ratings(X):
    res, tabs = {}, []
    ru = rd(G / "rated-units.jsonl")
    # What each column holds, from records/benchmark-studies/displacement-result-and-review-2026-11-30.md
    # (arm A: 15 plans of 2026-11-29 under freeze 14, rules stated, every grader call crashed; arm B: 15
    # plans of 2026-11-29 under freeze 15, rules stated with the grader as a tool, 14 of 15 pass all four)
    # and the per-agent means of its lines 66-68, which equal the 'with' and 'new' rows on the three
    # floors rated in both rounds. No record names the run cell of the 'without' plans.
    names = {"built": "built plans", "without": "rules unstated",
             "with": "rules stated, freeze 14, grader calls failed",
             "new": "rules stated, freeze 15, with the grader"}
    rows, out = [], []
    keys = [(c, None) for c in names] + sorted({(u["column"], u["agent"]) for u in ru if u["column"] != "built"},
                                               key=lambda k: (list(names).index(k[0]), VENDORS.index(k[1])))
    for col, ag in keys:
        sel = [u for u in ru if u["column"] == col and (ag is None or u["agent"] == ag)]
        o = rating_stats([u["rating"] for u in sel])
        r_ = rating_stats([u["rating_revised"] if u["rating_revised"] is not None else u["rating"] for u in sel])
        out.append(dict(column=col, agent=ag or "all", original=o, revised=r_))
        rows.append([f"{col} ({names[col]})", ag or "all", len({u["floor"] for u in sel}), o["n"],
                     f"{o['mean']:.2f}", o["median"],
                     f"{o['at_least_7']:.3f}", f"{r_['mean']:.2f}"])
    rev = [u for u in ru if u["rating_revised"] is not None]
    res["rated_93"] = dict(groups=out, revised=[dict(floor=u["floor"], agent=u["agent"], column=u["column"],
                                                     unit=u["unit_index"], rating=u["rating"],
                                                     revised=u["rating_revised"]) for u in rev])
    tabs.append((f"Source: {rel(G)}/rated-units.jsonl. The first author's ratings of {len(ru)} units on five floors "
                 "(2026-11-29 and 30; the source of each plan was visible to the rater), the first five floors of the "
                 "run order of the instance manifest and so of block 1 "
                 "(records/benchmark-studies/seal-test-predictions-2026-11-28.md). Columns: built plans; plans made "
                 "with the rules unstated (the plans of the earlier request, not the freeze-17 batch); plans made on 2026-11-29 under freeze 14 with the rules stated, whose "
                 "grader calls all crashed; plans made on 2026-11-29 under freeze 15 with the rules stated and the "
                 "grader as a tool, 14 of whose 15 pass all four verdicts, from which three architects' rules of "
                 "freeze 16 were written (records/benchmark-studies/displacement-result-and-review-2026-11-30.md; "
                 "records/history/decisions.md, 2026-11-30). By column and by column "
                 "and agent: floors, units, mean, median and share at 7 or more of the original ratings, and the mean with "
                 f"the {len(rev)} revised ratings, which were given after he saw the score and are not blind: "
                 + "; ".join(f"floor {u['floor']} {u['agent']} {u['column']} unit {u['unit_index']} "
                             f"{u['rating']} to {u['rating_revised']}" for u in rev) + ".",
                 table(["column", "agent", "floors", "units", "mean", "median", f"share >= {ACCEPT}",
                        "mean with revised"], rows)))
    U = {}
    for name, sealed in (("built", C / "units-built-sealed.jsonl"), ("record", A / "units-record.jsonl"),
                         ("batch", C / "units-batch-sealed.jsonl")):
        vs = [rd(sealed), rd(C / f"units-{name}-corrected.jsonl"), rd(C / f"units-{name}-corrected-2.jsonl")]
        for s, p, d_ in zip(*vs):
            if "error" not in s:
                U[(s["column"], s["floor"], s["unit_index"])] = (s, p, d_)
    key = rd(D / "key.jsonl")
    rat = {r["code"]: r["rating"] for r in rd(D / "ratings.jsonl")}
    rated = [(k, rat[k["code"]], U[(k["column"], k["floor"], k["unit_index"])]) for k in key
             if rat[k["code"]] is not None]
    brows, bres = [], []
    for lab, sel in (("all", lambda k: True), ("machine", lambda k: k["source"] != "built"),
                     ("built", lambda k: k["source"] == "built")):
        R_ = [x for x in rated if sel(x[0])]
        for vi, vn in ((0, "sealed"), (1, "P"), (2, "P+D")):
            f = figures([x[1] for x in R_], [x[2][vi]["score"] for x in R_], [x[2][vi]["disqualified"] for x in R_])
            f.update(units=lab, version=vn)
            bres.append(f)
            brows.append([lab, vn, f["n"], f"{f['spearman']:.3f}", f"{f['mae']:.2f}", f"{f['agree']} of {f['n']}",
                          f"{f['dq7'][0]} of {f['dq7'][1]}", f"{f['signed']:+.2f}"])
    res["blind_test"] = dict(rated=len(rated), drawn=len(key), rows=bres)
    tabs.append((f"Source: {rel(D)}/key.jsonl and ratings.jsonl; the unit rows of {rel(C)} and "
                 f"{rel(A)}/units-record.jsonl (the plans of the earlier request with the rules unstated); "
                 "recomputed with the logic of the blind-test record's result.py (its "
                 f"Table T3). Rated units {len(rated)} of {len(key)}. The criteria were fixed by that record before "
                 "the ratings: Spearman >= 0.70, mean absolute error <= 1.5, agreement on 7 or more, disqualified "
                 "units rated 7 or more, signed mean error within -0.75 to +0.75. Sealed = score of 2026-11-30; P = "
                 "programme correction; P+D = both corrections, made after the ratings.",
                 table(["units", "version", "n", "Spearman", "mean absolute error", "agreement on 7 or more",
                        "disqualified rated 7 or more", "signed mean error"], brows)))
    tj = json.loads(R26.read_text(encoding="utf-8"))["tables"]
    res["blind_128"] = {k: tj[k] for k in ("coverage", "result1_bands", "result3_by_source")}
    tabs.append((f"Source: {rel(R26)}, tables.result1_bands, as that record gives it. Ratings of 128 units on 8 "
                 "floors, blind to the source, 2026-11-26, by plan kind: clear accept 7 to 10, borderline 6, major "
                 "problems 1 to 5 (author decision, 2026-11-26).", generic_table(tj["result1_bands"])))
    tabs.append((f"Source: {rel(R26)}, tables.result3_by_source. The same ratings by source.",
                 generic_table(tj["result3_by_source"])))
    return res, tabs


# ------------------------------------------------------------------ 12. freeze-13 verdicts of the same runs
def s_f13(X):
    led = {(r["tag"], r["cell"], r["fid"]): r for r in X.runsE}
    g = defaultdict(list)
    T = ["code", "practice", "preference", "all three"]
    V2 = "v2 all three"  # law, practice and architects of rule set v2 (Section 18) on the same runs
    for s in rd(A / "stored-verdicts.jsonl"):
        if s["tag"] not in UNSTATED_TAGS:
            continue
        r = led[(s["tag"], s["cell"], int(s["floor_id"]))]
        t = {k: (not r["timed_out"]) and passes(s.get(f)) for k, f in zip(T, ("verdict", "practice_verdict",
                                                                               "preference_verdict"))}
        t["all three"] = all(t[k] for k in T[:3])
        t[V2] = r["tp"][TRIO]
        g[(s["vendor"], s["cell"])].append((r["fid"], t))
    res, rows = [], []
    for v in VENDORS:
        for c in UNSTATED_CELLS:
            ts = [t for _, t in g[(v, c)]]
            d = dict(vendor=v, cell=c, n=len(ts), **{t: rate_kn([x[t] for x in ts]) for t in T + [V2]})
            t90 = [t for f, t in g[(v, c)] if f in set(X.F90)]
            d["90 shared floors"] = dict(n=len(t90), **{t: int(sum(x[t] for x in t90)) for t in T + [V2]})
            res.append(d)
            rows.append([v, c, len(ts)] + [fmt_kn(d[t]) for t in T + [V2]])
    cap = (f"Source: {rel(A)}/stored-verdicts.jsonl (the verdicts the freeze-12 and 13 grade records of the same "
           "720 runs hold) and the regraded ledgers of that record for time-outs. The first rule set (31 rules in "
           "three verdicts: code, practice, preference) on the plans of the earlier request with the rules "
           "unstated (not the freeze-17 batch of Section 2, which the first rule set never graded), so both "
           "gradings of the same plans can be shown; v2 all three = law, practice and architects of rule set v2 "
           "passing together on the same runs (Section 18's definition). A run that timed out passes nothing. "
           "Entries as in Section 2.")
    return res, [(cap, table(["agent", "condition", "runs"] + T + [V2], rows))]


# ------------------------------------------------------------------ 13. floor difficulty
def s_difficulty(X):
    imp = defaultdict(list)
    for r in X.runs:
        if r["cell"] in CELLS[:2]:
            imp[r["fid"]].append(r)
    res, rows = {}, []
    for gname in ["2-3", "4-5", "6+", "all"]:
        fl = [f for f in sorted(imp) if gname == "all" or X.inst[f]["group"] == gname]
        rs = [r for f in fl for r in imp[f]]
        d = dict(floors=len(fl), runs=len(rs), **{t: sum(r["tp"][t] for r in rs) for t in TIERS},
                 built={t: sum(X.built[f]["tp"][t] for f in fl) for t in TIERS})
        res[gname] = d
        rows.append([gname, len(fl), len(rs)] + [f"{d[t]} ({fp(pct(d[t], len(rs)))})" for t in TIERS]
                    + [d["built"]["law"], d["built"]["practice"]])
    fids = sorted(imp)
    sp, srows = {}, []
    for t in TIERS + [TRIO]:
        share = [sum(r["tp"][t] for r in imp[f]) / len(imp[f]) for f in fids]
        out = {}
        for nm, other in (("units", [X.inst[f]["units"] for f in fids]),
                          ("plate area", [X.inst[f]["plate_area"] for f in fids]),
                          ("built pass", [int(X.built[f]["tp"][t]) for f in fids])):
            if len(set(share)) < 2 or len(set(other)) < 2:
                out[nm] = None
            else:
                x = spearmanr(share, other)
                out[nm] = dict(rho=round(float(x.statistic), 3), p=round(float(x.pvalue), 6))
        none = sum(not any(r["tp"][t] for r in imp[f]) for f in fids)
        every = sum(all(r["tp"][t] for r in imp[f]) for f in fids)
        sp[t] = dict(spearman=out, floors_no_pass=none, floors_every_run_passes=every)
        srows.append([t] + ["-" if out[k] is None else f"{out[k]['rho']:.3f} (p {fpv(out[k]['p'])})"
                            for k in ("units", "plate area", "built pass")] + [none, every])
    res["per_floor"] = sp
    res["runs_per_floor"] = {str(k): n for k, n in sorted(Counter(len(imp[f]) for f in fids).items())}
    cap = (f"Source: {rel(F17)}/ledger-freeze17-*.jsonl; {rel(F18)}/grades-batch.jsonl.gz and grades-built.jsonl.gz; "
           f"{rel(INSTANCES)}/manifest.json "
           "(size groups by unit count). Floor difficulty with the rules unstated (the freeze-17 batch, both "
           "conditions, every agent): per "
           "size group, runs passing each verdict (per cent of runs), and the built plans of the group passing law "
           "and practice.")
    cap2 = ("Per floor, the share of its rules-unstated runs that pass each verdict (runs per floor as runs:floors "
            f"{res['runs_per_floor']}); Spearman of that share with the unit count, the plate area and the built "
            "plan's pass of the same verdict ('-' where either side is constant); floors where no run passes and "
            "where every run passes.")
    return res, [(cap, table(["size group", "floors", "runs"] + TIERS + ["built law", "built practice"], rows)),
                 (cap2, table(["verdict", "rho units", "rho plate area", "rho built pass", "floors no run passes",
                               "floors every run passes"], srows))]


# ------------------------------------------------------------------ 14. the two Claude runs with a model fallback
FALLBACK_FLOORS = (44375, 47409)
PINNED = "claude-opus-5-5"


def s_fallback(X):
    res, rows, mrows = {}, [], []
    for c in CELLS:
        rs = X.G[("claude", c)]
        if not rs:
            continue
        other = [r["fid"] for r in rs if set(((r["led"].get("usage") or {}).get("model_usage") or {})) - {PINNED}]
        here = [r["fid"] for r in rs if r["fid"] in FALLBACK_FLOORS]
        mrows.append([X.mark("claude", c), len(rs), len(other), ", ".join(map(str, here)) or "none"])
        d = {"runs_other_model": other, "fallback_floors_in_cell": here}
        for nm, sub in (("with", rs), ("without", [r for r in rs if r["fid"] not in FALLBACK_FLOORS])):
            d[nm] = {t: rate_kn([r["tp"][t] for r in sub]) for t in TIERS}
            rows.append([X.mark("claude", c), nm, len(sub)] + [fmt_kn(d[nm][t]) for t in TIERS])
        d["models_other"] = {str(r["fid"]): sorted((r["led"].get("usage") or {}).get("model_usage") or {})
                             for r in rs if r["fid"] in other}
        res[c] = d
    named = [f"{c} floor {f} ({', '.join(m)})" for c, d in res.items() for f, m in d["models_other"].items()]
    cap = (f"Source: {rel(F17)}/ledger-freeze17-claude.jsonl (rules unstated, the freeze-17 batch); "
           f"{sref('ledger-rerun-claude-f16.jsonl')} (rules stated) (usage.model_usage of each run). The two "
           "Claude runs with a model fallback are the freeze-13 runs of floors "
           "44375 and 47409 in the condition with the rules stated in one attempt: the stored bench ledger of that "
           "batch (benchmark/harness/runs/rerun-claude-f13/ledger.jsonl, untracked) lists claude-opus-5-5 and "
           "claude-opus-4-8 in their usage.model_usage, and each run's transcript holds one line \"safeguards stopped "
           "the response\" followed by a model_refusal_fallback event (trigger refusal, category "
           "reasoning_extraction) that moved the session to claude-opus-4-8. Under the first rule set both fail the "
           "code verdict; that cell passes code, practice, preference and all three in 76, 73, 84 and 68 of 90 runs "
           "with them and in 76, 73, 83 and 68 of 88 without them (figures from the untracked ledger, computed on "
           "2026-12-01 and fixed here). That condition was run again under freeze 16 and its freeze-13 runs are "
           "read nowhere else in this file, so those fallback runs enter no rate here. The same check on the "
           "conditions read here (the freeze-17 batch with the rules unstated and the freeze-16 batch with the "
           "rules stated): per Claude condition, runs, runs whose usage names a model other than claude-opus-5-5, "
           "and the two floors where the condition holds a run (each such run on claude-opus-5-5 alone unless "
           "counted in the third column). Runs read here whose usage names another model: "
           + ("; ".join(named) if named else "none") + "; they stay in every rate of this file.")
    cap2 = ("Pass rates of each Claude condition with and without floors 44375 and 47409; entries as in Section 2. "
            "The difference is the effect of leaving two floors out, not of a model fallback"
            + (", since no run read here used another model." if not named else
               "; the runs read here that name another model are listed in the table before."))
    return res, [(cap, table(["condition", "runs", "runs naming another model", "floors 44375, 47409 present"],
                             mrows)),
                 (cap2, table(["condition", "floors 44375, 47409", "runs"] + TIERS, rows))]


# ------------------------------------------------------------------ 15. safety stops
def s_safety(X):
    path = STATED / "run-events.jsonl"
    events = {(e["agent"], e["cell"], int(e["floor"])): e for e in (rd(path) or [])} if X.stated_present else {}
    res, crows, prows = {}, [], []
    for c in CELLS:
        for v in VENDORS:
            rs = X.G[(v, c)]
            if c not in STATED_CELLS:
                res[f"{v}|{c}"] = {"status": "not in a committed record"}
                crows.append([v, X.mark(v, c), len(rs), "not in a committed record", "", "", "", ""])
                continue
            if not rs:
                res[f"{v}|{c}"] = {"status": NOT_YET}
                crows.append([v, c, NOT_YET, "", "", "", "", ""])
                continue
            missing = [r["fid"] for r in rs if (v, c, r["fid"]) not in events]
            assert not missing, (v, c, missing)
            stop = [r for r in rs if events[(v, c, r["fid"])]["safeguard_stops"] > 0]
            ends = Counter("valid plan" if r["valid"] else r["invalid"] for r in stop)
            d = {"runs": len(rs), "runs_with_stop": len(stop), "floors_with_stop": [r["fid"] for r in stop],
                 "ends": {k: ends[k] for k in ("valid plan", "no plan", "time-out", "parse")},
                 "stops": sum(events[(v, c, r["fid"])]["safeguard_stops"] for r in stop)}
            crows.append([v, X.mark(v, c), len(rs), len(stop), d["stops"], ends["valid plan"], ends["no plan"],
                          ends["time-out"] + ends["parse"]])
            for nm, sub in (("with", rs), ("without", [r for r in rs if r not in stop])):
                d[nm] = {t: rate_kn([r["tp"][t] for r in sub]) for t in TIERS}
                prows.append([v, X.mark(v, c), {"with": "included", "without": "left out"}[nm], len(sub)]
                             + [fmt_kn(d[nm][t]) for t in TIERS])
            res[f"{v}|{c}"] = d
    cap = (f"Source: {sref('run-events.jsonl')} (safeguard_stops per run, the count of responses the vendor's "
           "safety classifier stopped) and the ledgers and plans file of Table 1. Per agent and condition: runs, runs "
           "in which the safety classifier stopped at least one response, the stops in those runs together, and how "
           "those runs ended as Table 1 counts them (valid plan; no plan; time-out or parse). The conditions with "
           f"the rules unstated (the freeze-17 batch) have no run-events file in their record ({rel(F17)}), so "
           "their count is not in a committed record; that record names one stopped response, read from a "
           "transcript, in the Claude one-attempt run of floor 44375, which timed out with no plan.")
    cap2 = ("Pass rates of the conditions with the rules stated with and without the runs in which the safety "
            "classifier stopped a response; entries as in Section 2.")
    return res, [(cap, table(["agent", "condition", "runs", "runs with a safety stop", "stops", "valid plan",
                              "no plan", "time-out or parse"], crows)),
                 (cap2, table(["agent", "condition", "runs with a safety stop", "runs"] + TIERS, prows))]


# ------------------------------------------------------------------ main
# ------------------------------------------------------------------ 16. stating on the shared floors
def s_shared(X):
    """Rule rates with the rules unstated and stated, both in one attempt, on the floors both conditions share,
    for an agent whose stated condition covers fewer floors than its unstated one (Claude, provisional): the
    definitions of Section 5 (floor level) and of its unit-level table (tier 3), restricted to those floors."""
    meta = [(s, t) for s, t, ty in X.meta if t in (1, 2, 3, 4) and ty == "rule"]
    res, rows, urows = {}, [], []
    for v in VENDORS:
        a, b = X.G[(v, "implicit-once")], X.G[(v, "explicit-once")]
        fs = {r["fid"] for r in a} & {r["fid"] for r in b}
        if not a or not b or len(fs) == len(a):
            continue
        ok = {m: [r for r in rs if r["valid"] and r["fid"] in fs] for m, rs in (("unstated", a), ("stated", b))}
        d = dict(floors=len(fs), valid={m: len(rs) for m, rs in ok.items()}, rules={}, units={})
        for sid, tier in meta:
            cell = {}
            for m, rs in ok.items():
                f = sum(rule_fails(r["st"][sid]) for r in rs if sid in r["st"])
                cell[m] = dict(fail=f, n=len(rs), pct=pct(f, len(rs)))
            d["rules"][sid] = dict(tier=tier, **cell)
            rows.append([v, sid, tier] + [f"{cell[m]['fail']}/{cell[m]['n']} {fp(cell[m]['pct'])}"
                                          for m in ("unstated", "stated")])
            if tier == 3:
                ucell = {}
                for m, rs in ok.items():
                    uc = [u for u in (unit_counts(r["st"][sid]) for r in rs if sid in r["st"]) if u is not None]
                    fu, au = sum(u[0] for u in uc), sum(u[1] for u in uc)
                    ucell[m] = dict(fail=fu, applying=au, share=round(fu / au, 3) if au else None)
                d["units"][sid] = ucell
                urows.append([v, sid] + [f"{ucell[m]['fail']}/{ucell[m]['applying']}" for m in ("unstated", "stated")])
        res[v] = d
    cap = ("Source: as Table 8. Failure rate per statement of type rule with the rules unstated and stated, both in "
           "one attempt, on the floors both conditions of the agent share, for each agent whose stated condition "
           "covers fewer floors than its unstated one: failing runs / runs with a valid plan on those floors, per "
           "cent. "
           + ("; ".join(f"{v}: {d['floors']} floors, valid plans unstated {d['valid']['unstated']}, stated "
                        f"{d['valid']['stated']}" for v, d in res.items()) + "." if res else
              "No agent qualifies: every stated condition covers the floors of its unstated one, so the tables "
              "are empty."))
    tabs = [(cap, table(["agent", "statement", "tier", "rules unstated, one attempt", "rules stated, one attempt"],
                        rows)),
            ("Source: as the table before. Unit-level counts of every tier 3 rule on the same floors: failing units / "
             "applying units.", table(["agent", "statement", "rules unstated, one attempt",
                                        "rules stated, one attempt"], urows))]
    return res, tabs


# ------------------------------------------------------------------ 17. two rounds
F1 = REC / "first-round-stated-regrade-freeze16-2026-12-01"
ROUND1 = [("claude", "explicit-once", "rerun-claude-f13"), ("claude", "explicit-grader", "rerun-claude-f13"),
          ("codex", "explicit-once", "rerun-codex-once-f13"), ("codex", "explicit-grader", "rerun-codex-f13"),
          ("qwen", "explicit-once", "rerun-qwen-f13"), ("qwen", "explicit-grader", "rerun-qwen-f13")]
F13_KEYS = [("code", "verdict"), ("practice", "practice_verdict"), ("preference", "preference_verdict")]
FALLBACK1 = {44375, 47409}  # the two round 1 Claude one-attempt runs whose usage names a second model (F1 record)
WITHOUT = "without floors 44375 and 47409"
MARKS = ("stated", "partly", "not stated")
GAP = 20.0  # agent judgment: a reading marker for the per-rule list, not a tested effect


def round1(X):
    """Round 1 runs (first rule set stated, freeze 13), graded under freeze 18 (rule set v2), as dicts like X.runs.
    The stored verdicts of the first rule set (f13) are read from the record of that rule set; the regraded
    ledgers give the run facts (time-out)."""
    stored = {(x["agent"], x["cell"], x["floor"]): x for x in rd(F1 / "stored-verdicts.jsonl")}
    grades = {(g["agent"], g["column"].split("|")[1], g["floor"]): g for g in X.g18["round1"].values()}
    out = defaultdict(list)
    for v, c, tag in ROUND1:
        for r in rd(F1 / f"regraded-{tag}-{c}.jsonl"):
            k, to = (v, c, int(r["floor_id"])), bool(r.get("timed_out"))
            g = grades.get(k)
            valid = (not to) and parsed(g)
            s = stored[k]
            f13 = {n: (not s["timed_out"]) and passes(s.get(key)) for n, key in F13_KEYS}
            f13["all three"] = all(f13.values())
            st_ = statuses(g) if valid else {}
            out[(v, c)].append(dict(fid=k[2], valid=valid, st=st_, tp=tier_pass(g, to), strict=strict(st_, to),
                                    f13=f13))
    return {k: sorted(rs, key=lambda r: r["fid"]) for k, rs in out.items()}


def s_rounds(X):
    """Round 1 (the first rule set stated, freeze 13) beside round 2 (rule set v2 stated, freeze 16): pass counts,
    the v2 rules grouped by what round 1 stated, the unit score and the per-rule rows the paper cites."""
    R1 = round1(X)
    marks = {k: v[0] for k, v in json.loads((F1 / "marks.json").read_text(encoding="utf-8")).items()
             if not k.startswith("_")}
    rules = [s for s, t, ty in X.meta if t in (1, 2, 3, 4) and ty == "rule"]
    members = {m: [s for s in rules if marks[s] == m] for m in MARKS}
    src = (f"{rel(F18)}/grades-round1.jsonl.gz, grades-earlier.jsonl.gz and grades-stated.jsonl.gz (verdicts, "
           f"statements and unit rows under freeze 18); {rel(F1)}/ (regraded ledgers, stored verdicts of the first "
           f"rule set, marks.json); {rel(A)}/ledger-*.jsonl (rules unstated, the earlier request); {sref()}")
    res = dict(record=rel(F1), groups={m: len(ids) for m, ids in members.items()}, cells={}, rules=[])

    def variants(v, c):
        return (("all floors", ()),) + (((WITHOUT, FALLBACK1),) if (v, c) == ("claude", "explicit-once") else ())

    def kinds(v, c, drop=()):
        return {"round 1": [r for r in R1[(v, c)] if r["fid"] not in drop],
                "unstated": X.E[(v, "implicit-once")], "round 2": X.G[(v, c)]}

    def cond(v, c):
        return X.mark(v, c) if c == "explicit-once" else c

    # ---- pass counts
    prow = []
    for v, c, _ in ROUND1:
        r2 = X.G[(v, c)]
        r2f = {r["fid"] for r in r2}
        for lab, a, b in (("all floors", R1[(v, c)], r2),
                          ("shared floors", [r for r in R1[(v, c)] if r["fid"] in r2f],
                           [r for r in r2 if r["fid"] in {x["fid"] for x in R1[(v, c)]}])) + (
                ((WITHOUT, [r for r in R1[(v, c)] if r["fid"] not in FALLBACK1], None),)
                if (v, c) == ("claude", "explicit-once") else ()):
            d = dict(runs=len(a), valid=sum(r["valid"] for r in a),
                     own={n: sum(r["f13"][n] for r in a) for n in ("code", "practice", "preference", "all three")},
                     v2={t: sum(r["tp"][t] for r in a) for t in TIERS},
                     round2=dict(runs=len(b), **{t: sum(r["tp"][t] for r in b) for t in TIERS}) if b else None)
            res["cells"].setdefault(f"{v}|{c}", {}).setdefault(lab, {})["pass_counts"] = d
            prow.append([v, cond(v, c), lab, d["runs"], d["valid"]]
                        + [d["own"][n] for n in ("code", "practice", "preference", "all three")]
                        + [d["v2"][t] for t in TIERS]
                        + ([d["round2"]["runs"]] + [d["round2"][t] for t in TIERS] if b else ["-"] * 6))
    capP = (f"Source: {src}. Round 1: the runs with the first rule set (31 rules, three verdicts) stated in the "
            "prompt, freeze 13. 'Round 1, own rules': their stored verdicts on that rule set (code, practice, "
            "preference); 'round 1 under v2': the same plans graded again under freeze 18 (rule set v2, four "
            "verdicts, the verdicts by clause). Round 2: the runs with rule set v2 stated (Section 2). A timed-out run passes no verdict. "
            "Shared floors: the floors both rounds ran in the condition; the last kind of row leaves out the two "
            "round 1 Claude runs with a model fallback.")
    headP = ["agent", "condition", "floors", "runs", "valid plans", "round 1, own rules: code", "practice",
             "preference", "all three", "round 1 under v2: law", "practice", "standards", "architects",
             "all four", "round 2: runs", "law", "practice", "standards", "architects", "all four"]

    # ---- rule groups by kind of plan
    def group(rs, ids):
        chk = ok = allp = 0
        plans = [r for r in rs if r["valid"]]
        for r in plans:
            bad = False
            for sid in ids:
                s = (r["st"].get(sid) or {}).get("status")
                if s in ("pass", "fail", "skip"):
                    chk += 1
                    ok += s != "fail"
                bad |= s == "fail"
            allp += not bad
        return dict(checks=chk, checks_pass=ok, checks_pct=pct(ok, chk), plans=len(plans), plans_pass=allp,
                    plans_pct=pct(allp, len(plans)))

    rrow = []
    for v, c, _ in ROUND1:
        for lab, drop in variants(v, c):
            K = kinds(v, c, drop)
            gr = {m: {k: group(rs, members[m]) for k, rs in K.items()} for m in MARKS}
            res["cells"][f"{v}|{c}"].setdefault(lab, {})["groups"] = gr
            for m in MARKS:
                rrow.append([v, cond(v, c), lab, f"{m} ({len(members[m])})"]
                            + [f"{gr[m][k]['checks_pass']}/{gr[m][k]['checks']} {fp(gr[m][k]['checks_pct'])}"
                               for k in K]
                            + [f"{gr[m][k]['plans_pass']}/{gr[m][k]['plans']} {fp(gr[m][k]['plans_pct'])}"
                               for k in K])
    capR = (f"Source: {src}. The tier 1 to 4 rules of rule set v2 in three groups by what the round 1 prompt "
            "stated (marks.json of the record: stated, partly stated, not stated; the marking is the judgment of "
            "the agent that made the measurement, from the round 1 prompt and the clause bases). Kinds of plan: "
            "round 1 plans graded under v2; the agent's plans with the rules unstated in one attempt (all its "
            f"floors, for both conditions; the plans of the earlier request, {rel(A)}, not the freeze-17 batch); "
            "round 2 plans. Rule checks: one rule in one valid plan with status pass, "
            "fail or skip (n/a and reported are not checks), not failed / all, per cent (a rule skipped because an "
            "earlier law check failed was not reached and is not a failure); plans: valid plans that pass "
            "every rule of the group / valid plans, per cent. "
            + "; ".join(f"{m}: " + ", ".join(members[m]) for m in MARKS) + ".")
    headR = ["agent", "condition", "floors", "group (rules)", "checks pass: round 1", "unstated", "round 2",
             "plans pass all: round 1", "unstated", "round 2"]

    # ---- unit score
    corr = {name: rows for name, _, rows, _ in score_sets(X)}
    r1u = X.units["round1"]
    srow = []
    for v, c, _ in ROUND1:
        su = score_summary([u for u in corr[EARLIER] if col_key(u["column"]) == (v, "implicit-once")])
        s2 = score_summary([u for u in corr.get("rules stated") or [] if col_key(u["column"]) == (v, c)])
        for lab, drop in variants(v, c):
            s1 = score_summary([u for u in r1u if u["agent"] == v and u["column"].split("|")[1] == c
                                and u["floor"] not in drop])
            res["cells"][f"{v}|{c}"].setdefault(lab, {})["unit_score"] = {"round 1": s1, "unstated": su,
                                                                           "round 2": s2}
            srow.append([v, cond(v, c), lab]
                        + [f"{x['plans']} / {x['units']} / {x['disqualified']:.3f} / {x['at_least_7']:.3f} / "
                           f"{x['mean_unit']:.2f}" if x else "-" for x in (s1, su, s2)])
    capS = (f"Source: {src}; for the other two kinds the corrected unit rows of Section 10 (unstated: the plans of "
            "the earlier request, not the freeze-17 batch). The architects' unit score with both corrections: plans / units / share of units disqualified / share of units at "
            f"{ACCEPT} or more / mean unit score.")
    headS = ["agent", "condition", "floors", "round 1 plans", "unstated, one attempt", "round 2 plans"]

    # ---- per-rule rows
    def frate(rs, sid):
        ok_ = [r for r in rs if r["valid"]]
        f = sum(rule_fails(r["st"][sid]) for r in ok_ if sid in r["st"])
        return dict(fail=f, n=len(ok_), pct=pct(f, len(ok_)))

    qrow = []
    for v, c, _ in ROUND1:
        K = kinds(v, c)
        for sid in rules:
            fr = {k: frate(rs, sid) for k, rs in K.items()}
            gap = fr["round 1"]["pct"] - fr["unstated"]["pct"]
            if sid == "bedroom.first" or (marks[sid] == "not stated" and gap >= GAP):
                res["rules"].append(dict(id=sid, mark=marks[sid], vendor=v, cell=c, gap=round(gap, 1), **fr))
                qrow.append([sid, marks[sid], v, cond(v, c)]
                            + [f"{fr[k]['fail']}/{fr[k]['n']} {fp(fr[k]['pct'])}" for k in K] + [f"{gap:+.1f}"])
    capQ = (f"Source: {src}. Failure rate per rule (runs with a valid plan in which the rule fails / runs with a "
            "valid plan, per cent; a rule skipped because an earlier law check failed is not a failure) in round 1 plans graded under v2, in the agent's plans with the "
            "rules unstated in one attempt (the plans of the earlier request, not the freeze-17 batch) and in "
            "round 2 plans. Rows: the first-bedroom rule in every condition, "
            f"then every rule that round 1 did not state whose round 1 rate exceeds its unstated rate by {GAP:.0f} "
            "points or more for an agent and condition. The 20-point mark is a marker for the reader, chosen by the "
            "agent that made this table, and not a tested effect; the design does not explain these rows.")
    headQ = ["statement", "round 1", "agent", "condition", "round 1 plans", "unstated, one attempt",
             "round 2 plans", "round 1 minus unstated, points"]
    return res, [(capP, table(headP, prow)), (capR, table(headR, rrow)), (capS, table(headS, srow)),
                 (capQ, table(headQ, qrow))]


# ------------------------------------------------------------------ 18. all three
def trio_counts(tps):
    """Passes of law, practice, architects, all three and all four over a list of tier_pass dicts."""
    tps = list(tps)
    return dict(n=len(tps), **{t: int(sum(x[t] for x in tps)) for t in TRIO_COLS})


def s_three(X):
    """Every count of Sections 2, 3, 4, 8, 13, 14, 15 and 17 that passes all four verdicts, repeated for all three
    of law, practice and architects (the published standards, tier 3, left out); the existing tables stay."""
    res, tabs = {}, []
    note = ("all three = law, practice and architects pass together (verdict, practice_verdict, architect_verdict; "
            "the published-standards verdict, preference_verdict, is left out); all four as in the sections before. ")
    # ---- built plans
    sets = [("150 floors", X.F150), ("90 shared floors", X.F90), ("30 floors of block 1", X.F30)] + [
        (f"size group {g}", [f for f in X.F150 if X.inst[f]["group"] == g]) for g in ("2-3", "4-5", "6+")]
    res["built"], rows = {}, []
    for name, F in sets:
        d = trio_counts(X.built[f]["tp"] for f in F if f in X.built)
        res["built"][name] = d
        rows.append([name, d["n"]] + [d[t] for t in TRIO_COLS])
    tabs.append((f"Source: {rel(F18)}/grades-built.jsonl.gz. {note}Built plans: floors passing each of the three "
                 "verdicts, all three and all four, on the floor sets of Sections 3 and 13 (size groups by unit count, "
                 f"{rel(INSTANCES)}/manifest.json).", table(["floor set", "floors"] + list(TRIO_COLS), rows)))
    # ---- every agent and condition, on the floor sets of Section 2
    res["agents"], rows = {}, []
    for setname, F, cells in (("cell floors", None, CELLS), ("90 shared floors", X.F90, CELLS[:3]),
                              ("30 floors of block 1", X.F30, CELLS)):
        out = res["agents"].setdefault(setname, {})
        for v in VENDORS:
            for c in cells:
                rs = [r for r in X.G[(v, c)] if F is None or r["fid"] in set(F)]
                if not rs:
                    out[f"{v}|{c}"] = dict(status=NOT_YET)
                    rows.append([setname, v, c, NOT_YET] + [""] * 5)
                    continue
                d = trio_counts(r["tp"] for r in rs)
                d.update(all_three_rate=rate_kn([r["tp"][TRIO] for r in rs]), status=X.label(v, c) or "complete")
                out[f"{v}|{c}"] = d
                rows.append([setname, v, X.mark(v, c), d["n"], d["law"], d["practice"], d["architects"],
                             fmt_kn(d["all_three_rate"]), d["all four"]])
    tabs.append((f"Source: as Section 2. {note}Runs passing per agent and condition on the floor sets of Section 2; "
                 "the all-three entry as in Section 2 (passes/runs, per cent, bootstrap and Wilson 95 per cent "
                 "intervals); every run is in the denominator and a timed-out run passes no verdict.",
                 table(["floor set", "agent", "condition", "runs", "law", "practice", "architects", TRIO, "all four"],
                       rows)))
    # ---- changes between conditions (Section 4)
    res["changes"], rows = [], []
    for name, a, b in PAIRS:
        for v in VENDORS:
            fs = sorted({r["fid"] for r in X.G[(v, a)]} & {r["fid"] for r in X.G[(v, b)]})
            if not fs:
                res["changes"].append(dict(change=name, vendor=v, a_cell=a, b_cell=b, status=NOT_YET))
                rows.append([name, v, f"{a} to {b}", NOT_YET] + [""] * 6)
                continue
            prov = X.label(v, a) or X.label(v, b)
            xa = [X.by[(v, a, f)]["tp"][TRIO] for f in fs]
            xb = [X.by[(v, b, f)]["tp"][TRIO] for f in fs]
            oa = sum(x and not y for x, y in zip(xa, xb))
            ob = sum(y and not x for x, y in zip(xa, xb))
            d = boot_diff(xa, xb)
            d.update(change=name, vendor=v, a_cell=a, b_cell=b, verdict=TRIO, floors=len(fs), pass_a=sum(xa),
                     pass_b=sum(xb), a_only=oa, b_only=ob, p=mcnemar(oa, ob), status=prov or "complete")
            res["changes"].append(d)
            rows.append([name, v, f"{a} to {b}" + (f" ({prov})" if prov else ""), len(fs), sum(xa), sum(xb), oa, ob,
                         fdiff(d), fpv(d["p"])])
    tabs.append((f"Source: as Section 4. {note}Changes in passing all three between conditions on the floors both "
                 "conditions of an agent share; columns as in Section 4.",
                 table(["change", "agent", "conditions", "floors", "pass first", "pass second", "first only",
                        "second only", "change", "McNemar p"], rows)))
    # ---- the grader condition (Section 8)
    res["grader"], rows = {}, []
    keys = [k for n, k, _ in VERDICTS if n in TRIO_OF]
    for v in VENDORS:
        rs = X.G[(v, "explicit-grader")]
        if not rs:
            res["grader"][v] = dict(status=NOT_YET)
            rows.append([v, NOT_YET, "", ""])
            continue
        first = have = 0
        for r in rs:
            gc = r["led"].get("grader_calls")
            if isinstance(gc, list) and gc and isinstance(gc[0], dict) and all(k in gc[0] for _, k, _ in VERDICTS):
                have += 1
                first += all(passes(gc[0][k]) for k in keys)
        d = dict(runs=len(rs), all_three_first_call=first if have == len(rs) else None,
                 all_three_final=sum(r["tp"][TRIO] for r in rs), status=X.label(v, "explicit-grader") or "complete")
        res["grader"][v] = d
        rows.append([v, len(rs), "not available in the ledger" if d["all_three_first_call"] is None
                     else d["all_three_first_call"], d["all_three_final"]])
    tabs.append((f"Source: as Section 8. {note}Rules stated, grader: runs passing all three at the first grader call "
                 "(where the ledger holds each call's verdicts) and in the graded answer.",
                 table(["agent", "runs", "all three at first call", "all three final"], rows)))
    # ---- floor difficulty (Section 13)
    imp = defaultdict(list)
    for r in X.runs:
        if r["cell"] in CELLS[:2]:
            imp[r["fid"]].append(r)
    res["difficulty"], rows = {}, []
    for gname in ["2-3", "4-5", "6+", "all"]:
        fl = [f for f in sorted(imp) if gname == "all" or X.inst[f]["group"] == gname]
        d = trio_counts(r["tp"] for f in fl for r in imp[f])
        d.update(floors=len(fl), floors_no_pass=sum(not any(r["tp"][TRIO] for r in imp[f]) for f in fl),
                 floors_every_run_passes=sum(all(r["tp"][TRIO] for r in imp[f]) for f in fl))
        res["difficulty"][gname] = d
        rows.append([gname, len(fl), d["n"], f"{d[TRIO]} ({fp(pct(d[TRIO], d['n']))})",
                     f"{d['all four']} ({fp(pct(d['all four'], d['n']))})", d["floors_no_pass"],
                     d["floors_every_run_passes"]])
    tabs.append((f"Source: as Section 13. {note}Rules unstated (both conditions, every agent): per size group, runs "
                 "passing all three and all four (per cent of runs), floors where no run passes all three and where "
                 "every run passes all three.",
                 table(["size group", "floors", "runs", TRIO, "all four", "floors no run passes all three",
                        "floors every run passes all three"], rows)))
    # ---- with and without the fallback floors (Section 14) and the safety-stop runs (Section 15)
    res["fallback_sensitivity"], res["safety_stops"], rows = {}, {}, []
    for c in CELLS:
        rs = X.G[("claude", c)]
        if not rs:
            continue
        d = {}
        for nm, sub in (("with", rs), ("without", [r for r in rs if r["fid"] not in FALLBACK_FLOORS])):
            d[nm] = rate_kn([r["tp"][TRIO] for r in sub])
            rows.append(["floors 44375, 47409", "claude", X.mark("claude", c), nm, len(sub), fmt_kn(d[nm])])
        res["fallback_sensitivity"][c] = d
    events = {(e["agent"], e["cell"], int(e["floor"])): e
              for e in (rd(STATED / "run-events.jsonl") or [])} if X.stated_present else {}
    for c in STATED_CELLS:
        for v in VENDORS:
            rs = X.G[(v, c)]
            if not rs or any((v, c, r["fid"]) not in events for r in rs):
                continue
            stop = [r for r in rs if events[(v, c, r["fid"])]["safeguard_stops"] > 0]
            d = {}
            for nm, sub in (("with", rs), ("without", [r for r in rs if r not in stop])):
                d[nm] = rate_kn([r["tp"][TRIO] for r in sub])
                rows.append(["runs with a safety stop", v, X.mark(v, c), nm, len(sub), fmt_kn(d[nm])])
            res["safety_stops"][f"{v}|{c}"] = d
    tabs.append((f"Source: as Sections 14 and 15. {note}Pass rate of all three with and without floors 44375 and "
                 "47409 (every Claude condition) and with and without the runs in which the safety classifier stopped "
                 "a response (the conditions with the rules stated); entries as in Section 2.",
                 table(["left out", "agent", "condition", "with or without", "runs", TRIO], rows)))
    # ---- round 1 plans graded under freeze 16 beside round 2 (Section 17)
    R1 = round1(X)
    res["two_rounds"], rows = {}, []
    for v, c, _ in ROUND1:
        r2 = X.G[(v, c)]
        r1f, r2f = {x["fid"] for x in R1[(v, c)]}, {r["fid"] for r in r2}
        sets = [("all floors", R1[(v, c)], r2), ("shared floors", [r for r in R1[(v, c)] if r["fid"] in r2f],
                                                  [r for r in r2 if r["fid"] in r1f])]
        if (v, c) == ("claude", "explicit-once"):
            sets.append((WITHOUT, [r for r in R1[(v, c)] if r["fid"] not in FALLBACK1], None))
        if c == "explicit-grader":
            sets.append(("30 floors of block 1", [r for r in R1[(v, c)] if r["fid"] in set(X.F30)],
                         [r for r in r2 if r["fid"] in set(X.F30)]))
        for lab, a, b in sets:
            d = dict(round1=trio_counts(r["tp"] for r in a), round1_rate=rate_kn([r["tp"][TRIO] for r in a]),
                     round2=trio_counts(r["tp"] for r in b) if b else None)
            res["two_rounds"].setdefault(f"{v}|{c}", {})[lab] = d
            rows.append([v, X.mark(v, c) if c == "explicit-once" else c, lab, d["round1"]["n"],
                         fmt_kn(d["round1_rate"]), d["round1"]["all four"]]
                        + ([d["round2"]["n"], d["round2"][TRIO], d["round2"]["all four"]] if b else ["-"] * 3))
    tabs.append((f"Source: as Section 17. {note}Round 1 plans (the first rule set stated, freeze 13) graded again "
                 "under freeze 18 and round 2 runs (rule set v2 stated), runs passing all three and all four, on the "
                 "floor sets of Section 17 and, for the grader condition, on the 30 floors of block 1; the round 1 "
                 "all-three entry as in Section 2.",
                 table(["agent", "condition", "floors", "round 1 runs", "round 1 under v2: all three",
                        "round 1 under v2: all four", "round 2 runs", "round 2: all three", "round 2: all four"],
                       rows)))
    return res, tabs


# ------------------------------------------------------------------ 19. the two rounds paired by floor
# The live copy of the comparisons of records/benchmark-studies/first-round-per-rule-paired-2026-12-01 (paired.py
# there is the record's frozen copy). Its bootstrap is that of f13/core.py, seed 20261123 (agent judgment: the
# record's seed, so that this section reproduces the record's numbers), not the SEED of the sections above.
P_SEED = 20261123
_PIDX = {}
P_KINDS = {"U once": ("unstated", "implicit-once"), "U tools": ("unstated", "implicit-tools"),
           "R1 once": ("round 1", "explicit-once"), "R1 grader": ("round 1", "explicit-grader"),
           "R2 once": ("round 2", "explicit-once"), "R2 grader": ("round 2", "explicit-grader")}
P_FAMILIES = [("one attempt", "U once", "R1 once", "R2 once", None),
              ("grader, block 1", "U tools", "R1 grader", "R2 grader", "F30")]
P_B1 = [("a", "U once", "R1 once", None), ("b", "U tools", "R1 grader", "F30"), ("c", "U once", "R1 grader", "F30")]


def p_draws(n):
    """Floor resampling indices of f13/core.py: NBOOT draws of n floors with replacement, seed P_SEED."""
    if n not in _PIDX:
        _PIDX[n] = np.random.default_rng(P_SEED).integers(0, n, (NBOOT, n))
    return _PIDX[n]


def p_boot_ratio(nA, dA, nB, dB):
    """B minus A, ratio of sums over the same floors, resampled together (percentage points)."""
    nA, dA, nB, dB = (np.asarray(x, float) for x in (nA, dA, nB, dB))
    if dA.sum() == 0 or dB.sum() == 0:
        return dict(a=None, b=None, d=None, lo=None, hi=None)
    idx = p_draws(len(nA))
    with np.errstate(invalid="ignore", divide="ignore"):
        b = nB[idx].sum(1) / dB[idx].sum(1) - nA[idx].sum(1) / dA[idx].sum(1)
    lo, hi = _ci(b)
    a_, b_ = nA.sum() / dA.sum(), nB.sum() / dB.sum()
    return dict(a=round(100 * a_, 1), b=round(100 * b_, 1), d=round(100 * (b_ - a_), 1) + 0.0, lo=lo, hi=hi)


def p_boot_mean(a, b):
    """B minus A of per-floor values (same floors), the draws above, in the values' own unit."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if not len(a):
        return dict(a=None, b=None, d=None, lo=None, hi=None)
    lo, hi = np.percentile(b[p_draws(len(a))].mean(1) - a[p_draws(len(a))].mean(1), [2.5, 97.5])
    return dict(a=round(float(a.mean()), 2), b=round(float(b.mean()), 2), d=round(float(b.mean() - a.mean()), 2) + 0.0,
                lo=round(float(lo), 2) + 0.0, hi=round(float(hi), 2) + 0.0)


def p_excl0(x):
    return x["lo"] is not None and (x["lo"] > 0 or x["hi"] < 0)


def p_status(r, sid):
    return (r["st"].get(sid) or {}).get("status")


def p_fail(r, sid):
    return 1.0 if p_status(r, sid) == "fail" else 0.0  # a skipped rule was not reached: not failed (rule_fails)


def p_gcount(r, ids):
    ok = chk = 0
    for sid in ids:
        s = p_status(r, sid)
        if s in ("pass", "fail", "skip"):
            chk += 1
            ok += s != "fail"
    return ok, chk


def p_pair(A, B, floors=None):
    """Floors where both kinds have a valid plan."""
    return sorted(f for f in A if f in B and A[f]["valid"] and B[f]["valid"] and (floors is None or f in floors))


def p_units(rows):
    """Unit scores with both corrections per (agent, cell, floor); rows with an error are left out."""
    out = defaultdict(list)
    for u in rows or []:
        if "error" in u:
            continue
        out[(u.get("agent") or col_key(u["column"])[0], u["column"].split("|")[1], int(u["floor"]))].append(
            float(u["score"]))
    return out


def s_paired(X):
    """Round 1 (first rule set stated), round 2 (rule set v2 stated) and the plans with the rules unstated, paired by
    floor: pooled rule-check pass rates per group of rules, the unit score, per-rule counts and Claude's survivors."""
    R1 = round1(X)
    marks = {k: v[0] for k, v in json.loads((F1 / "marks.json").read_text(encoding="utf-8")).items()
             if not k.startswith("_")}
    rules = [s for s, t, ty in X.meta if t in (1, 2, 3, 4) and ty == "rule"]
    members = {m: [s for s in rules if marks[s] == m] for m in MARKS}
    # The rules not stated in round 1 split by the source of the rule (tier 4 = the architects' rules, written from
    # the reviews; tiers 1 to 3 = the law, practice and the published standards): two groups beside the three marks.
    tier = {s: t for s, t, ty in X.meta}
    ns = MARKS[-1]
    pgroups = dict(members)
    pgroups[f"{ns}, written from reviews"] = [s for s in members[ns] if tier[s] == 4]
    pgroups[f"{ns}, from the law, practice and the published standards"] = [s for s in members[ns] if tier[s] in (1, 2, 3)]
    flo = {None: None, "F30": set(X.F30)}
    kind = {}
    for v in VENDORS:
        for k, (src, c) in P_KINDS.items():
            rs = (R1.get((v, c), []) if src == "round 1" else X.E[(v, c)] if src == "unstated"
                  else X.G[(v, c)])
            kind[(v, k)] = {r["fid"]: r for r in rs}
    scores = {"unstated": p_units(X.units["earlier"]), "round 1": p_units(X.units["round1"]),
              "round 2": p_units(X.units["stated"] if X.stated_present else None)}

    def status(v, ks):
        lab = [(X.labelE if P_KINDS[k][0] == "unstated" else X.label)(v, P_KINDS[k][1]) for k in ks
               if P_KINDS[k][0] != "round 1"]
        return next((x for x in lab if x), "complete")

    src = (f"{rel(F18)}/grades-round1.jsonl.gz, grades-earlier.jsonl.gz and grades-stated.jsonl.gz (statuses and unit "
           f"rows under freeze 18); {rel(F1)}/ (round 1: regraded ledgers, marks.json); "
           f"{rel(A)}/ (unstated, the earlier request); {sref()} "
           "(round 2)")
    res = dict(record="records/benchmark-studies/first-round-per-rule-paired-2026-12-01", seed=P_SEED, draws=NBOOT,
               groups={m: len(ids) for m, ids in members.items()}, pass_rates=[], unit_score=[], rule_counts=[])
    prow, srow, crow = [], [], []
    for v in VENDORS:
        for fam, ku, k1, k2, fl in P_FAMILIES:
            for ka, kb in ((ku, k1), (ku, k2), (k1, k2)):
                A_, B_ = kind[(v, ka)], kind[(v, kb)]
                fs = p_pair(A_, B_, flo[fl])
                stat = status(v, (ka, kb))
                for m in pgroups:
                    ca = [p_gcount(A_[f], pgroups[m]) for f in fs]
                    cb = [p_gcount(B_[f], pgroups[m]) for f in fs]
                    x = p_boot_ratio([c[0] for c in ca], [c[1] for c in ca], [c[0] for c in cb], [c[1] for c in cb])
                    res["pass_rates"].append(dict(agent=v, family=fam, A=ka, B=kb, group=m, n=len(fs), status=stat, **x))
                    prow.append([v, fam, f"{ka} to {kb}", f"{m} ({len(pgroups[m])})", len(fs), fp(x["a"]), fp(x["b"]),
                                 fdiff(x), stat])
                (sa, ca_), (sb, cb_) = (scores[P_KINDS[ka][0]], P_KINDS[ka][1]), (scores[P_KINDS[kb][0]], P_KINDS[kb][1])
                ffs = sorted(f for (vv, cc, f) in sa if vv == v and cc == ca_ and (v, cb_, f) in sb
                             and (flo[fl] is None or f in flo[fl]))
                x = p_boot_mean([st.mean(sa[(v, ca_, f)]) for f in ffs], [st.mean(sb[(v, cb_, f)]) for f in ffs])
                ua = [s for f in ffs for s in sa[(v, ca_, f)]]
                ub = [s for f in ffs for s in sb[(v, cb_, f)]]
                d = dict(agent=v, family=fam, A=ka, B=kb, n=len(ffs), units_a=len(ua), units_b=len(ub),
                         unit_mean_a=round(st.mean(ua), 2) if ua else None,
                         unit_mean_b=round(st.mean(ub), 2) if ub else None, status=stat, **x)
                res["unit_score"].append(d)
                srow.append([v, fam, f"{ka} to {kb}", len(ffs), f"{len(ua)} / {len(ub)}", fp(d["unit_mean_a"], 2),
                             fp(d["unit_mean_b"], 2), fp(x["a"], 2), fp(x["b"], 2),
                             "-" if x["d"] is None else f"{x['d']:+.2f} [{x['lo']:.2f}, {x['hi']:.2f}]", stat])
        for cid, ka, kb, fl in P_B1:
            A_, B_ = kind[(v, ka)], kind[(v, kb)]
            fs = p_pair(A_, B_, flo[fl])
            for m in MARKS:
                xs = [p_boot_ratio([p_fail(A_[f], s) for f in fs], [1] * len(fs), [p_fail(B_[f], s) for f in fs],
                                   [1] * len(fs)) for s in members[m]]
                d = dict(agent=v, comp=cid, A=ka, B=kb, mark=m, n=len(fs), rules=len(xs),
                         up=sum(p_excl0(x) and x["d"] > 0 for x in xs), down=sum(p_excl0(x) and x["d"] < 0 for x in xs),
                         zero=sum(not p_excl0(x) for x in xs))
                res["rule_counts"].append(d)
                crow.append([v, f"({cid}) {ka} to {kb}", m, d["rules"], d["up"], d["down"], d["zero"], len(fs)])
    # Claude's round 2 one attempt: which floors left no valid plan, by size group
    c2 = X.G[("claude", "explicit-once")]
    ran = {r["fid"] for r in c2}
    grp = lambda f: X.inst[f]["group"]
    sets = {"floors of the cell": X.F90, "run": sorted(ran), "valid plan": [r["fid"] for r in c2 if r["valid"]],
            "no valid plan": [r["fid"] for r in c2 if not r["valid"]], "not yet run": sorted(set(X.F90) - ran)}
    groups = ["2-3", "4-5", "6+"]
    res["claude_round2_once"] = dict(status=X.label("claude", "explicit-once") or "complete", runs=len(c2),
                                     by_group={k: {g: sum(grp(f) == g for f in fs) for g in groups}
                                               for k, fs in sets.items()},
                                     no_valid_plan=[dict(fid=r["fid"], why=r["invalid"], group=grp(r["fid"]),
                                                         block=r["block"]) for r in c2 if not r["valid"]])
    grow = [[k] + [res["claude_round2_once"]["by_group"][k][g] for g in groups] + [len(fs)] for k, fs in sets.items()]
    nv = ", ".join(f"{x['fid']} ({x['why']}, {x['group']})" for x in res["claude_round2_once"]["no_valid_plan"])
    kinds_note = ("Kinds of plan: U = rules unstated (implicit-once, implicit-tools; the plans of the earlier "
                  "request, not the freeze-17 batch, since the unit score and the pairing with round 1 exist for "
                  "those plans only); R1 = round 1, the first rule set "
                  "stated (freeze 13), graded under rule set v2 (Section 17); R2 = round 2, rule set v2 stated. Every "
                  "comparison is paired on the floors where both kinds have a valid plan (n floors); the grader family "
                  "uses the 30 floors of block 1. Intervals: floor-resampling bootstrap of f13/core.py, "
                  f"{NBOOT} draws, seed {P_SEED}, both sides resampled together; difference = second minus first. "
                  "status: 'provisional' when a round 2 or unstated cell of the comparison holds fewer runs than its "
                  "block cap. ")
    tabs = [(f"Source: {src}. {kinds_note}Pooled rule-check pass rate per group of rules (marks.json: stated, partly, "
             "not stated in round 1): rule checks not failed / rule checks (status pass, fail or skip; a rule skipped "
             "because an earlier law check failed is not a failure), summed over the paired floors, per cent.",
             table(["agent", "family", "comparison", "group (rules)", "n floors", "first %", "second %",
                    "difference [95% CI]", "status"], prow)),
            (f"Source: {src}. {kinds_note}The architects' unit score with both corrections, paired by floor: per "
             "floor the mean score of the plan's units; unit means pool the units of the paired floors; difference and "
             "interval on the floor means, in unit-score points.",
             table(["agent", "family", "comparison", "n floors", "units first / second", "unit mean first",
                    "unit mean second", "floor mean first", "floor mean second", "difference [95% CI]", "status"],
                   srow)),
            (f"Source: {src}. {kinds_note}Per rule, failure rate per plan (valid plans in which the rule fails / "
             "paired valid plans; a skipped rule is not a failure), round 1 against unstated: rules whose 95 per cent interval lies above "
             "zero (up: fail more often in round 1 plans), below zero (down) or holds zero, per mark. No correction "
             "for the number of rules tested.",
             table(["agent", "comparison", "mark", "rules", "up", "down", "holds zero", "n floors"], crow)),
            (f"Source: {sref()}; size groups from {rel(INSTANCES)}/manifest.json. Claude, round 2 one attempt "
             f"({res['claude_round2_once']['status']}): floors of the cell by size group; floors without a valid plan: "
             f"{nv or 'none'}.",
             table(["floors", "2-3", "4-5", "6+", "all"], grow))]
    return res, tabs


# ------------------------------------------------------------------ 20. the strict reading
def strict_counts(rows):
    """Floors (plans) that break no rule of a source over a list of dicts that carry a strict reading."""
    rows = list(rows)
    return dict(n=len(rows), **{k: int(sum(r["strict"][k] for r in rows)) for k in STRICT})


def s_strict(X):
    """The strict reading of Section 5.3 and Table F22: a plan that breaks no rule of a source at all, the two
    door-width rules (level reported) and a rule not reached (status skip) included. It is not a verdict."""
    res, tabs = {}, []
    note = ("strict reading: a valid plan in which no statement of type rule of the source has status fail or "
            "skip, whatever the level of the rule (the two door-width rules, which fail no verdict, count here); "
            "an invalid run fails. It measures how fully a plan meets a stated list and is not a verdict. ")
    heads = list(STRICT)
    res["built"], rows = {}, []
    for name, F in (("150 floors", X.F150), ("90 shared floors", X.F90), ("30 floors of block 1", X.F30)):
        d = strict_counts(X.built[f] for f in F if f in X.built)
        res["built"][name] = d
        rows.append([name, d["n"]] + [d[k] for k in heads])
    tabs.append((f"Source: {rel(F18)}/grades-built.jsonl.gz. {note}Built plans: floors passing, on the floor sets of "
                 "Section 3.", table(["floor set", "floors"] + heads, rows)))
    res["agents"], rows = {}, []
    for setname, F, cells in (("cell floors", None, CELLS), ("90 shared floors", X.F90, CELLS[:3]),
                              ("30 floors of block 1", X.F30, CELLS)):
        out = res["agents"].setdefault(setname, {})
        for v in VENDORS:
            for c in cells:
                rs = [r for r in X.G[(v, c)] if F is None or r["fid"] in set(F)]
                if not rs:
                    out[f"{v}|{c}"] = dict(status=NOT_YET)
                    rows.append([setname, v, c, NOT_YET] + [""] * len(heads))
                    continue
                d = dict(strict_counts(rs), status=X.label(v, c) or "complete")
                out[f"{v}|{c}"] = d
                rows.append([setname, v, X.mark(v, c), d["n"]] + [d[k] for k in heads])
    tabs.append((f"Source: as Section 2. {note}Rules unstated (the freeze-17 batch) and rules stated, per agent and "
                 "condition on the floor sets of Section 2.",
                 table(["floor set", "agent", "condition", "runs"] + heads, rows)))
    R1 = round1(X)
    res["earlier_and_round_1"], rows = {}, []
    for v in VENDORS:
        for kind, c, rs in ([("unstated, earlier request", c, X.E[(v, c)]) for c in UNSTATED_CELLS]
                            + [("round 1", c, R1.get((v, c), [])) for c in STATED_CELLS]):
            F = X.F30 if c == "explicit-grader" else X.F90
            rs = [r for r in rs if r["fid"] in set(F)]
            if not rs:
                continue
            d = strict_counts(rs)
            res["earlier_and_round_1"][f"{v}|{kind}|{c}"] = d
            rows.append([v, kind, c, "30 floors of block 1" if F is X.F30 else "90 shared floors", d["n"]]
                        + [d[k] for k in heads])
    tabs.append((f"Source: {rel(F18)}/grades-earlier.jsonl.gz and grades-round1.jsonl.gz. {note}The plans of the "
                 "earlier request with the rules unstated and the round 1 plans (the first rule set stated, freeze "
                 "13) graded under rule set v2, on the floor sets in which a plan of that condition exists.",
                 table(["agent", "plans", "condition", "floors", "runs"] + heads, rows)))
    return res, tabs


# ------------------------------------------------------------------ 21. the practice threshold
THRESHOLDS = (2, 3, 4)


def broken_limits(r):
    """Distinct practice rules (tier 2, type rule) with status fail in a plan: the count the practice verdict reads."""
    return len({s for s, v in r["st"].items() if v["tier"] == 2 and v["type"] == "rule" and v["status"] == "fail"})


def threshold_counts(rs, k):
    """(practice, all three) passes of the valid plans of rs when a plan fails practice at k broken limits; an
    invalid run fails."""
    p = a = 0
    for r in rs:
        if not r["valid"]:
            continue
        ok = broken_limits(r) < k
        p += ok
        a += ok and r["tp"]["law"] and r["tp"]["architects"]
    return p, a


def s_threshold(X):
    """Table F23: the practice verdict fails a plan at three broken limits (clause:V2-VERDICT-PRACTICE); the same
    plans counted at two and at four. At three the counts must equal the stored verdicts (asserted)."""
    F90 = set(X.F90)
    sets = [("Built plans", "the 90 shared floors", [X.built[f] for f in X.F90])]
    for v in VENDORS:
        for lab, c in (("rules unstated, one attempt", "implicit-once"), ("rules unstated, own tools", "implicit-tools"),
                       ("rule set v2 stated, one attempt", "explicit-once")):
            sets.append((v.capitalize(), lab, [r for r in X.G[(v, c)] if r["fid"] in F90]))
    res, rows = {}, []
    for who, cond, rs in sets:
        cells = {k: threshold_counts(rs, k) for k in THRESHOLDS}
        assert cells[3][0] == sum(r["tp"]["practice"] for r in rs), (who, cond)
        assert cells[3][1] == sum(r["tp"][TRIO] for r in rs), (who, cond)
        res[f"{who}|{cond}"] = dict(runs=len(rs), **{f"k{k}": dict(practice=p, all_three=a) for k, (p, a) in cells.items()})
        rows.append([who, cond, len(rs)] + [f"{p} / {a}" for p, a in cells.values()])
    return res, [(f"Source: {rel(F18)}/grades-built.jsonl.gz and the grades of every agent and condition (as Section "
                  "2). Floors of the 90 shared floors whose plan passes practice / all three of law, practice and "
                  "architects when a plan fails practice at 2, 3 or 4 distinct broken practice limits (the practice "
                  "rules of tier 2, type rule, with status fail); 3 is the verdict of rule set v2 "
                  "(clause:V2-VERDICT-PRACTICE). One attempt unless own tools are named. An invalid run fails.",
                  table(["plans", "condition", "runs", "2 limits", "3 limits", "4 limits"], rows))]


SECTIONS = [("runs", "1. Runs per agent and condition", s_runs),
            ("pass_rates", "2. Pass rates per verdict", s_pass),
            ("built", "3. The built plans", s_built),
            ("changes", "4. Changes between conditions on shared floors", s_changes),
            ("statement_rates", "5. Failure rates per statement", s_statements),
            ("tier3_bedroom", "6. Tier 3 and the bedroom entry", s_tier3),
            ("first_failures", "7. First failing statement per verdict", s_first),
            ("grader", "8. The grader condition", s_grader),
            ("cost", "9. Time and tokens", s_cost),
            ("unit_score", "10. The architects' unit score", s_score),
            ("ratings", "11. The first author's ratings", s_ratings),
            ("freeze13_stored", "12. The first rule set on the same runs", s_f13),
            ("difficulty", "13. Floor difficulty", s_difficulty),
            ("fallback_sensitivity", "14. Sensitivity: the two Claude runs with a model fallback", s_fallback),
            ("safety_stops", "15. Runs with a safety stop", s_safety),
            ("stating_shared_floors", "16. Stating the rules on the shared floors", s_shared),
            ("two_rounds", "17. Two rounds", s_rounds),
            ("all_three", "18. All three of law, practice and architects", s_three),
            ("paired_rounds", "19. The two rounds and the unstated plans paired by floor", s_paired),
            ("strict_reading", "20. Plans that break no rule of a source (the strict reading)", s_strict),
            ("practice_threshold", "21. The practice verdict at two, three and four broken limits", s_threshold)]


def main():
    X = Data()
    out = {"seed": SEED, "draws": NBOOT, "stated_record": rel(STATED) if X.stated_present else NOT_YET,
           "unstated_record": rel(F17), "unstated_grades": rel(F18), "earlier_request_record": rel(A),
           "runs_per_cell": {f"{v}|{c}": len(rs) for (v, c), rs in X.G.items()},
           "runs_per_cell_earlier_request": {f"{v}|{c}": len(rs) for (v, c), rs in X.E.items()}}
    sections = []
    for key, title, fn in SECTIONS:
        out[key], t = fn(X)
        sections.append((title, t))
    waiting = [f"{v}|{c}" for (v, c), rs in X.G.items() if not rs]
    head = ("# Freeze-16 core numbers\n\n"
            "Generated by core.py in this folder (`python -E -B papers/paper2/f16/core.py`); do not edit by hand. "
            "Inputs: the records under records/benchmark-studies/ named in each table's source line and "
            "benchmark/instances/rerun150/manifest.json. The conditions with the rules unstated are the freeze-17 "
            f"batch ({rel(F17)}; grades {rel(F18)}), the result of record by author decision of 2026-12-03; the "
            f"earlier request with the rules unstated ({rel(A)}) is read only by the tables whose caption says so: "
            "those that pair those plans with round 1, read the first rule set's verdicts or read the unit score, "
            "inputs that exist for the earlier request's plans only.\n\n"
            f"Every verdict, statement status, unit row and plan validity is read from the freeze-18 grades of every "
            f"stored plan ({rel(F18)}); the ledgers give run facts only (time-out, plan found, time, tokens, grader "
            "calls). Verdicts of rule set v2 under instrument freeze 18, each by its clause: law (tier 1, `verdict`, "
            "clause:V2-VERDICT-LAW; the two door-width rules, of level reported, fail no verdict), practice (tier 2, "
            "`practice_verdict`, clause:V2-VERDICT-PRACTICE; a plan fails it when it breaks 3 or more distinct "
            "practice rules), standards (tier 3, `preference_verdict`), architects (tier 4, `architect_verdict`, "
            "clause:V2-VERDICT-ARCHITECTS; a unit with a death cut of the architects' unit score fails it); "
            "all three = law, practice and architects pass together (clause:V2-ALL-THREE, `tables.all_three`); "
            "all four = the four pass together. The first rule set's own three verdicts (Section 12, round 1 'own "
            "rules') are the stored ones of that rule set. Section 20 gives the strict reading (a plan that breaks no "
            "rule of a source), which is not a verdict.\n\n"
            "Statistical unit: the floor. Every agent ran each floor at most once per condition; blocks are the "
            "disjoint 30-floor blocks of the manifest order. Intervals are floor-resampling bootstrap 95 per cent "
            f"intervals ({NBOOT} draws, seed {SEED}; agent judgment carried from f13/core.py), resampling the "
            "floors of a comparison together; Wilson intervals stand beside single rates.\n\n"
            "Record of the batch with the rules stated: "
            + (f"{rel(STATED)}." if X.stated_present else f"{sref()}.")
            + f" Conditions with no runs recorded: {', '.join(waiting) or 'none'}. A condition with fewer runs than "
            "its block cap is marked provisional in every table.\n")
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
