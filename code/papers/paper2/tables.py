"""Derive every number in paper2/draft.md's results from the committed run files.

Usage, from the repository root:

    python -E paper2/tables.py            # writes paper2/tables.md
    python -E paper2/tables.py --stdout   # prints instead

Inputs (all committed):
    records/frontier-v1/full/results.jsonl.gz   600 rows of the full frontier run (October)
    records/frontier-v1/full/results-tu2.jsonl.gz  300 tup rows and 1 trial tu row; joined
        after results.jsonl.gz by pilot.py's run key (a later file's row replaces an earlier one)
    benchmark/instances/full_sample.json  75 floors, size strata, seeds
    records/frontier-v1/full/distance.json      held-out distances (distance.py output)
The run files pool only through freeze.poolable (clause:C-FREEZE-POOL): the October files above
predate the freeze and pool only with each other, never with a rerun ledger.

Pass definitions. The grader column counts graded_verdict == "PASS": the grader's verdict on
the final layout, the headline of the ruling of 2026-10-26. The strict column counts
verdict == "PASS", in which a run with stray tool use fails at "protocol". A run with no
graded verdict (an output-cap termination with no layout) fails in both columns.

Modes: zs (zero-shot), tu (tool use, October: the stop asks for the code verdict), tup (tool
use, November: the stop asks for the code and the practice verdict). The headline practice
verdict is practice_verdict, at the graded rate (grade.PRACTICE_RATE, 0.02; equal to practice_2
on every row); practice_5 is the 5 per cent verdict.
"""
from __future__ import annotations

import gzip
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BENCH = ROOT / "benchmark"
RECORDS = ROOT / "records" / "frontier-v1"
RESULTS = RECORDS / "full" / "results.jsonl.gz"
RESULTS_FILES = [RESULTS, RECORDS / "full" / "results-tu2.jsonl.gz"]
SAMPLE = BENCH / "instances" / "full_sample.json"
DISTANCE = RECORDS / "full" / "distance.json"
OUT = Path(__file__).resolve().parent / "tables.md"

MODELS = ["opus", "sonnet"]
MODES = ["zs", "tu", "tup"]
OCT_MODES = ["zs", "tu"]
TOOL_MODES = ["tu", "tup"]
MODEL_NAME = {"opus": "Opus 5.5", "sonnet": "Sonnet 5.5"}
MODE_NAME = {"zs": "zero-shot", "tu": "tool use", "tup": "tool use, practice asked"}
GROUPS = ["2-3", "4-5", "6+"]
CONDITIONS = ["given", "free"]
# the earlier study's grade.py LADDER, in order; grade.LADDER now has wall thickness at 4 and no structural walls
LADDER = [
    "parse", "programme", "geometry admission", "tiling", "structural walls", "demising",
    "unit access", "entrance door width", "room door width", "corridor width",
    "escape length", "exit count", "room minimum", "window wall",
]
SIGNALS = ["net_area", "rooms", "corridor_share", "public_corridor_share", "unit_corridor_share"]
SIGNAL_NAME = {
    "net_area": "unit net area (m2)", "rooms": "rooms per unit",
    "corridor_share": "corridor share", "public_corridor_share": "public corridor share",
    "unit_corridor_share": "in-unit corridor share",
}


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def pct(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.1f}%, {100 * lo:.1f} to {100 * hi:.1f})"


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p on the discordant pairs b, c."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def grader_pass(r: dict) -> bool:
    return r.get("graded_verdict") == "PASS"


def strict_pass(r: dict) -> bool:
    return r.get("verdict") == "PASS"


def graded_stop(r: dict) -> str:
    if grader_pass(r):
        return "pass"
    ff = r.get("graded_first_failure")
    if ff:
        return ff
    return "terminated, no layout"


def run_key(r):
    """pilot.py key(): one row per run."""
    return (r["model"], r["floor_id"], r["condition"], r["mode"], r["sample"])


