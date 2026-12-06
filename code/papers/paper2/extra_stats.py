"""Supplementary statistics for paper2/draft.md, from the committed run files and the archive.

Usage, from the repository root (the worktree or the main checkout):

    python -E paper2/extra_stats.py [--archive <dir>] [--stdout]

Writes paper2/extra_stats.md. Deterministic: every bootstrap draws from one numpy generator
seeded 20261027, and two runs write byte-identical files.

Inputs
    records/frontier-v1/full/results.jsonl.gz      600 rows of the full frontier run
    records/frontier-v1/full/results-tu2.jsonl.gz  300 tup rows and 1 trial tu row, joined
                                                        by run key as tables.load() does
    benchmark/instances/full_sample.json  75 floors, size strata, available counts
    benchmark/instances/<floor>_<condition>.json  outline, programme, cores
    benchmark/answers/<floor>.json        built layouts (grade.answer_to_output)
    benchmark/grade.py, distribution/signals.py  grader and held-out signals
    paper2/tables.py                                    loading, pass definitions, T8 predicates
    archive (git-ignored; default <checkout>/data/probes-archive/full-run/tools/probes/frontier/
    v1/harness/runs/full, found as in tables.archive_root(); --archive names that full/ folder):
        graded/<floor>_<condition>_rules_<model>_<mode>_s1_grade.json and _output.json
        <model>/<floor>_<condition>_tu_s1.json.calls.jsonl  one line per grader call
        opus-limit/, sonnet-limit/                      struck runs
        ledger.jsonl                                    one line per run
    tup archive (git-ignored; <checkout>/data/probes-archive/full-tu2/tools/probes/frontier/v1/
    harness/runs/full-tu2): the same layout for the tup rows and the trial tu row. Every row's
    grade_record and output resolve through tables.run_file (absolute, or the first archive
    holding the relative path).

Definitions
    cell        (model, mode): zs, tu (October), tup (November, practice in the stop), per
                model; 150 runs each.
    grader pass graded_verdict == "PASS"; strict pass verdict == "PASS" (tables.py). A run with
                no grade record (output-cap termination, no layout) fails in both.
    S1          fail = grade-record check status "fail"; evaluated = status "pass" or "fail"
                ("n/a", "skip", "ungraded" are not evaluated). Reach = graded PASS, or a graded
                first failure at or after the check in LADDER order; a run with no grade record
                reaches parse only.
    S2          sample rate = passes / 150. Weighted rate = sum over strata g of
                (available_g / 316) * (passes in g / runs in g). Interval: 2.5 and 97.5
                percentiles of B = 10000 bootstrap replicates that resample the 25 floors of
                each stratum with replacement, each floor carrying both its runs.
    S3          subsets mirror full/distance.py: "graded PASS" (graded_verdict == "PASS") and
                "all parseable" (parse_ok). Signals per layout from signals.signals on the saved
                _output.json; a layout whose signals raise is excluded, as score.py excludes it.
                Built signals per (floor, condition) from grade.answer_to_output of the built
                answer. Difference = layout share - built share of the same floor and
                condition, in percentage points of plate area; total = public + in-unit.
                Interval: the same floor-cluster stratified bootstrap (floors without a layout in
                the subset are drawn and contribute nothing). Unit net-area deviation = net /
                target - 1 per unit (net from signals, target from the instance programme),
                pooled over the units of the subset; units with no programme index are skipped.
    S4          call k = line k of the calls.jsonl; a run's verdict at call k is PASS when any
                of its calls 1..k returned "PASS". Denominator: the 150 runs of the cell. For
                tup, the both-tier trajectory counts a call whose verdict and practice_verdict
                are both "PASS" (the selfgrade's practice verdict, at the graded rate 0.02).
    S5          runs with graded first failure "programme"; the programme check is rerun on the
                saved output with its problem list untruncated (the stored detail lists six).
    S6          graded PASS runs whose tiling detail contains "sensitivity 0.98: fail".
    S7          tables.py T8 predicates: an entrance door touches a corridor when its segment
                lies within 0.1 m of the corridor boundary (seg_poly_dist), also given at 0.05 m
                and per connected corridor (pieces within 0.05 m of each other joined);
                a balcony is off the outline when poly_poly_dist(balcony, outline) > 0.05 m.
                Polygons given as {exterior, holes} are read by their exterior ring. The same
                predicates run on the 150 built layouts; a built entrance door is a polygon, so
                its distance is poly_poly_dist. (b) is also given at 0.10 m and 0.50 m.
    S8          median and interquartile range by numpy percentile (linear), over the 150 rows.
    S10         grade.evaluate on json.dumps(grade.answer_to_output(answer, condition)), as
                grade.py --built grades, without file output; practice verdict at the graded
                rate (grade.PRACTICE_RATE) and at 0.05 (practice_by_rate). Door-width exempt
                code pass: every check except entrance door width and room door width has
                status pass or n/a.
    S11         the practice list of each grade record (and of each built evaluate), at the
                graded rate 0.02; P1 to P12 number grade.PRACTICE in order. First failing rule:
                the first entry with status "fail". Every failing rule: each entry with status
                "fail", once per run. Rule 10 of circulation (2026-11-07): a circulation entry
                with status "fail" whose graded part (the detail before "outside the graded
                level") names a bathroom "reached only through the kitchen".
    S12         practice_values units of each grade record (and built evaluate): a unit breaks
                "corner" when corner is False, "living R1" when living_r1 < grade.LIVING_R1,
                "kitchen attached" when kitchen_attached is False (grade.reported_tail); units
                whose value is None (no living room, no kitchen) are not counted.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tables as T  # noqa: E402

ROOT = T.ROOT
BENCH, RECORDS = T.BENCH, T.RECORDS
OUT = HERE / "extra_stats.md"
sys.path.insert(0, str(BENCH / "distribution"))
import signals as S  # noqa: E402

G = S.grade_module()
SEED = 20261027
B = 10000
CELLS = [(m, mo) for m in T.MODELS for mo in T.MODES]
DOOR_WIDTH = {"entrance door width", "room door width"}
HIGHLIGHT = {"corridor width", "entrance door width", "escape length", "exit count"}


def cname(m, mo):
    return f"{T.MODEL_NAME[m]} {T.MODE_NAME[mo]}"


def f2(x):
    s = f"{x:.2f}"
    return "0.00" if s == "-0.00" else s


def f1(x):
    s = f"{x:.1f}"
    return "0.0" if s == "-0.0" else s


def ring(p):
    return p["exterior"] if isinstance(p, dict) else p


class Boot:
    """Stratified floor-cluster bootstrap. One draw matrix per stratum, shared by every
    statistic (common random numbers), from one generator seeded SEED."""

    def __init__(self, sample):
        rng = np.random.default_rng(SEED)
        self.floors = {g: sorted(sample["strata"][g]["floors"]) for g in T.GROUPS}
        self.idx = {g: rng.integers(0, len(self.floors[g]), size=(B, len(self.floors[g])))
                    for g in T.GROUPS}

    def per_floor(self, g, values):
        """values: floor_id -> list of numbers; returns (sum, count) arrays over the stratum."""
        fl = self.floors[g]
        s = np.array([sum(values.get(f, [])) for f in fl], dtype=float)
        n = np.array([len(values.get(f, [])) for f in fl], dtype=float)
        return s, n

    def mean(self, values):
        """Replicates of the pooled mean of all values (floor_id -> list)."""
        tot = np.zeros(B)
        cnt = np.zeros(B)
        for g in T.GROUPS:
            s, n = self.per_floor(g, values)
            tot += s[self.idx[g]].sum(1)
            cnt += n[self.idx[g]].sum(1)
        with np.errstate(invalid="ignore", divide="ignore"):
            return tot / cnt

    def weighted(self, values, weights):
        """Replicates of sum_g w_g * (stratum mean)."""
        out = np.zeros(B)
        for g in T.GROUPS:
            s, n = self.per_floor(g, values)
            out += weights[g] * s[self.idx[g]].sum(1) / n[self.idx[g]].sum(1)
        return out


def interval(reps):
    reps = reps[np.isfinite(reps)]
    lo, hi = np.percentile(reps, [2.5, 97.5])
    return float(lo), float(hi)


class Runs:
    """The joined run rows (tables.load), each keyed (floor, condition, model, mode), with its
    grade record and saved output located in the archive, and the instances read on demand.
    The one loader for extra_stats.py."""

    def __init__(self, archive: Path):
        self.rows, self.sample, self.dist = T.load()
        self.have = archive.is_dir()
        self._insts = {}
        self.recs, self.outs = {}, {}
        for r in self.rows:
            key = (r["floor_id"], r["condition"], r["model"], r["mode"])
            r["key"] = key
            if self.have and r.get("grade_record"):
                p = T.run_file(r["grade_record"])
                self.recs[key] = json.loads(p.read_text(encoding="utf-8"))
                self.outs[key] = p.with_name(p.name.replace("_grade.json", "_output.json"))

    def inst(self, fid, cond):
        if (fid, cond) not in self._insts:
            self._insts[(fid, cond)] = json.loads(
                (BENCH / "instances" / f"{fid}_{cond}.json").read_text(encoding="utf-8"))
        return self._insts[(fid, cond)]

    def output(self, key):
        """The saved layout of a run, parsed as the grader parses it."""
        return G.first_json(self.outs[key].read_text(encoding="utf-8"))


def built_answer(fid):
    return json.loads((BENCH / "answers" / f"{fid}.json").read_text(encoding="utf-8"))


def built_output(fid, cond):
    """The built layout of a floor in the model-output schema."""
    return G.answer_to_output(built_answer(fid), cond)


def built_signals(run: Runs):
    """S3: floor signals of the built layout per (floor, condition)."""
    return {(f, cond): S.signals(built_output(f, cond), run.inst(f, cond), f)[1]
            for f in sorted({r["floor_id"] for r in run.rows}) for cond in T.CONDITIONS}


def layout_signals(run: Runs):
    """S3: signals per parseable layout; a layout whose signals raise is excluded and counted."""
    sig, excl = {}, Counter()
    for r in run.rows:
        if not r["parse_ok"] or r["key"] not in run.outs:
            continue
        try:
            sig[r["key"]] = S.signals(run.output(r["key"]), run.inst(r["floor_id"], r["condition"]),
                                      r["floor_id"])
        except Exception:  # noqa: BLE001
            excl[(r["model"], r["mode"])] += 1
    return sig, excl


S3_MEASURES = [("total", "corridor_share"), ("public", "public_corridor_share"),
               ("in-unit", "unit_corridor_share")]
S3_SUBSETS = (("graded PASS", T.grader_pass), ("all parseable", lambda r: r["parse_ok"]))


def paired_shares(rows, sig, built, keep, k):
    """S3: the layouts of `rows` kept by `keep` that have signals, each with its share, the
    built share of the same floor and condition, and the difference in percentage points."""
    out = []
    for r in rows:
        if keep(r) and r["key"] in sig:
            a = sig[r["key"]][1][k]
            b = built[(r["floor_id"], r["condition"])][k]
            out.append((r, a, b, 100 * (a - b)))
    return out


def paired_summary(pairs, boot):
    """S3: mean difference and its floor-cluster bootstrap interval."""
    diffs = defaultdict(list)
    for r, _a, _b, d in pairs:
        diffs[r["floor_id"]].append(d)
    lo, hi = interval(boot.mean(diffs))
    return float(np.mean([x for v in diffs.values() for x in v])), lo, hi


def repair_trajectory(calls, both=False, kmax=6):
    """S4: per k = 1..kmax, the runs whose calls 1..k include a PASS from the grader. calls maps
    a run key to its calls log (an empty list for a run with no log). both: the call's verdict
    and practice_verdict must both be "PASS"."""
    def ok(x):
        return x["verdict"] == "PASS" and (not both or x.get("practice_verdict") == "PASS")
    return [sum(1 for v in calls.values() if any(ok(x) for x in v[:k])) for k in range(1, kmax + 1)]


def s11_records(rows, recs, m, mo, subset):
    """S11: the grade records of one cell; subset "pass" keeps the code-graded PASS runs, "all"
    every run with a grade record."""
    return [recs[r["key"]] for r in T.cell(rows, m, mo)
            if r["key"] in recs and (subset == "all" or T.grader_pass(r))]


def practice_fails(g):
    """S11: the failing practice rules of one grade record, in grade.PRACTICE order; the first is
    the record's first failing practice rule."""
    return [x["check"] for x in g["practice"] if x["status"] == "fail"]


