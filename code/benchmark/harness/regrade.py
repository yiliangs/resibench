"""Regrade the saved outputs of a finished run folder with the current grader, into a new folder.

  python -E benchmark/harness/regrade.py <run folder> --out <new folder> [--cells implicit-once,implicit-tools] [--limit N] [--ruleset NAME]

For each ledger row of the selected cells (default freeze.POOL_CELLS) the saved output is read as
the bench reads it (the vendor adapter's output_text over <run>/<label>/<floor>_<cell>_s<seed>/work
and transcript.txt) and graded through run.grade_text, timed-out runs as timed out; a run that left
no answer file grades as the same parse failure, so a regraded ledger keeps every failure. No model
is called and no container is started. <out>/ledger.jsonl holds each row with its fields kept, its
grade fields replaced (bench.grade_fields) and a `regrade` record: the current shared freeze and
instrument_sha256, the vendor part, its vendor_sha256 and vendor_core_sha256 (freeze.core_sha256),
the sha256 of the prompt rendered now for that floor and cell, the source ledger, the commit, the
date and the rule set graded by (--ruleset, default the grader's, grade.RULESET). freeze.poolable reads that record (clause:C-FREEZE-POOL). <out>/grade/ holds the grade
records, <out>/summary.json each label's and cell's rates (bench.rate_table).

The instrument is checked first, as the bench checks it, per vendor (exit 77 on a mismatch). The
source folder is evidence and is never written: --out may not be inside it, and an --out that
already holds a ledger is refused (agent judgment: a regrade is one record, never appended to).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date as _date
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import bench  # noqa: E402
import cells as C  # noqa: E402
import contract  # noqa: E402
import freeze  # noqa: E402


def regrade(src, out, cells=freeze.POOL_CELLS, limit=None, ruleset=None) -> dict:
    """Regrade src's ledger into out (module docstring) by ruleset (None: the grader's default);
    returns the summary. Raises
    freeze.Mismatch on an instrument that does not hold and ValueError on a refused --out."""
    src, out = Path(src).resolve(), Path(out).resolve()
    if out == src or out.is_relative_to(src):
        raise ValueError(f"--out {out} is inside the source {src}, which is never written")
    if (out / "ledger.jsonl").exists():
        raise ValueError(f"{out / 'ledger.jsonl'} exists: regrade into a new --out folder")
    cells = [C.cell(c).name for c in cells]
    rows = [r for r in bench.read_jsonl(src / "ledger.jsonl") if r["cell"] in cells]
    if not rows:
        raise ValueError(f"{src / 'ledger.jsonl'} holds no row of {', '.join(cells)}")
    rows = rows[:limit] if limit else rows
    benches = {}
    for v in sorted({r["vendor"] for r in rows}):
        b = bench.Bench(contract.load_adapter(v), out, {}, label=v)
        b.verify()
        benches[v] = b
    R = bench.load_run()
    (out / "grade").mkdir(parents=True, exist_ok=True)
    new = []
    for r in rows:
        b = benches[r["vendor"]]
        snap = b.verify()
        fid, cell, seed, label = r["floor_id"], r["cell"], r["seed"], r["label"]
        inst, prompt, _ = b.prompt(fid, cell)
        rec_dir = src / label / f"{fid}_{cell}_s{seed}"
        if not rec_dir.is_dir():
            raise ValueError(f"no record folder {rec_dir} for the ledger row {label} {fid} {cell} s{seed}")
        t = rec_dir / "transcript.txt"
        transcript = t.read_text(encoding="utf-8", errors="replace") if t.is_file() else ""
        text = b.adapter.output_text(rec_dir / "work", transcript)
        rec, _, _ = R.grade_text(inst, text, f"{label}_{cell}", timed_out=bool(r.get("timed_out")),
                               ruleset=ruleset)
        (out / "grade" / f"{label}_{fid}_{cell}_s{seed}.json").write_text(json.dumps(rec, indent=1),
                                                                         encoding="utf-8")
        new.append({**r, **bench.grade_fields(rec), "regrade": {
            "freeze": snap.freeze, "instrument_sha256": snap.instrument_sha256,
            "vendor_part": snap.vendor_part, "vendor_sha256": snap.vendor_sha256,
            "vendor_core_sha256": freeze.core_sha256(snap.vendor, snap.vendor_hashes),
            "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            "from": str(src / "ledger.jsonl"), "git_commit": freeze.git_state()["git_commit"],
            "date": _date.today().isoformat(), "ruleset": rec["ruleset"]}})
    (out / "ledger.jsonl").write_text("".join(json.dumps(r) + "\n" for r in new), encoding="utf-8")
    summary = {}
    for label in sorted({r["label"] for r in new}):
        for cell in cells:
            mine = [r for r in new if r["label"] == label and r["cell"] == cell]
            if mine:
                summary.setdefault(label, {})[cell] = {
                    "runs": len(mine), "rates": bench.rate_table(mine),
                    "prompt_unchanged": sum(r["prompt_sha256"] == r["regrade"]["prompt_sha256"] for r in mine),
                    "verdict_changed": sum(r["verdict"] != o["verdict"] for r, o in zip(new, rows)
                                           if r["label"] == label and r["cell"] == cell)}
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run", type=Path, help="the finished run folder (its ledger.jsonl and record folders)")
    ap.add_argument("--out", type=Path, required=True, help="a new folder, outside the run folder")
    ap.add_argument("--cells", default=",".join(freeze.POOL_CELLS))
    ap.add_argument("--limit", type=int, help="regrade only the first N selected rows (a smoke run)")
    ap.add_argument("--ruleset", help="the rule set to grade by (default the grader's, grade.RULESET)")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        summary = regrade(a.run, a.out, a.cells.split(","), a.limit, a.ruleset)
    except freeze.Mismatch as e:
        print(f"refused: {e}", flush=True)
        return bench.EXIT_FREEZE
    except ValueError as e:
        print(f"refused: {e}", flush=True)
        return 2
    for label, cs in summary.items():
        for cell, s in cs.items():
            print(f"{label} {cell}: {s['runs']} runs, prompt unchanged {s['prompt_unchanged']}, verdict changed "
                  f"{s['verdict_changed']}; " + ", ".join(f"{n} {v['pass']}/{v['runs']}" for n, v in s["rates"].items()),
                  flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
