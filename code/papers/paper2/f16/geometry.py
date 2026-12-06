"""The measures of ../f13/geometry.py (corridors, controlled unit corridor excess, uncounted places,
kitchens and the exposed corner, against the built plans) on the plans of record of rule set v2.

From the repository root (a worktree or the main checkout):

    python -E -B papers/paper2/f16/geometry.py [--cache <dir>] [--boot 2000] [--workers 4]

Writes geometry.md and geometry.json beside this file. Every measure, table and bootstrap is the code of
../f13/geometry.py, loaded as a module and run by its own main(); this file changes only what it reads:

- rows: the committed ledgers of the plans of record, the freeze-17 batch with the rules unstated
  (records/benchmark-studies/freeze17-batch-2026-12-03/ledger-freeze17-<agent>.jsonl, implicit-once and
  implicit-tools) and the batch with the rules stated (rules-stated-batch-freeze16-final-2026-12-01/
  ledger-rerun-<agent>-f16.jsonl, explicit-once and explicit-grader), the first row per (agent, cell, floor)
  as papers/paper2/f16/core.py keeps it; the plan of each row is <record>/work/layout.json of the main
  checkout, as before.
- "all-tier pass": the freeze-18 grade row of the plan (records/benchmark-studies/freeze18-regrade-2026-12-03/
  grades-batch.jsonl.gz for the rules-unstated cells, grades-stated.jsonl.gz for the stated cells, by column
  and floor) passes all three verdicts of rule set v2, as benchmark/tables.all_three reads them (clause
  V2-ALL-THREE, core.py's "all three"), in place of the code, practice and judgment verdicts of rule set v1;
  a run stopped at the time limit, or whose plan has no grade row or does not convert, passes none.
- the grader: benchmark/grade.py and benchmark/walls of this checkout, imported before
  ../f13/geometry.py so that its `import grade` is this one.

--workers fills the per-plan cache of ../f13/geometry.py in parallel (at most 4) before main() reads it; the
cache is keyed by plan text, so the result is the same with any worker count.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import importlib.util
import io
import json
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REC = REPO / "records" / "benchmark-studies"
LEDGER_FILES = ([REC / "freeze17-batch-2026-12-03" / f"ledger-freeze17-{v}.jsonl" for v in ("claude", "codex", "qwen")]
                + [REC / "rules-stated-batch-freeze16-final-2026-12-01" / f"ledger-rerun-{v}-f16.jsonl"
                   for v in ("claude", "codex", "qwen")])
CELLS = {"freeze17": ("implicit-once", "implicit-tools"), "rerun": ("explicit-once", "explicit-grader")}
F18 = REC / "freeze18-regrade-2026-12-03"

sys.path.insert(0, str(REPO / "benchmark"))
import grade as _G  # noqa: E402,F401  this checkout's grader, so that ../f13/geometry.py imports it
import tables as _T  # noqa: E402  tables.all_three, the clause function of clause V2-ALL-THREE

_spec = importlib.util.spec_from_file_location("f13geometry", HERE.parent / "f13" / "geometry.py")
M = importlib.util.module_from_spec(_spec)
sys.modules["f13geometry"] = M
_spec.loader.exec_module(M)


def grades18():
    """The freeze-18 grade rows of the plans of record, by (column, floor); a column is <ledger tag>|<cell>."""
    out = {}
    for name in ("batch", "stated"):
        with gzip.open(F18 / f"grades-{name}.jsonl.gz", "rt", encoding="utf-8") as f:
            for line in f:
                g = json.loads(line)
                out[(g["column"], g["floor"])] = g
    return out


def load_rows():
    """The first row per (vendor, cell, floor) of the committed ledgers of record."""
    rows = {}
    for p in LEDGER_FILES:
        cells = CELLS["freeze17" if "freeze17" in p.name else "rerun"]
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r["cell"] not in cells:
                continue
            r["tag"] = p.stem.removeprefix("ledger-")
            rows.setdefault((r["vendor"], r["cell"], int(r["floor_id"])), r)
    return rows


_plan_rows = M.plan_rows


def plan_rows(cache):
    rows, grades = load_rows(), grades18()
    out = _plan_rows(cache)
    for p in out:
        r = rows[(p["vendor"], p["cell"], p["fid"])]
        g = grades.get((f"{r['tag']}|{r['cell']}", p["fid"]))
        p["allpass"] = (not r.get("timed_out")) and g is not None and g.get("format_error") is None \
            and g.get("statements") is not None and _T.all_three(g)
    return out


M.LEDGERS = [str(p.relative_to(REPO)).replace("\\", "/") for p in LEDGER_FILES]
M.load_rows = load_rows
M.plan_rows = plan_rows
M.HERE = HERE


def warm(task):
    cache, kind, fid, text = task
    cache = Path(cache)
    if kind == "plan":
        h = hashlib.sha256(f"{fid}\n{text}".encode("utf-8")).hexdigest()[:24]
        with contextlib.redirect_stdout(io.StringIO()):
            M.cached(cache, f"plan_{h}", lambda: M.plan_geometry(M.inst_of(fid), text))
            M.corridor_polys(cache, h, fid, text)
    elif kind == "built":
        M.built_geometry(cache, fid)
        M.built_pv(cache, fid)
    return fid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, default=Path(tempfile.gettempdir()) / "f16geom")
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    tasks = []
    for (v, c, fid), r in sorted(load_rows().items()):
        lay = M.ROOT / str(r.get("record") or "").replace("\\", "/") / "work" / "layout.json"
        if r.get("record") and lay.is_file():
            tasks.append((str(a.cache), "plan", fid, lay.read_text(encoding="utf-8", errors="replace")))
    tasks += [(str(a.cache), "built", f, None) for f in sorted({t[2] for t in tasks})]
    with ProcessPoolExecutor(max_workers=max(1, min(a.workers, 4))) as ex:
        list(ex.map(warm, tasks, chunksize=4))
    sys.argv = [sys.argv[0], "--cache", str(a.cache), "--boot", str(a.boot)]
    M.main()
    md = HERE / "geometry.md"
    L = md.read_text(encoding="utf-8").splitlines()
    L[0] = "# Rule set v2 plans of record: corridors, uncounted places and kitchens against the built plans"
    L[2] = ("Generated by `python -E -B papers/paper2/f16/geometry.py`, the code of `papers/paper2/f13/geometry.py` "
            "on the ledgers of record of rule set v2 (definitions in both docstrings); \"all-tier pass\" is a plan that "
            f"passes the law, practice and architects' verdicts of rule set v2 in its freeze-18 grade row. Bootstrap B = {a.boot} over floors, seed {M.SEED}.")
    md.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
