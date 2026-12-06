"""Grade stored plans with the freeze-18 grader, rule set v2, and keep per plan the four verdicts, the
practice rules broken, every statement's status (with by_unit) and the architects' unit rows.

    python -E -B grade_plans.py built [--procs 6] [--limit N] [--out <file>]
    python -E -B grade_plans.py <set> [--procs 6] [--limit N] [--out <file>]     (set: batch, stated, round1, earlier)

Adapted from grade_plans.py of built-plans-per-statement-freeze16-2026-12-01. The grader is that of the
checkout holding this file (the first folder above it with benchmark/grade.py), which must stand at freeze
18; the working directory is set to that checkout's root, as the harness expects. "built" grades the built
plan of each of the 150 floors of instances/rerun150 through run.py's StubParticipant (the built answer
restated in the wall format by walls/reverse.py). A set grades the runs of tasks-<set>.jsonl (tasks.py): the
plan text is read again from the run folder under the main checkout (as tasks.py locates it) through the
vendor adapter's output_text, and graded with the ledger's timed_out, as regrade.py does. Both go through
run.grade_text (walls.grade_spec, then grade.grade_record) with ruleset "v2". Writes grades-<set>.jsonl.gz
in this folder (or --out), gzip header mtime 0, so two runs write byte-identical files. Reads only otherwise.
"""
from __future__ import annotations

import gzip
import io
import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / "benchmark" / "grade.py").is_file())
MAIN = next(p for p in (HERE, *HERE.parents) if (p / "benchmark" / "harness" / "runs" / "freeze17-goal").is_dir())
sys.path.insert(0, str(ROOT / "benchmark" / "harness"))

KEEP = ("verdict", "first_failure", "practice_verdict", "practice_first_failure", "practice_rules_broken",
        "preference_verdict", "preference_first_failure", "architect_verdict", "architect_first_failure", "ruleset",
        "unit_scores")
_M = {}


def mods():
    if not _M:
        os.chdir(ROOT)
        import bench
        import contract
        R = bench.load_run()
        _M.update(R=R, G=R.load_grader(), contract=contract, adapters={})
    return _M


def repeated_points(G, text):
    """Wall points equal to the point before them in the text's walls (the points freeze 17 drops), or None
    when the text holds no wall-format object."""
    try:
        sub = G.first_json(text) if isinstance(text, str) else None
    except ValueError:
        return None
    if not isinstance(sub, dict) or not isinstance(sub.get("walls"), list):
        return None
    n = 0
    for w in sub["walls"]:
        p = w.get("path") if isinstance(w, dict) else None
        if isinstance(p, list):
            try:
                n += sum(1 for j in range(1, len(p)) if math.dist(p[j - 1], p[j]) == 0)
            except (TypeError, ValueError):
                pass
    return n


def job(task):
    m = mods()
    R, G = m["R"], m["G"]
    fid = task["floor"]
    base = {k: task[k] for k in ("column", "agent", "floor", "stem", "timed_out") if k in task}
    try:
        inst = json.loads((R.INSTANCES / f"{fid}_{R.CONDITION}.json").read_text(encoding="utf-8"))
        if task["column"] == "built":
            text = R.make_participant("stub", fid, instances_dir=R.INSTANCES).respond("").text
        else:
            a = m["adapters"].setdefault(task["agent"], m["contract"].load_adapter(task["agent"]))
            rec_dir = MAIN / task["record"]
            t = rec_dir / "transcript.txt"
            transcript = t.read_text(encoding="utf-8", errors="replace") if t.is_file() else ""
            text = a.output_text(rec_dir / "work", transcript)
        rec, _ans, _rep = R.grade_text(inst, text, f"{task.get('label', 'built')}_{task.get('cell', 'built')}",
                                       timed_out=bool(task.get("timed_out")), ruleset="v2")
        keep = {k: rec.get(k) for k in KEEP}
        keep["statements"] = [{k: s.get(k) for k in ("id", "tier", "type", "status", "by_unit")}
                              for s in rec.get("statements") or []]
        fmt = rec.get("format") or {}
        keep["format_error"] = (fmt.get("parse_error") or fmt.get("converter_error") or None)
        keep["repeated_points"] = repeated_points(G, text)
        return {**base, **keep}
    except Exception as ex:  # noqa: BLE001
        return {**base, "error": f"{type(ex).__name__}: {str(ex)[:300]}"}


def main():
    a = sys.argv[1:]
    procs = int(a[a.index("--procs") + 1]) if "--procs" in a else 1
    limit = int(a[a.index("--limit") + 1]) if "--limit" in a else None
    name = a[0]
    out = Path(a[a.index("--out") + 1]).resolve() if "--out" in a else HERE / f"grades-{name}.jsonl.gz"
    if name == "built":
        R = mods()["R"]
        man = json.loads((R.INSTANCES / "manifest.json").read_text(encoding="utf-8"))
        tasks = [{"column": "built", "agent": "built", "floor": x["floor_id"]} for x in man["instances"]]
    else:
        tasks = [json.loads(x) for x in (HERE / f"tasks-{name}.jsonl").read_text(encoding="utf-8").splitlines()
                 if x.strip()]
    tasks = tasks[:limit] if limit else tasks
    if procs > 1:
        from multiprocessing import Pool
        with Pool(min(procs, 6)) as p:
            res = list(p.imap(job, tasks, chunksize=1))
    else:
        res = [job(t) for t in tasks]
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as f:
        f.write("".join(json.dumps(x) + "\n" for x in res).encode("utf-8"))
    out.write_bytes(buf.getvalue())
    print(f"{name}: plans {len(res)}, errors {sum('error' in x for x in res)}, "
          f"unit rows {sum(len(x.get('unit_scores') or []) for x in res)}, "
          f"law pass {sum(x.get('verdict') == 'PASS' for x in res)}")


if __name__ == "__main__":
    main()