def main(archive: Path) -> str:
    run = Runs(archive)
    rows, sample, have, inst, recs, outs = run.rows, run.sample, run.have, run.inst, run.recs, run.outs
    boot = Boot(sample)
    avail = {g: sample["strata"][g]["available"] for g in T.GROUPS}
    weights = {g: avail[g] / sum(avail.values()) for g in T.GROUPS}

    md = []
    w = md.append
    w("# Paper 2 supplementary statistics (generated by paper2/extra_stats.py; do not edit by hand)\n")
    w(f"Source: {' + '.join(x.relative_to(ROOT).as_posix() for x in T.RESULTS_FILES)} joined by "
      f"run key ({len(rows)} rows), "
      f"{T.SAMPLE.relative_to(ROOT).as_posix()}, the built answers, and the git-ignored archives "
      f"{T.ARCHIVE_REL}/tools/probes/frontier/v1/harness/runs/full and {T.ARCHIVES[1]}/tools/"
      f"probes/frontier/v1/harness/runs/full-tu2. Bootstrap: B = {B}, seed "
      f"{SEED}, floors resampled within size strata, intervals are 2.5 and 97.5 percentiles.\n")
    if not have:
        w("Archive not found; sections that read it are not computed.\n")

    # S1
    w("## S1. Per-check failures, unordered, per cell\n")
    if not have:
        w("Not computed: needs the grade records in the archive.\n")
    else:
        body = []
        for i, chk in enumerate(T.LADDER):
            row = [f"**{chk}**" if chk in HIGHLIGHT else chk]
            for m, mo in CELLS:
                c = T.cell(rows, m, mo)
                fail = ev = reach = 0
                for r in c:
                    rec = recs.get(r["key"])
                    if rec is None:
                        reach += i == 0
                        continue
                    st = {x["check"]: x["status"] for x in rec["checks"]}
                    fail += st.get(chk) == "fail"
                    ev += st.get(chk) in ("pass", "fail")
                    ff = r.get("graded_first_failure")
                    reach += T.grader_pass(r) or (ff in T.LADDER and T.LADDER.index(ff) >= i)
                row.append(f"{fail} / {ev} / {reach}")
            body.append(row)
        w(table(["check"] + [cname(m, mo) for m, mo in CELLS], body))
        norec = [r for r in rows if r["key"] not in recs]
        w("\nEach cell: runs failing the check / runs on which it was evaluated (pass or fail) / "
          "runs that reach it (graded PASS or first failure at or after it); 150 runs per cell. "
          "Bold rows: the checks named in the text. Rows with no grade record: "
          + (", ".join(f"{r['floor_id']} {r['condition']} {cname(r['model'], r['mode'])}" for r in norec) or "none")
          + " (output-cap terminations, counted as reaching parse only).\n")

    # S2
    w("## S2. Sample and population-weighted pass rates\n")
    body = []
    for m, mo in CELLS:
        c = T.cell(rows, m, mo)
        row = [cname(m, mo)]
        for fn in (T.grader_pass, T.strict_pass):
            k = sum(fn(r) for r in c)
            vals = defaultdict(list)
            for r in c:
                vals[r["floor_id"]].append(1.0 if fn(r) else 0.0)
            pt = sum(weights[g] * sum(fn(r) for r in c if r["group"] == g) / sum(1 for r in c if r["group"] == g)
                     for g in T.GROUPS)
            lo, hi = interval(boot.weighted(vals, weights))
            row += [f"{k}/{len(c)} ({100 * k / len(c):.1f}%)",
                    f"{100 * pt:.1f}% ({100 * lo:.1f} to {100 * hi:.1f})"]
        body.append(row)
    w(table(["cell", "grader, sample", "grader, weighted (95% CI)", "strict, sample",
             "strict, weighted (95% CI)"], body))
    w("\nWeights: " + ", ".join(f"{g} {avail[g]}/316" for g in T.GROUPS) + " (feasible floors "
      "available per size group).\n")

    # S3
    w("## S3. Paired corridor share against the built layout of the same floor and condition\n")
    if not have:
        w("Not computed: needs the saved outputs in the archive.\n")
    else:
        built = built_signals(run)
        same = all(built[(f, "given")][k] == built[(f, "free")][k] for f in {k[0] for k in built}
                   for k in ("public_corridor_share", "unit_corridor_share", "corridor_share"))
        ref = {x["floor_id"]: x for x in json.loads((BENCH / "distribution" / "reference.json").read_text(encoding="utf-8"))["floors"]}
        agree = all(built[(f, c)]["corridor_share"] == ref[f]["corridor_share"] for f, c in built)
        print(f"built shares equal across conditions: {same}; equal to reference.json: {agree}")
        sig, excl = layout_signals(run)
        body, nbody = [], []
        for m, mo in CELLS:
            c = T.cell(rows, m, mo)
            for subset, keep in S3_SUBSETS:
                pick = [r for r in c if keep(r) and r["key"] in sig]
                nfl = len({r["floor_id"] for r in pick})
                for name, k in S3_MEASURES:
                    pairs = paired_shares(c, sig, built, keep, k)
                    mean, lo, hi = paired_summary(pairs, boot)
                    pos = sum(d > 0 for *_, d in pairs)
                    body.append([cname(m, mo), subset, name, f"{len(pairs)} ({nfl})",
                                 f2(100 * float(np.mean([a for _, a, _, _ in pairs]))),
                                 f2(100 * float(np.mean([b for _, _, b, _ in pairs]))),
                                 f"{f2(mean)} ({f2(lo)} to {f2(hi)})",
                                 f"{pos}/{len(pairs)} ({100 * pos / len(pairs):.1f}%)"])
                devs = []
                for r in pick:
                    tgt = {p["unit_index"]: p["net_area"] for p in inst(r["floor_id"], r["condition"])["programme"]}
                    devs += [100 * (u["net_area"] / tgt[u["unit_index"]] - 1)
                             for u in sig[r["key"]][0] if u["unit_index"] in tgt]
                nbody.append([cname(m, mo), subset, f"{len(pick)} ({nfl})", len(devs), f1(float(np.mean(devs)))])
        w(table(["cell", "subset", "measure", "layouts (floors)", "model share %", "built share %",
                 "difference pp (95% CI)", "layouts above built"], body))
        w(f"\nShares in per cent of plate area. Built shares identical across the two conditions: "
          f"{'yes' if same else 'no'}; identical to distribution/reference.json: "
          f"{'yes' if agree else 'no'}. Parseable layouts excluded because their signals could "
          f"not be read: {sum(excl.values())}.\n")
        w("Unit net area against the programme target (pooled over units):\n")
        w(table(["cell", "subset", "layouts (floors)", "units", "mean deviation %"], nbody))
        w("")

    # S4
    w("## S4. Repair trajectory of the tool-use runs (grader calls)\n")
    if not have:
        w("Not computed: needs the calls logs in the archive.\n")
    else:
        body, traj, btraj = [], [], []
        for m, mo in [(m, mo) for m in T.MODELS for mo in T.TOOL_MODES]:
            c = T.cell(rows, m, mo)
            calls = {r["key"]: T.calls_log(r) or [] for r in c}
            any_call = sum(1 for v in calls.values() if v)
            rescued = sum(1 for r in c if calls[r["key"]] and calls[r["key"]][0]["verdict"] != "PASS"
                          and T.grader_pass(r))
            first_pass = sum(1 for v in calls.values() if v and v[0]["verdict"] == "PASS")
            mism = sum(1 for r in c if calls[r["key"]] and (calls[r["key"]][-1]["verdict"] == "PASS") != T.grader_pass(r))
            n = Counter(len(v) for v in calls.values())
            body.append([cname(m, mo), len(c), any_call, first_pass, rescued, mism,
                         ", ".join(f"{k}: {n[k]}" for k in sorted(n))])
            if mo == "tup":
                brow = [T.MODEL_NAME[m]]
                for hit in repair_trajectory(calls, both=True):
                    brow.append(f"{hit} ({100 * hit / len(c):.1f}%)")
                fb = sum(T.both_pass(r) for r in c)
                brow.append(f"{fb} ({100 * fb / len(c):.1f}%)")
                btraj.append(brow)
            row = [cname(m, mo)]
            for hit in repair_trajectory(calls):
                row.append(f"{hit} ({100 * hit / len(c):.1f}%)")
            row.append(f"{sum(T.grader_pass(r) for r in c)} ({100 * sum(T.grader_pass(r) for r in c) / len(c):.1f}%)")
            traj.append(row)
        w(table(["model", "runs", "runs with a grader call", "first call PASS",
                 "first call failed, final graded PASS", "last call and final verdict differ",
                 "runs by number of calls"], body))
        w("\nCumulative runs with a PASS from the grader at or before call k (of 150):\n")
        w(table(["cell"] + [f"k = {k}" for k in range(1, 7)] + ["final graded PASS"], traj))
        w("\nTool use with practice asked: cumulative runs with both tiers PASS from the grader at or "
          "before call k (of 150):\n")
        w(table(["model"] + [f"k = {k}" for k in range(1, 7)] + ["final both tiers PASS"], btraj))
        w("")

    # S5
    w("## S5. Programme stops by problem kind (a run may have several)\n")
    if not have:
        w("Not computed: needs the saved outputs in the archive.\n")
    else:
        kinds = ["room count", "net area", "bathroom", "core count or footprint", "unit set", "grader error"]

        def classify(probs):
            hit = set()
            for p in probs:
                if re.search(r"rooms, target", p):
                    hit.add("room count")
                elif re.search(r"net .* vs target", p):
                    hit.add("net area")
                elif "no bathroom" in p:
                    hit.add("bathroom")
                elif re.search(r"(staircases|elevators), brief|footprint", p):
                    hit.add("core count or footprint")
                elif p.startswith("unit indices") or "given twice" in p:
                    hit.add("unit set")
                elif p.startswith("error: "):
                    print(f"programme grader error: {p[:160]}")
                    hit.add("grader error")
                else:
                    raise ValueError(f"unclassified programme problem: {p}")
            return hit

        orig_short = G.short
        G.short = lambda probs, n=6: "\x00".join(probs)
        body, bad = [], 0
        try:
            for m, mo in CELLS:
                c = [r for r in T.cell(rows, m, mo) if r.get("graded_first_failure") == "programme"]
                cnt = Counter()
                for r in c:
                    stored = next(x["detail"] for x in recs[r["key"]]["checks"] if x["check"] == "programme")
                    it = inst(r["floor_id"], r["condition"])
                    text = outs[r["key"]].read_text(encoding="utf-8")
                    sub, _ = G.check_parse(text, it)
                    try:
                        G.check_programme(sub, it, G.fixed(it, sub))
                        probs = []
                    except G.Fail as e:
                        probs = str(e).split(" [")[0].split("\x00")
                    except Exception as e:  # noqa: BLE001  (evaluate records these as a fail)
                        probs = [f"error: {type(e).__name__}: {e}"]
                    if orig_short(probs) != stored.split(" [")[0]:
                        bad += 1
                    cnt.update(classify(probs))
                body.append([cname(m, mo), len(c)] + [cnt[k] for k in kinds])
        finally:
            G.short = orig_short
        print(f"programme reruns whose truncated detail differs from the stored one: {bad}")
        w(table(["cell", "programme stops"] + kinds, body))
        w(f"\nRerun details that differ from the stored detail: {bad}.\n")

    # S6
    w("## S6. Tiling sensitivity among graded PASS runs\n")
    if not have:
        w("Not computed: needs the grade records in the archive.\n")
    else:
        body = []
        for m, mo in CELLS:
            c = [r for r in T.cell(rows, m, mo) if T.grader_pass(r)]
            k = sum(1 for r in c if "sensitivity 0.98: fail" in
                    next(x["detail"] for x in recs[r["key"]]["checks"] if x["check"] == "tiling"))
            body.append([cname(m, mo), len(c), k])
        w(table(["cell", "graded PASS", "would fail tiling at 0.98 coverage"], body))
        w("")

    # S7
    w("## S7. Exploit patterns among graded PASS layouts and the built floors\n")
    if not have:
        w("Not computed: needs the saved outputs in the archive.\n")
    else:
        body, notes = [], []
        groups = [(cname(m, mo), [(G.first_json(outs[r["key"]].read_text(encoding="utf-8")),
                                   r["floor_id"], r["condition"])
                                  for r in T.cell(rows, m, mo) if T.grader_pass(r)]) for m, mo in CELLS]
        bl = []
        for f in sorted({r["floor_id"] for r in rows}):
            ans = json.loads((BENCH / "answers" / f"{f}.json").read_text(encoding="utf-8"))
            bl += [(G.answer_to_output(ans, cond), f, cond) for cond in T.CONDITIONS]
        groups.append(("built floors", bl))
        for name, items in groups:
            cnt = Counter()
            compnotes = []
            for out, fid, cond in items:
                flags = exploit_flags(out, inst(fid, cond)["outline"])
                cnt.update(k for k, v in flags.items() if v)
                if flags["comp"]:
                    compnotes.append(f"{fid} {cond}")
            body.append([name, len(items), cnt["a10"], cnt["a05"], cnt["comp"],
                         cnt["b0.05"], cnt["b0.1"], cnt["b0.5"]])
            if compnotes:
                notes.append(f"{name}: " + ", ".join(sorted(compnotes, key=lambda s: (int(s.split()[0]), s))))
        w(table(["layouts", "n", "(a) corridor piece touched by no entrance door, 0.1 m",
                 "(a) piece, 0.05 m", "(a) connected corridor touched by no entrance door, 0.1 m",
                 "(b) balcony more than 0.05 m from the outline", "(b) at 0.10 m", "(b) at 0.50 m"], body))
        w("\nModel rows: graded PASS layouts. Built row: the built layouts of the run's 75 floors in "
          "both conditions (grade.answer_to_output), all of them. A corridor piece is one polygon of "
          "the corridors list; a connected corridor joins pieces whose boundaries lie within 0.05 m "
          "of each other. An entrance door given as a segment is measured with seg_poly_dist, as "
          "tables.py T8 does; an entrance door given as a polygon (every built door, and some model "
          "doors) is measured with poly_poly_dist of its boundary.Entrance doors may open onto a core rather than a corridor, so a piece or a "
          "connected corridor touched by no entrance door is a candidate, not a confirmed exploit. "
          "Layouts in the connected-corridor column: " + ("; ".join(notes) or "none") + ".\n")

    # S8
    w("## S8. Effort per cell\n")
    body = []
    for m, mo in CELLS:
        c = T.cell(rows, m, mo)
        tok = np.array([r["output_tokens"] for r in c if r.get("output_tokens") is not None], dtype=float)
        wall = np.array([r["wall_s"] for r in c if r.get("wall_s") is not None], dtype=float) / 60
        tq = np.percentile(tok, [25, 50, 75])
        wq = np.percentile(wall, [25, 50, 75])
        body.append([cname(m, mo), len(tok), f"{tq[1]:.0f}", f"{tq[0]:.0f} to {tq[2]:.0f}", f"{tok.sum():.0f}",
                     len(wall), f1(wq[1]), f"{f1(wq[0])} to {f1(wq[2])}", f1(wall.sum())])
    w(table(["cell", "runs (tokens)", "output tokens median", "IQR", "total", "runs (wall)",
             "wall min median", "IQR", "total min"], body))
    w("")

    # S9
    w("## S9. Struck runs\n")
    if not have:
        w("Not computed: needs the archive.\n")
    else:
        body, tot = [], 0
        for m in T.MODELS:
            d = archive / f"{m}-limit"
            files = sorted(p.name for p in d.iterdir()) if d.is_dir() else []
            runs = [f for f in files if ".calls.jsonl" not in f]
            by = Counter(re.match(r"\d+_(given|free)_(zs|tu)_s1\.json", f).group(2) for f in runs)
            for mo in T.OCT_MODES:
                ids = [f.split("_s1")[0] for f in runs if f"_{mo}_s1" in f]
                body.append([T.MODEL_NAME[m], T.MODE_NAME[mo], by[mo], ", ".join(ids) or "none"])
                tot += by[mo]
        tarch = T.run_file("harness/runs/full-tu2")
        for m in T.MODELS:
            d = tarch / f"{m}-limit" if tarch else None
            runs = sorted(x.name for x in d.iterdir() if ".calls.jsonl" not in x.name) if d and d.is_dir() else []
            ids = [f.split("_s1")[0] for f in runs if "_tup_s1" in f]
            body.append([T.MODEL_NAME[m], T.MODE_NAME["tup"], len(ids), ", ".join(ids) or "none"])
        w(table(["model", "mode", "struck run files", "runs (floor_condition_mode)"], body))
        led = [json.loads(x) for x in (archive / "ledger.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        marked = sum(1 for x in led if re.search(r"strik|struck|limit|retr", json.dumps(x), re.I))
        w(f"\nTotal struck run files: {tot} (the calls logs beside them not counted). Ledger: "
          f"{len(led)} lines, {marked} mentioning a strike, limit or retry.\n")
        w("The full-run record (commit 9d74aa8) reports nine struck runs; seven left a partial "
          "output file. The tup rows above are the partial files of the tup run "
          "(full/TU-RERUN.md: 14 runs struck on the weekly limit, seven of them with a partial "
          "file); the total and the ledger count are the October run's.\n")

    # S10
    w("## S10. Practice tier of the built floors\n")
    body = []
    res, bev = {}, {}
    for f in sorted({r["floor_id"] for r in rows}):
        ans = json.loads((BENCH / "answers" / f"{f}.json").read_text(encoding="utf-8"))
        for cond in T.CONDITIONS:
            ev = G.evaluate(inst(f, cond), json.dumps(G.answer_to_output(ans, cond)))
            ex = all(c["status"] not in ("fail", "skip") or c["check"] in DOOR_WIDTH for c in ev["checks"])
            res[(f, cond)] = (ev["practice_verdict"], ev["verdict"], ex,
                              (ev.get("practice_by_rate") or {}).get("0.05", {}).get("verdict"))
            bev[(f, cond)] = ev
    for cond in T.CONDITIONS + ["both"]:
        v = [x for k, x in sorted(res.items()) if cond in ("both", k[1])]
        pp = sum(x[0] == "PASS" for x in v)
        cp = sum(x[1] == "PASS" for x in v)
        ep = sum(x[2] for x in v)
        p5 = sum(x[3] == "PASS" for x in v)
        body.append([cond, len(v), T.pct(pp, len(v)), T.pct(p5, len(v)), T.pct(cp, len(v)),
                     T.pct(ep, len(v))])
    w(table(["condition", "built instances", f"practice pass at rate {G.PRACTICE_RATE}",
             "practice pass at rate 0.05", "code-ladder pass (context)",
             "code-ladder pass, door-width checks exempt"], body))
    stops = Counter(x[0] for x in res.values() if x[0] != "PASS")
    cstops = Counter(x[1] for x in res.values() if x[1] != "PASS")
    w("\nBuilt practice failures by first failure: " + ", ".join(
        f"{k.removeprefix('FAIL at ')} {v}" for k, v in sorted(stops.items(), key=lambda kv: (-kv[1], kv[0])))
      + ". Built code-ladder failures: " + ", ".join(
        f"{k.removeprefix('FAIL at ')} {v}" for k, v in sorted(cstops.items(), key=lambda kv: (-kv[1], kv[0]))) + ". "
      "Door-width checks exempt: a built instance passes when every check other than entrance door "
      "width and room door width has status pass or n/a.\n")

    # S11, S12: practice rules and reported-only measures per cell and on the built floors
    pnum = {n: f"P{i + 1}" for i, n in enumerate(G.PRACTICE)}
    built_items = [bev[k] for k in sorted(bev)]
    cols = [cname(m, mo) for m, mo in CELLS] + ["built floors"]

    def items(subset):
        return [s11_records(rows, recs, m, mo, subset) for m, mo in CELLS] + [built_items]

    def rule10(g):
        x = next((x for x in g["practice"] if x["check"] == "circulation"), None)
        if not x or x["status"] != "fail":
            return False
        return "reached only through the kitchen" in x["detail"].split("outside the graded level")[0]

    w("## S11. Practice rules per cell, at the graded rate 0.02\n")
    if not have:
        w("Not computed: needs the grade records in the archive.\n")
    else:
        for subset, label in (("pass", "code-graded PASS runs"), ("all", "all runs with a grade record")):
            groups = items(subset)
            first = [Counter() for _ in groups]
            every = [Counter() for _ in groups]
            r10 = [0] * len(groups)
            for i, gs in enumerate(groups):
                for g in gs:
                    fl = practice_fails(g)
                    if fl:
                        first[i][fl[0]] += 1
                    every[i].update(set(fl))
                    r10[i] += rule10(g)
            head = [["n"] + [len(gs) for gs in groups],
                    ["practice PASS"] + [sum(1 for g in gs if g["practice_verdict"] == "PASS") for gs in groups]]
            for name, cnt in (("First failing practice rule", first), ("Every failing practice rule", every)):
                w(f"### S11 {name.lower()}, {label}\n")
                body = head + [[f"{pnum[n]} {n}"] + [cnt[i].get(n, 0) for i in range(len(groups))]
                               for n in G.PRACTICE]
                w(table(["rule"] + cols, body))
                w("")
            w(f"Circulation rule 10 (a bathroom reached only through the kitchen, graded part of a "
              f"failing circulation check), {label}: "
              + ", ".join(f"{cols[i]} {r10[i]}" for i in range(len(groups))) + ".\n")
        w("Built floors: the 150 built instances in both columns. A run with no grade record "
          "(output-cap termination) is in neither subset.\n")

    w("## S12. Reported-only measures, code-graded PASS layouts and the built floors\n")
    if not have:
        w("Not computed: needs the grade records in the archive.\n")
    else:
        meas = [("living room holds no exposed corner", "corner", lambda v: v is False),
                (f"living room R1 below {G.LIVING_R1:g}", "living_r1", lambda v: v < G.LIVING_R1),
                (f"kitchen not attached to the living room ({G.KITCHEN_OPEN:g} m)", "kitchen_attached",
                 lambda v: v is False)]
        groups = items("pass")
        body = []
        missing = 0
        for i, gs in enumerate(groups):
            row = [cols[i], len(gs)]
            for _, k, bad in meas:
                lay = units = brk = 0
                for g in gs:
                    us = [u for u in ((g.get("practice_values") or {}).get("units") or {}).values()]
                    if not us:
                        missing += 1
                    vals = [u.get(k) for u in us if u.get(k) is not None]
                    b = sum(1 for v in vals if bad(v))
                    units += len(vals)
                    brk += b
                    lay += b > 0
                row += [f"{lay}/{len(gs)}", f"{brk}/{units}"]
            body.append(row)
        hdr = ["layouts", "n"]
        for name, _, _ in meas:
            hdr += [f"{name}: layouts with a unit breaking it", "units breaking / units measured"]
        w(table(hdr, body))
        w(f"\nUnits whose value is None (no living room, or no kitchen) are not measured. Layouts "
          f"with no practice_values units: {missing // len(meas)}.\n")

    w("## S13. The example floor of Figure 1\n")
    if not have:
        w("Not computed: needs the saved outputs in the archive.\n")
    else:
        cands, med = example_candidates(run, sig, built)
        if not cands:
            w("No instance qualifies.\n")
        else:
            w(table(["rank", "floor", "condition", "units", "tool use total difference pp",
                     "distance to the median pp", "practice rules the tool use layout fails"],
                    [[i + 1, c["floor_id"], c["condition"], c["units"], f2(c["diff"]),
                      f2(c["distance"]), ", ".join(c["practice_fails"])]
                     for i, c in enumerate(cands)]))
            w(f"\nQualifying instances: {len(cands)}. Median of the tool use total difference: "
              f"{f2(med)} pp.\n")
            top = cands[0]
            w(f"Chosen: floor {top['floor_id']}, condition {top['condition']}, {top['units']} units.\n")
            rule = top["practice_fails"][0]
            if rule in EXAMPLE_THRESHOLD:
                key, unit = EXAMPLE_THRESHOLD[rule]
                w(f"Graded threshold of {rule}, the first practice rule the tool use layout fails: "
                  f"{example_threshold(rule):g} {unit} ({key} at rate {G.PRACTICE_RATE:g}, "
                  f"records/frontier-v1/practice_thresholds.json).\n")
            w(table(["layout", "code verdict", "practice verdict", "public corridor %",
                     "in-unit corridor %", "total corridor %"],
                    [[lay["label"], lay["verdict"], lay["practice_verdict"],
                      f1(lay["public_corridor_share"]), f1(lay["unit_corridor_share"]),
                      f1(lay["corridor_share"])] for lay in example_layouts(run, sig, built, top)]))
        w(f"\nRule: instances of the {EXAMPLE_GROUP} unit group whose Opus 5.5 tool use layout is "
          "graded PASS and fails the practice tier, and whose Opus 5.5 practice-asked layout is "
          "graded PASS and passes the practice tier; ranked by the distance of the tool use total "
          "corridor-share difference from built to the median of that difference over the "
          "qualifying instances, ties by the lowest floor id, then condition. Shares in per cent of "
          "plate area; practice rules from the grade record at the graded rate.\n")
    return "\n".join(md) + "\n"


EXAMPLE_GROUP = "4-5"
EXAMPLE_MODEL = "opus"
# practice rule -> (threshold key in practice_thresholds.json, unit) for the rules whose failure a
# plan drawing can show by a labelled area
EXAMPLE_THRESHOLD = {"kitchen area": ("T_KITCHEN", "m2"), "bath area": ("T_BATH", "m2")}


def example_threshold(rule):
    """S13: the graded threshold of a practice rule at grade.PRACTICE_RATE."""
    th = json.loads((RECORDS / "practice_thresholds.json").read_text(encoding="utf-8"))
    return th["rates"][f"{G.PRACTICE_RATE:g}"]["thresholds"][EXAMPLE_THRESHOLD[rule][0]]


def example_candidates(run: Runs, sig, built):
    """S13: the qualifying instances of Figure 1, ranked by the stated rule, and the median."""
    by = {r["key"]: r for r in run.rows}
    cands = []
    for f, cond in built:
        tu = by.get((f, cond, EXAMPLE_MODEL, "tu"))
        tup = by.get((f, cond, EXAMPLE_MODEL, "tup"))
        if tu is None or tup is None or tu["group"] != EXAMPLE_GROUP:
            continue
        if not (T.grader_pass(tu) and not T.practice_pass(tu) and T.both_pass(tup)):
            continue
        if tu["key"] not in sig or tup["key"] not in sig:
            continue
        rec = run.recs[tu["key"]]
        cands.append({"floor_id": f, "condition": cond, "units": tu["units"],
                      "diff": 100 * (sig[tu["key"]][1]["corridor_share"]
                                     - built[(f, cond)]["corridor_share"]),
                      "practice_fails": practice_fails(rec)})
    if not cands:
        return [], None
    med = float(np.median([c["diff"] for c in cands]))
    for c in cands:
        c["distance"] = abs(c["diff"] - med)

    def fid(f):
        return (0, int(f), "") if str(f).isdigit() else (1, 0, str(f))
    cands.sort(key=lambda c: (c["distance"], fid(c["floor_id"]), c["condition"]))
    return cands, med


def example_layouts(run: Runs, sig, built, cand):
    """S13: the built, tool use and practice-asked layouts of one candidate with their verdicts
    and corridor shares (per cent of plate area)."""
    f, cond = cand["floor_id"], cand["condition"]
    bsig = built[(f, cond)]
    bev = G.evaluate(run.inst(f, cond), json.dumps(built_output(f, cond)))
    out = [{"label": "built", "key": None, "verdict": bev["verdict"],
            "practice_verdict": bev["practice_verdict"],
            **{k: 100 * bsig[k] for _, k in S3_MEASURES}}]
    for mo in ("tu", "tup"):
        key = (f, cond, EXAMPLE_MODEL, mo)
        r = next(x for x in run.rows if x["key"] == key)
        out.append({"label": f"{T.MODEL_NAME[EXAMPLE_MODEL]} {T.MODE_NAME[mo]}", "key": key,
                    "verdict": r["graded_verdict"], "practice_verdict": r["practice_verdict"],
                    **{k: 100 * sig[key][1][k] for _, k in S3_MEASURES}})
    return out


def entrance_doors(out):
    """The entrance doors of a layout that carry a segment or a polygon."""
    return [d for d in out.get("doors", []) if d.get("kind") == "entrance"
            and ("segment" in d or "polygon" in d)]


def door_touches(d, x, tol) -> bool:
    """An entrance door touches polygon x when its segment, or the boundary of its polygon,
    lies within tol of the boundary of x (tables.py T8 distances)."""
    if "segment" in d:
        return T.seg_poly_dist(d["segment"], x) <= tol
    return T.poly_poly_dist(ring(d["polygon"]), x) <= tol


def corridor_pieces(out):
    """The public corridor pieces of a layout with positive area, as rings."""
    return [ring(x) for x in out.get("corridors", []) if T.area(ring(x)) > 0]


def untouched_corridors(out, tol):
    """The corridor pieces no entrance door touches within tol (S7 column (a))."""
    ents = entrance_doors(out)
    return [x for x in corridor_pieces(out) if not any(door_touches(d, x, tol) for d in ents)]


def balconies(out):
    """The balcony rooms of a layout, as rings."""
    return [ring(rm["polygon"]) for u in out["units"] for rm in u["rooms"] if rm["type"] == "balcony"]


def balconies_off_outline(out, outline, tol):
    """The balconies farther than tol from the outline (S7 column (b))."""
    return [b for b in balconies(out) if T.poly_poly_dist(b, outline) > tol]


def exploit_flags(out, outline):
    """S7 predicates on one layout (tables.py T8 distances)."""
    ents = entrance_doors(out)
    cors = corridor_pieces(out)
    fl = {f"a{k}": bool(untouched_corridors(out, t)) for k, t in (("10", 0.1), ("05", 0.05))}
    comp = list(range(len(cors)))

    def root(i):
        while comp[i] != i:
            i = comp[i]
        return i
    for i in range(len(cors)):
        for j in range(i + 1, len(cors)):
            if T.poly_poly_dist(cors[i], cors[j]) <= 0.05:
                comp[root(j)] = root(i)
    served = {root(i) for i, x in enumerate(cors) if any(door_touches(d, x, 0.1) for d in ents)}
    fl["comp"] = any(root(i) not in served for i in range(len(cors)))
    for k, t in (("0.05", 0.05), ("0.1", 0.10), ("0.5", 0.50)):
        fl[f"b{k}"] = bool(balconies_off_outline(out, outline, t))
    return fl


table = T.table


def default_archive() -> Path:
    base = T.archive_root()
    rest = Path(T.GRADED_REL).parent
    return (base / rest) if base else ROOT / T.ARCHIVE_REL / rest


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", type=Path, default=None,
                    help="the archive's harness/runs/full folder")
    ap.add_argument("--stdout", action="store_true")
    a = ap.parse_args()
    text = main((a.archive or default_archive()).resolve())
    if a.stdout:
        sys.stdout.write(text)
    else:
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {OUT.relative_to(ROOT).as_posix()}")