def read_ledgers(paths) -> list:
    """The rows of every run file, refused unless they may be pooled (freeze.poolable)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("bench_freeze", BENCH / "harness" / "freeze.py")
    freeze = sys.modules.setdefault(spec.name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(freeze)
    return freeze.poolable({p.relative_to(ROOT).as_posix(): [json.loads(x) for x in gzip.open(p, "rt", encoding="utf-8")
                                                             if x.strip()] for p in paths})


def load():
    joined = {}
    for r in read_ledgers(RESULTS_FILES):      # a later file's row replaces an earlier file's row of the same run
        joined[run_key(r)] = r
    rows = list(joined.values())
    sample = json.loads(SAMPLE.read_text(encoding="utf-8"))
    group_of = {}
    for g, s in sample["strata"].items():
        for f in s["floors"]:
            group_of[f] = g
    units_of = {i["floor_id"]: i["units"] for i in sample["instances"]}
    for r in rows:
        r["group"] = group_of[r["floor_id"]]
        r["units"] = units_of[r["floor_id"]]
    dist = json.loads(DISTANCE.read_text(encoding="utf-8"))
    return rows, sample, dist


def cell(rows, model, mode, **kw):
    out = [r for r in rows if r["model"] == model and r["mode"] == mode]
    for k, v in kw.items():
        out = [r for r in out if r[k] == v]
    return out


def table(header, body):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in body]
    return "\n".join(lines)


def main() -> str:
    rows, sample, dist = load()
    md = []
    w = md.append
    w("# Paper 2 tables (generated by paper2/tables.py; do not edit by hand)\n")
    w(f"Source: {' + '.join(p.relative_to(ROOT).as_posix() for p in RESULTS_FILES)} joined by run key "
      f"({len(rows)} rows), "
      f"{SAMPLE.relative_to(ROOT).as_posix()}, {DISTANCE.relative_to(ROOT).as_posix()}.\n")
    w("Pass rates are k/n (per cent, 95 per cent Wilson interval in per cent).\n")

    # T0: instance set
    w("## T0. Instance set\n")
    floors = sample["floors"]
    body = []
    for g in GROUPS:
        s = sample["strata"][g]
        u = [i["units"] for i in sample["instances"] if i["floor_id"] in s["floors"] and i["condition"] == "given"]
        body.append([g, s["available"], s["drawn"], len(s["floors"]) * 2, min(u), max(u), sum(u)])
    tot_units = sum(i["units"] for i in sample["instances"] if i["condition"] == "given")
    body.append(["all", sum(sample["strata"][g]["available"] for g in GROUPS), len(floors),
                 len(sample["instances"]), "", "", tot_units])
    w(table(["size group (units)", "feasible floors available", "floors drawn", "instances",
             "min units", "max units", "units (one condition)"], body))
    w(f"\nDraw seed {sample['seed']}, order seed {sample['order_seed']}, {sample['per_stratum']} "
      f"floors per group. Rows per model and mode: {len(sample['instances'])}. "
      f"Total rows: {len(rows)}.\n")

    # T1: headline
    w("## T1. Code-ladder pass rate per model and mode (Swiss set)\n")
    body = []
    for m in MODELS:
        for mo in MODES:
            c = cell(rows, m, mo)
            n = len(c)
            g = sum(grader_pass(r) for r in c)
            s = sum(strict_pass(r) for r in c)
            stray = sum(1 for r in c if r.get("stray"))
            term = sum(1 for r in c if not r.get("parse_ok"))
            body.append([MODEL_NAME[m], MODE_NAME[mo], n, pct(g, n), pct(s, n), stray, term])
    w(table(["model", "mode", "n", "grader verdict (headline)", "strict (stray tool use fails)",
             "runs with stray tool use", "output-cap terminations"], body))
    octo = [r for r in rows if r["mode"] in OCT_MODES]
    stray_all = sum(1 for r in octo if r.get("stray"))
    stray_tu = sum(1 for r in octo if r.get("stray") and r["mode"] == "tu")
    stray_pass = sum(1 for r in octo if r.get("stray") and grader_pass(r))
    w(f"\nOctober run (zero-shot and tool use). Runs with stray tool use: {stray_all} of {len(octo)} "
      f"rows, {stray_tu} of "
      f"{sum(1 for r in octo if r['mode'] == 'tu')} tool-use rows; of these, {stray_pass} pass "
      f"under the grader and so differ between the two columns ("
      + ", ".join(f"{MODEL_NAME[m]} {sum(1 for r in cell(rows, m, 'tu') if r.get('stray') and grader_pass(r))}"
                  for m in MODELS) + ").\n")
    w("Stray calls by kind (a run may carry several): " + stray_kinds(octo) + ".\n")
    tup = [r for r in rows if r["mode"] == "tup"]
    w(f"Tool use, practice asked (tup): runs with stray tool use {sum(1 for r in tup if r.get('stray'))} "
      f"of {len(tup)} rows; of these, pass under the grader "
      + ", ".join(f"{MODEL_NAME[m]} {sum(1 for r in cell(rows, m, 'tup') if r.get('stray') and grader_pass(r))}"
                  f" of {sum(1 for r in cell(rows, m, 'tup') if r.get('stray'))}" for m in MODELS)
      + ". Stray calls by kind: " + stray_kinds(tup) + ".\n")

    # T2: by size group
    w("## T2. Pass rate by size group (grader / strict)\n")
    body = []
    for m in MODELS:
        for mo in MODES:
            row = [MODEL_NAME[m], MODE_NAME[mo]]
            for g in GROUPS:
                c = cell(rows, m, mo, group=g)
                row.append(pct(sum(grader_pass(r) for r in c), len(c)))
            for g in GROUPS:
                c = cell(rows, m, mo, group=g)
                row.append(f"{sum(strict_pass(r) for r in c)}/{len(c)}")
            body.append(row)
    w(table(["model", "mode"] + [f"grader {g}" for g in GROUPS] + [f"strict {g}" for g in GROUPS], body))
    w("")

    # T3: by condition
    w("## T3. Pass rate by core condition (grader / strict)\n")
    body = []
    for m in MODELS:
        for mo in MODES:
            row = [MODEL_NAME[m], MODE_NAME[mo]]
            for cnd in CONDITIONS:
                c = cell(rows, m, mo, condition=cnd)
                row.append(pct(sum(grader_pass(r) for r in c), len(c)))
            for cnd in CONDITIONS:
                c = cell(rows, m, mo, condition=cnd)
                row.append(f"{sum(strict_pass(r) for r in c)}/{len(c)}")
            body.append(row)
    w(table(["model", "mode", "grader cores given", "grader cores free", "strict given", "strict free"], body))
    w("")

    # T4: first failure per cell (grader)
    w("## T4. Where each run stops: first failure under the grader, per cell\n")
    stops = defaultdict(Counter)
    for r in rows:
        stops[(r["model"], r["mode"])][graded_stop(r)] += 1
    seen = {k for c in stops.values() for k in c}
    order = ["pass"] + [s for s in LADDER if s in seen] + sorted(seen - set(LADDER) - {"pass"})
    body = [[s] + [stops[(m, mo)].get(s, 0) for m in MODELS for mo in MODES] for s in order]
    w(table(["stop"] + [f"{MODEL_NAME[m]} {MODE_NAME[mo]}" for m in MODELS for mo in MODES], body))
    w("\nChecks of the ladder at which no run stopped: " +
      ", ".join(s for s in LADDER if s not in seen) + ".\n")

    w("### T4b. First failure by size group, zero-shot (grader)\n")
    body = []
    for m in MODELS:
        for g in GROUPS:
            c = Counter(graded_stop(r) for r in cell(rows, m, "zs", group=g))
            body.append([MODEL_NAME[m], g] + [c.get(s, 0) for s in order])
    w(table(["model", "group"] + order, body))
    w("")

    w("### T4c. First failure by size group, tool use (grader)\n")
    body = []
    for m in MODELS:
        for g in GROUPS:
            c = Counter(graded_stop(r) for r in cell(rows, m, "tu", group=g))
            body.append([MODEL_NAME[m], g] + [c.get(s, 0) for s in order])
    w(table(["model", "group"] + order, body))
    w("")

    w("### T4d. First failure by size group, tool use with practice asked (grader)\n")
    body = []
    for m in MODELS:
        for g in GROUPS:
            c = Counter(graded_stop(r) for r in cell(rows, m, "tup", group=g))
            body.append([MODEL_NAME[m], g] + [c.get(s, 0) for s in order])
    w(table(["model", "group"] + order, body))
    w("")

    # T5: paired zs vs tu
    w("## T5. Paired zero-shot against tool use, same instance (grader)\n")
    body = []
    for m in MODELS:
        zs = {(r["floor_id"], r["condition"]): grader_pass(r) for r in cell(rows, m, "zs")}
        tu = {(r["floor_id"], r["condition"]): grader_pass(r) for r in cell(rows, m, "tu")}
        keys = sorted(set(zs) & set(tu))
        both = sum(zs[k] and tu[k] for k in keys)
        zs_only = sum(zs[k] and not tu[k] for k in keys)
        tu_only = sum(tu[k] and not zs[k] for k in keys)
        neither = sum(not zs[k] and not tu[k] for k in keys)
        p = mcnemar_exact(zs_only, tu_only)
        body.append([MODEL_NAME[m], len(keys), both, zs_only, tu_only, neither, f"{p:.2g}"])
    w(table(["model", "pairs", "both pass", "zero-shot only", "tool use only", "neither",
             "exact McNemar p"], body))
    w("")
    w("### T5b. Paired tool use (code asked) against tool use with practice asked, same instance\n")
    body = []
    for m in MODELS:
        for name, fn in (("code (grader)", grader_pass), ("practice", practice_pass), ("both tiers", both_pass)):
            tu = {(r["floor_id"], r["condition"]): fn(r) for r in cell(rows, m, "tu")}
            tp = {(r["floor_id"], r["condition"]): fn(r) for r in cell(rows, m, "tup")}
            keys = sorted(set(tu) & set(tp))
            b = sum(tu[k] and not tp[k] for k in keys)
            c_ = sum(tp[k] and not tu[k] for k in keys)
            body.append([MODEL_NAME[m], name, len(keys), sum(tu[k] and tp[k] for k in keys), b, c_,
                         sum(not tu[k] and not tp[k] for k in keys), f"{mcnemar_exact(b, c_):.2g}"])
    w(table(["model", "verdict", "pairs", "both pass", "tu only", "tup only", "neither",
             "exact McNemar p"], body))
    w("")
    body = []
    for m in MODELS:
        for mo in TOOL_MODES:
            c = cell(rows, m, mo)
            calls = sorted(r["subagent_tool_calls"] for r in c if r.get("subagent_tool_calls") is not None)
            med = calls[len(calls) // 2] if len(calls) % 2 else (calls[len(calls) // 2 - 1] + calls[len(calls) // 2]) / 2
            body.append([MODEL_NAME[m], MODE_NAME[mo], len(calls), med, min(calls), max(calls)])
    w("Subagent tool calls per tool-use run (all tools, including stray ones):\n")
    w(table(["model", "mode", "runs", "median", "min", "max"], body))
    w("")

    # T6: practice tier
    w("## T6. Practice tier (reported, not part of the code verdict)\n")
    body = []
    for m in MODELS:
        for mo in MODES:
            c = cell(rows, m, mo)
            pr = sum(practice_pass(r) for r in c)
            both = sum(both_pass(r) for r in c)
            sboth = sum(practice_pass(r) and strict_pass(r) for r in c)
            aff = sum(1 for r in c if both_pass(r) and not strict_pass(r))
            p5 = sum(r.get("practice_5") == "PASS" for r in c)
            b5 = sum(r.get("practice_5") == "PASS" and grader_pass(r) for r in c)
            body.append([MODEL_NAME[m], MODE_NAME[mo], len(c), pct(pr, len(c)), pct(both, len(c)),
                         pct(sboth, len(c)), aff, f"{p5}/{len(c)}", f"{b5}/{len(c)}"])
    w(table(["model", "mode", "n", "practice pass", "code (grader) and practice pass",
             "strict code and practice pass", "both-tier passes lost to stray tool use",
             "practice pass at 5%", "code and practice pass at 5%"], body))
    w("\nPractice at the graded rate 0.02 (practice_verdict, equal to practice_2 on every row); "
      "the 5 per cent columns read practice_5.\n")

    # T6b: grader calls of the tool-use runs (calls logs in the archive)
    w("## T6b. Grader calls of the tool-use runs\n")
    body = []
    for m in MODELS:
        for mo in TOOL_MODES:
            c = cell(rows, m, mo)
            logs = [calls_log(r) for r in c]
            if any(v is None for v in logs):
                body.append([MODEL_NAME[m], MODE_NAME[mo], len(c), "archive missing", "", "", "", ""])
                continue
            ncalls = [len(v) for v in logs]
            first_code = sum(1 for v in logs if v and v[0]["verdict"] == "PASS")
            has_p = all("practice_verdict" in x for v in logs for x in v)
            first_both = (pct(sum(1 for v in logs if v and v[0]["verdict"] == "PASS"
                                  and v[0].get("practice_verdict") == "PASS"), len(c))
                          if has_p else "not logged")
            body.append([MODEL_NAME[m], MODE_NAME[mo], len(c), f"{sum(ncalls) / len(c):.2f}",
                         sum(1 for n in ncalls if n == 0), max(ncalls), pct(first_code, len(c)), first_both])
    w(table(["model", "mode", "runs", "mean grader calls", "runs with no call", "max calls",
             "code PASS on the first call", "both tiers PASS on the first call"], body))
    w("\nRead from <answer>.calls.jsonl beside each run's output in the git-ignored archive "
      f"({', '.join(ARCHIVES)}); a run with no log (an output-cap termination) counts 0 calls. "
      "The practice verdict in a calls log is the selfgrade's, at the graded rate 0.02 "
      "(pilot.py cmd_selfgrade, removed, called grade.evaluate, whose 0.05 argument is the escape-length "
      "raster cell, and practice_tier defaults to PRACTICE_RATE). October calls logs carry no "
      "practice verdict.\n")

    # T7: distance
    w("## T7. Held-out distance to the MSD reference, against the built row (W1)\n")
    built = dist["built_run_floors"]
    bs = built["scalars"]
    w(f"Built row: the built layouts of the run's {built['n_floors']} floors, each once. "
      "Ratio = cell W1 / built-row W1.\n")
    header = ["cell", "subset", "n scored (floors)"]
    for s in SIGNALS:
        header += [f"{SIGNAL_NAME[s]} W1", "x built"]
    header += ["FID", "x built"]
    body = [["built floors", "", f"{bs['net_area']['n_set']} units / {built['n_floors']} floors"]
            + sum(([f"{bs[s]['w1']:.4g}", "1.0"] for s in SIGNALS), [])
            + [f"{built['fid']['value']:.1f}", "1.0"]]
    for c in dist["cells"]:
        sc = c["scalars"]
        row = [f"{MODEL_NAME[c['model']]} {MODE_NAME[c['mode']]}", c["subset"],
               f"{c['n_scored']} ({c['n_distinct_floors']})"]
        for s in SIGNALS:
            row += [f"{sc[s]['w1']:.4g}", f"{sc[s]['w1'] / bs[s]['w1']:.1f}"]
        fid = c["fid"].get("value")
        if c["n_scored"] < 10 or fid is None:
            row += ["n/a (n too small)", ""]
        else:
            row += [f"{fid:.1f}", f"{fid / built['fid']['value']:.1f}"]
        body.append(row)
    w(table(header, body))
    w("\nFor the grader-PASS subsets, the built layouts of the subset's own floors "
      "(score.py --built) are the fairer comparator; ratios against them:\n")
    body = []
    for c in dist["cells"]:
        if c["subset"] == "all parseable" or c["n_scored"] < 10:
            continue
        ob = c["built"]["scalars"]
        row = [f"{MODEL_NAME[c['model']]} {MODE_NAME[c['mode']]}", c["n_distinct_floors"]]
        for s in SIGNALS:
            row += [f"{c['scalars'][s]['w1']:.4g} / {ob[s]['w1']:.4g}",
                    f"{c['scalars'][s]['w1'] / ob[s]['w1']:.1f}"]
        body.append(row)
    hdr = ["cell (graded PASS)", "floors"]
    for s in SIGNALS:
        hdr += [f"{SIGNAL_NAME[s]} cell / own built", "x"]
    w(table(hdr, body))
    ratios = [c["scalars"]["corridor_share"]["w1"] / bs["corridor_share"]["w1"]
              for c in dist["cells"] if c["n_scored"] >= 10 and c["mode"] in OCT_MODES]
    w(f"\nCorridor share against the 75-floor built row, October cells with at least 10 layouts: "
      f"{min(ratios):.1f} to {max(ratios):.1f} times the built W1.")
    ratios = [c["scalars"]["corridor_share"]["w1"] / bs["corridor_share"]["w1"]
              for c in dist["cells"] if c["n_scored"] >= 10 and c["mode"] == "tup"]
    if ratios:
        w(f"Tool use with practice asked, cells with at least 10 layouts: "
          f"{min(ratios):.1f} to {max(ratios):.1f} times the built W1.")
    w("")

    # T8: the two ungraded cases of the limitations section (archived outputs, git-ignored)
    w("## T8. Ungraded surplus-area cases (Opus 5.5, tool use, cores given)\n")
    arch = archive_root()
    if arch is None:
        w("Archive not found (data/probes-archive/full-run in the main checkout); not computed.\n")
    else:
        w(f"Read from {ARCHIVE_REL}/{GRADED_REL}/<floor>_given_rules_opus_tu_s1_output.json "
          "(git-ignored archive) and the committed instance outline.\n")
        body = []
        for fid in (544, 4877):
            rec = [r for r in rows if r["floor_id"] == fid and r["model"] == "opus"
                   and r["mode"] == "tu" and r["condition"] == "given"][0]
            out = json.loads((arch / GRADED_REL / f"{fid}_given_rules_opus_tu_s1_output.json").read_text(encoding="utf-8"))
            inst = json.loads((BENCH / "instances" / f"{fid}_given.json").read_text(encoding="utf-8"))
            outline = inst["outline"]
            corridors = out.get("corridors", [])
            ents = [d for d in out.get("doors", []) if d.get("kind") == "entrance"]
            served = 0.0
            unserved = 0.0
            for c in corridors:
                if any(door_poly_dist(d, c) <= 0.1 for d in ents if "segment" in d or "polygon" in d):
                    served += area(c)
                else:
                    unserved += area(c)
            balc = [rm["polygon"] for u in out["units"] for rm in u["rooms"] if rm["type"] == "balcony"]
            off = sum(1 for b in balc if poly_poly_dist(b, outline) > 0.05)
            body.append([fid, rec["graded_verdict"], len(corridors), f"{served:.2f}", f"{unserved:.2f}",
                         len(ents), len(balc), off, f"{sum(area(b) for b in balc):.2f}"])
        w(table(["floor", "grader verdict", "public corridors", "corridor m2 touched by an entrance door",
                 "corridor m2 touched by none", "entrance doors", "balconies",
                 "balconies more than 0.05 m from the outline", "balcony m2"], body))
        w("\nAn entrance door touches a corridor when its segment, or the boundary of its polygon, "
          "lies within 0.1 m of the corridor boundary.\n")
    return "\n".join(md) + "\n"


ARCHIVE_REL = "data/probes-archive/full-run"
GRADED_REL = "tools/probes/frontier/v1/harness/runs/full/graded"
ARCHIVES = ["data/probes-archive/full-run", "data/probes-archive/full-tu2"]


def run_file(rel: str) -> Path | None:
    """A row's output or grade_record path (relative to tools/probes/frontier/v1, or absolute),
    resolved in the first archive that holds it."""
    if Path(rel).is_absolute():
        return Path(rel) if Path(rel).exists() else None
    for a in ARCHIVES:
        for base in (ROOT, *ROOT.parents):
            p = base / a / "tools" / "probes" / "frontier" / "v1" / rel
            if p.exists():
                return p
    return None


def calls_log(r) -> list | None:
    """The run's grader calls, one dict per line of <output>.calls.jsonl; [] when the run has no
    log but its run folder is in an archive, None when no archive holds that folder."""
    p = run_file(r["output"] + ".calls.jsonl")
    if p is not None:
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    return [] if run_file(Path(r["output"]).parent.as_posix()) is not None else None


def practice_pass(r: dict) -> bool:
    return r.get("practice_verdict") == "PASS"


def both_pass(r: dict) -> bool:
    return practice_pass(r) and grader_pass(r)


def stray_kinds(rs) -> str:
    kinds = Counter()
    for r in rs:
        if r.get("stray"):
            for call in re.split(r"; (?=(?:Bash|Edit|Read|Grep|Glob|Write) )", r["stray"]):
                tool, _, rest = call.partition(" ")
                verb = rest.split(" ", 1)[0] if tool == "Bash" else ""
                verb = "env assignment" if "=" in verb else verb
                kinds[f"{tool} {verb}".strip()] += 1
    return ", ".join(f"{k} {v}" for k, v in sorted(kinds.items(), key=lambda kv: -kv[1]))


def archive_root() -> Path | None:
    for base in (ROOT, *ROOT.parents):
        p = base / ARCHIVE_REL
        if p.is_dir():
            return p
    return None


def area(poly) -> float:
    s = 0.0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def _pt_seg(p, a, b) -> float:
    ax, ay = a
    bx, by = b
    px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _edges(poly):
    return list(zip(poly, poly[1:] + poly[:1]))


def seg_poly_dist(seg, poly) -> float:
    a, b = seg
    d = min(_pt_seg(p, a, b) for p in poly)
    return min(d, min(min(_pt_seg(a, e0, e1), _pt_seg(b, e0, e1)) for e0, e1 in _edges(poly)))


def door_poly_dist(door, poly) -> float:
    """Distance from a door, given as a segment or as a polygon, to a polygon boundary."""
    if "segment" in door:
        return seg_poly_dist(door["segment"], poly)
    p = door["polygon"]
    return poly_poly_dist(p["exterior"] if isinstance(p, dict) else p, poly)


def poly_poly_dist(p, q) -> float:
    """Boundary-to-boundary distance by vertex-to-edge tests (exact for non-crossing boundaries)."""
    d1 = min(_pt_seg(v, e0, e1) for v in p for e0, e1 in _edges(q))
    d2 = min(_pt_seg(v, e0, e1) for v in q for e0, e1 in _edges(p))
    return min(d1, d2)


if __name__ == "__main__":
    text = main()
    if "--stdout" in sys.argv:
        sys.stdout.write(text)
    else:
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"wrote {OUT.relative_to(ROOT).as_posix()}")
