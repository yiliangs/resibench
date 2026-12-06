"""Write the list of stored runs to grade under freeze 18, one tasks file per set (freeze18-regrade-2026-12-03.md).

    python -E -B tasks.py [batch|stated|round1|earlier ...]

For each set (default: all four) the script reads the set's ledgers in their sibling records and, for each
row, the run folder its field "record" names, under the first folder at or above this file that holds
benchmark/harness/runs/freeze17-goal (the main checkout; untracked, only read). The plan text is taken
exactly as regrade.py and export_plans.py of rules-unstated-regrade-freeze16-2026-11-30 take it: the
vendor adapter's output_text over <run>/work and <run>/transcript.txt. The text is not written; each task
line records whether it was present, empty ("" or blank) or absent (None), and grade_plans.py reads it
again from the run folder. Writes tasks-<set>.jsonl in this folder: one line per run to grade, in ledger
order, {set, column, agent, cell, floor, seed, label, stem, timed_out, record, text}.

Which rows of a ledger are graded:
  batch    the rows named by freeze17-batch-grades-2026-12-03/plans-batch.jsonl (the valid runs: not timed
           out and first failure not parse under freeze 17), cells implicit-once and implicit-tools;
  stated   the rows named by rules-stated-batch-freeze16-final-2026-12-01/plans-batch.jsonl;
  round1   every row of the six regraded ledgers of first-round-stated-regrade-freeze16-2026-12-01;
  earlier  the rows of the four ledgers of rules-unstated-regrade-freeze16-2026-11-30 that did not time out
           and have plan text (the rule of that record's export_plans.py).
A row repeating the (vendor, cell, floor) of an earlier row is left out and counted, as
papers/paper2/f16/core.py does.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDIES = HERE.parent
ROOT = next(p for p in HERE.parents if (p / "benchmark" / "grade.py").is_file())
MAIN = next(p for p in (HERE, *HERE.parents) if (p / "benchmark" / "harness" / "runs" / "freeze17-goal").is_dir())
sys.path.insert(0, str(ROOT / "benchmark" / "harness"))
import contract  # noqa: E402

AGENTS = ("claude", "codex", "qwen")
F17 = STUDIES / "freeze17-batch-2026-12-03"
F17G = STUDIES / "freeze17-batch-grades-2026-12-03"
STATED = STUDIES / "rules-stated-batch-freeze16-final-2026-12-01"
F1 = STUDIES / "first-round-stated-regrade-freeze16-2026-12-01"
EARLIER = STUDIES / "rules-unstated-regrade-freeze16-2026-11-30"
# papers/paper2/f16/core.py ROUND1 and UNSTATED_TAGS
ROUND1 = [("claude", "explicit-once", "rerun-claude-f13"), ("claude", "explicit-grader", "rerun-claude-f13"),
          ("codex", "explicit-once", "rerun-codex-once-f13"), ("codex", "explicit-grader", "rerun-codex-f13"),
          ("qwen", "explicit-once", "rerun-qwen-f13"), ("qwen", "explicit-grader", "rerun-qwen-f13")]
EARLIER_TAGS = ("rerun-claude-f13", "rerun-codex-f13", "rerun-codex-once-f13", "rerun-qwen-f13")
SETS = ("batch", "stated", "round1", "earlier")


def read_jsonl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def ledgers(name):
    """[(tag, cells, ledger path, plans set or None)] of a set."""
    if name == "batch":
        plans = {(p["column"], p["floor"]) for p in read_jsonl(F17G / "plans-batch.jsonl")}
        return [(f"freeze17-{a}", ("implicit-once", "implicit-tools"), F17 / f"ledger-freeze17-{a}.jsonl", plans)
                for a in AGENTS]
    if name == "stated":
        plans = {(p["column"], p["floor"]) for p in read_jsonl(STATED / "plans-batch.jsonl")}
        return [(f"rerun-{a}-f16", ("explicit-once", "explicit-grader"), STATED / f"ledger-rerun-{a}-f16.jsonl",
                 plans) for a in AGENTS]
    if name == "round1":
        return [(tag, (c,), F1 / f"regraded-{tag}-{c}.jsonl", None) for _v, c, tag in ROUND1]
    if name == "earlier":
        return [(tag, ("implicit-once", "implicit-tools"), EARLIER / f"ledger-{tag}.jsonl", None)
                for tag in EARLIER_TAGS]
    raise SystemExit(f"unknown set {name}")


def plan_text(adapter, rec_dir):
    """The text regrade.py grades: the adapter's output_text over the run's work folder and transcript."""
    t = rec_dir / "transcript.txt"
    transcript = t.read_text(encoding="utf-8", errors="replace") if t.is_file() else ""
    return adapter.output_text(rec_dir / "work", transcript)


def build(name, adapters):
    tasks, dups, left = [], Counter(), Counter()
    for tag, cells, path, plans in ledgers(name):
        seen = set()
        for r in read_jsonl(path):
            if r["cell"] not in cells:
                continue
            v, fid, cell = r["vendor"], int(r["floor_id"]), r["cell"]
            col = f"{tag}|{cell}"
            if (v, cell, fid) in seen:
                dups[col] += 1
                continue
            seen.add((v, cell, fid))
            if plans is not None and (col, fid) not in plans:
                left[col] += 1
                continue
            record = r["record"].replace("\\", "/")
            rec_dir = MAIN / record
            if not rec_dir.is_dir():
                raise SystemExit(f"no run folder {record}")
            a = adapters.setdefault(v, contract.load_adapter(v))
            text = plan_text(a, rec_dir)
            kind = "none" if text is None else "empty" if not text.strip() else "present"
            timed = bool(r.get("timed_out"))
            if name == "earlier" and (timed or kind != "present"):
                left[col] += 1
                continue
            tasks.append({"set": name, "column": col, "agent": v, "cell": cell, "floor": fid, "seed": r["seed"],
                          "label": r["label"], "stem": f"{r['label']}_{fid}_{cell}_s{r['seed']}",
                          "timed_out": timed, "record": record, "text": kind})
    return tasks, dups, left


def main():
    names = sys.argv[1:] or list(SETS)
    adapters = {}
    for name in names:
        tasks, dups, left = build(name, adapters)
        (HERE / f"tasks-{name}.jsonl").write_text("".join(json.dumps(t) + "\n" for t in tasks), encoding="utf-8")
        cols = Counter(t["column"] for t in tasks)
        print(f"{name}: tasks {len(tasks)} ({', '.join(f'{c} {n}' for c, n in cols.items())}); "
              f"timed out {sum(t['timed_out'] for t in tasks)}; text empty "
              f"{sum(t['text'] == 'empty' for t in tasks)}, absent {sum(t['text'] == 'none' for t in tasks)}; "
              f"rows left out {sum(left.values())} {dict(left)}; repeated rows {sum(dups.values())} {dict(dups)}")


if __name__ == "__main__":
    main()
