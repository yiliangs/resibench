"""Batch runner for the vendors' coding agents: instance x cell x vendor x seed.

  python -E benchmark/harness/bench.py --vendor claude --config '{"model": "opus"}' \\
      --out DIR [--time-limit S] [--cells all|a,b] [--floors 452,88 | --all-blocks] [--seeds 1] [--pool 2]
      [--label L] [--past-calibration] [--repeat FLOOR:CELL[:SEED],...]

Per run the bench makes a new container of the vendor's image (sandbox.py) whose work folder
holds only the prompt file (cells.PROMPT_NAME: the cell's prompt, which carries the instance, and
the footer) and whose home holds only the adapter's home files; in the grader cell it adds the
protected grader (grader_tool.py). It launches the adapter's command there, kills the container at
the time limit (default cells.TIME_LIMIT_S, a guard the agent is not told), copies the work folder
into the run's record folder, deletes the container, grades the answer through run.grade_text
(the wall-format path) and appends one row to <out>/ledger.jsonl, with the agent version and the
image id read once per bench, the model the agent reports (model_id) and the instrument freeze:
the shared freeze and the adapter's vendor part. Before the first run the bench checks the shared
part and its vendor's part against FREEZE.toml (freeze.py) and refuses to start, exit 77, on a
mismatch, on an instance file that differs from the manifest, or on a ledger holding rows of
another shared freeze or of its vendor in another part; the grader cell's container gets the
verified grader files. A key (label, floor, cell, seed) already in the ledger is
skipped, so a rerun resumes. A run that ends on the vendor's usage limit is not a sample: it is
not logged, no further run is launched, and the bench exits 75. A run stopped at the time limit is
logged with timed_out true, its answer file graded as it stands (no file: parse_error "no answer
in time"), and it fails every rate. --pool is explicit, default 2 (shared machine).

Without --floors the floors run in the manifest's block order under the stop rule of cells.py:
after each completed block of a cell, the Wilson interval of each rate in RATES is computed over
every run of the cell logged in its completed blocks (timed-out and invalid-output runs count as
failures), and the cell stops once every half-width is at most cells.STOP_HALF_WIDTH, or at its
block cap (Cell.block_cap of cells.CELLS). A cell with Cell.stop_rule False runs every block up
to its cap; every cell under --all-blocks runs every block.
The decision is recomputed from the ledger alone, so a resume reaches the same one; a usage-limit
stop is not a block end. <out>/summary.json holds, per label and cell, the blocks completed and
the block limit, the floors, each rate with its interval and how the cell ended ("stop rule",
"block cap" or "all blocks"), and the timed-out runs, in all and per block. --floors runs the
named floors once each, without the rule.

Calibration pause: once every cell has completed block 1, a timed-out run in block 1 stops the
bench with exit 76 before block 2, naming the runs; the decision is read from the ledger, so a
resume pauses again. --repeat moves the named rows to <out>/dropped.jsonl (their record folders
renamed *.dropped-N) so that the next run of the bench launches them again, under the raised
--time-limit; --past-calibration continues without repeating.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date as _date
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import cells as C  # noqa: E402
import contract  # noqa: E402
import freeze  # noqa: E402
import grader_tool  # noqa: E402
import sandbox  # noqa: E402

EXIT_USAGE_LIMIT = 75
EXIT_CALIBRATION = 76
EXIT_FREEZE = 77
POOL = 2   # the work-item brief (2026-11-15) on a shared machine, where a pool never defaults to every core (the first author)


def load_run():
    mod = sys.modules.get("frontier_v1_run")
    if mod is None:
        spec = importlib.util.spec_from_file_location("frontier_v1_run", HERE / "run.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    return mod


def key(r):
    return (r["label"], r["floor_id"], r["cell"], r["seed"])


# The rates the paper reports per cell, read from the ledger row: one per verdict of the three
# tiers (clause C-THREE-VERDICTS): code-ladder pass (verdict), practice pass (practice_verdict,
# graded at grade.PRACTICE_RATE), preference pass (preference_verdict), architects' pass
# (architect_verdict, a pass in rule set f13), and "all", every tier
# passing (agent judgment, 2026-11-22: it replaces "both" of two tiers as the joint rate). A run
# with no readable answer has no verdict PASS, and a timed-out run counts as no pass whatever its
# file grades, so either is a failure of every rate.
VERDICTS = {"code": "verdict", "practice": "practice_verdict", "preference": "preference_verdict",
            "architects": "architect_verdict"}
RATES = {
    **{name: (lambda r, f=f: not r.get("timed_out") and r[f] == "PASS") for name, f in VERDICTS.items()},
    "all": lambda r: not r.get("timed_out") and all(r[f] == "PASS" for f in VERDICTS.values()),
}


def blocks(manifest):
    """The manifest's run order cut into blocks of cells.BLOCK_SIZE floors; refuses an order whose
    blocks do not hold an equal share of every size group."""
    group = {r["floor_id"]: r["group"] for r in manifest["instances"]}
    order = [r["floor_id"] for r in manifest["order"]]
    out = [order[i:i + C.BLOCK_SIZE] for i in range(0, len(order), C.BLOCK_SIZE)]
    names = sorted(set(group.values()))
    for i, b in enumerate(out):
        counts = [sum(group[f] == g for f in b) for g in names]
        if len(b) != C.BLOCK_SIZE or len(set(counts)) != 1:
            raise ValueError(f"block {i + 1} of the order holds {dict(zip(names, counts))}")
    return out


def cell_state(rows, label, cell, blocks_, seeds=1, all_blocks=False):
    """The stop-rule state of one (label, cell) from the ledger rows alone. A cell runs at most
    block_limit blocks: every block under all_blocks, else the cell's block cap (cells.CELLS), and
    the rule is read only in a cell with Cell.stop_rule. The rule is read at each completed block
    in order but the limit; the counted runs are those of the blocks up to the decision. ended is
    "stop rule", "block cap" (a capped cell that reached its cap), "all blocks", or None while the
    cell is open."""
    mine = {(r["floor_id"], r["seed"]): r for r in rows if r["label"] == label and r["cell"] == cell}
    c = C.CELLS[cell]
    rule = not all_blocks and c.stop_rule
    limit = len(blocks_) if all_blocks else min(c.block_cap, len(blocks_))
    counted, done, ended, timed = [], 0, None, []
    for b in blocks_[:limit]:
        runs = [mine.get((f, s)) for f in b for s in range(1, seeds + 1)]
        if None in runs:
            break
        counted += runs
        timed.append(sum(bool(r.get("timed_out")) for r in runs))
        done += 1
        if rule and done < limit and all(v["half_width"] <= C.STOP_HALF_WIDTH for v in rate_table(counted).values()):
            ended = "stop rule"
            break
    if ended is None and done == limit:
        ended = "all blocks" if limit == len(blocks_) else "block cap"
    return {"blocks_completed": done, "block_limit": limit, "floors": len({r["floor_id"] for r in counted}),
            "runs": len(counted), "rule_applies": rule, "ended": ended, "rates": rate_table(counted),
            "timed_out": sum(timed), "timed_out_by_block": timed}


def calibration_hits(rows, label, cells, block):
    """The runs of the label's cells on the floors of block (block 1) that hit the time limit."""
    floors = set(block)
    return [r for r in rows if r["label"] == label and r["cell"] in cells and r["floor_id"] in floors
            and r.get("timed_out")]


def pass_within(rows, label, cell, t_s):
    """The cumulative pass share within t_s seconds of each rate of RATES for one (label, cell):
    a run passes if it passes the rate and its wall_s is at most t_s; the denominator is every
    logged run of the cell."""
    mine = [r for r in rows if r["label"] == label and r["cell"] == cell]
    out = {}
    for name, ok in RATES.items():
        k = sum(ok(r) and r["wall_s"] <= t_s for r in mine)
        out[name] = {"pass": k, "runs": len(mine), "share": k / len(mine) if mine else None}
    return out


def rate_table(runs):
    """Each rate of RATES over the runs, with its Wilson interval (unrounded)."""
    out = {}
    for name, ok in RATES.items():
        k, n = sum(ok(r) for r in runs), len(runs)
        lo, hi = C.wilson(k, n)
        out[name] = {"pass": k, "runs": n, "rate": k / n if n else None, "low": lo, "high": hi,
                     "half_width": (hi - lo) / 2}
    return out


def grade_fields(rec):
    """The fields of a ledger row that come from the grade record (the bench and regrade.py)."""
    return {k: rec[k] for k in ("verdict", "first_failure", "feasibility", "practice_verdict",
                                "preference_verdict", "architect_verdict", "format")}


def read_jsonl(p):
    p = Path(p)
    if not p.is_file():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


class Bench:
    def __init__(self, adapter, out, config, time_limit_s=C.TIME_LIMIT_S, label=None, instances_dir=None):
        self.adapter, self.out, self.config = adapter, Path(out), dict(config)
        self.time_limit_s = float(time_limit_s)
        self.label = label or adapter.name
        self.R = load_run()
        self.instances_dir = Path(instances_dir or self.R.INSTANCES)
        self._info = None
        self._snap = self._fields = None
        self.ledger = self.out / "ledger.jsonl"
        self.stop = threading.Event()
        self.reset = None
        self.lock = threading.Lock()

    def verify(self):
        """The freeze snapshot of the shared part and the adapter's vendor part, checked once per
        bench: refuses (freeze.Mismatch) an instrument that does not match FREEZE.toml and a ledger
        holding rows of another shared freeze or of this vendor in another part."""
        with self.lock:
            if self._snap is None:
                snap = freeze.check(vendor=self.adapter.name).require()
                freeze.refuse_other_freezes(read_jsonl(self.ledger), snap, self.ledger)
                self._snap, self._fields = snap, freeze.record(snap)
            return self._snap

    def instance(self, fid):
        """The bytes of the floor's instance file, refused unless they match the frozen manifest."""
        p = self.instances_dir / f"{fid}_{self.R.CONDITION}.json"
        b = p.read_bytes()
        if freeze.digest(b) != self.verify().instances.get(fid):
            raise freeze.Mismatch(f"{p} is not the instance of floor {fid} in the frozen manifest")
        return b

    def prompt(self, fid, cell):
        c = C.cell(cell)
        inst = json.loads(self.instance(fid))
        cmd = grader_tool.COMMAND if c.grader else None
        return inst, self.R.render(inst, cell).rstrip() + "\n" + C.footer(c, cmd), cmd

    def agent_info(self):
        """(image id, version string or None, None or why there is none), read once per bench from
        the vendor image. A version command that printed nothing is "no output, exit N"."""
        with self.lock:
            if self._info is None:
                self._info = sandbox.agent_info(self.adapter.image, self.adapter.version_argv(self.config))
            return self._info

    def entries(self, fid, cell, prompt):
        """What the run's container starts with besides the image: the prompt file in the work
        folder, the adapter's home files (owned by the agent, readable by it only) and, in the
        grader cell, the protected grader."""
        E, uid = sandbox.Entry, sandbox.UID
        out = [E(sandbox.WORK / C.PROMPT_NAME, prompt, 0o644, uid)]
        for rel, local in sorted(self.adapter.home_files(self.config).items()):
            rel = PurePosixPath(rel)
            out += [E(sandbox.HOME / d, None, 0o700, uid) for d in reversed(rel.parents) if str(d) != "."]
            out.append(E(sandbox.HOME / rel, Path(local).read_bytes(), 0o600, uid))
        if C.cell(cell).grader:
            out += grader_tool.entries(self.instance(fid), self.verify(), C.GRADER_CAP, C.cell(cell).ruleset)
        return out

    def run_one(self, fid, cell, seed, prepared=None):
        """One run; returns a status string. prepared is (inst, prompt, grader command)."""
        if self.stop.is_set():
            return "not launched"
        k = (self.label, fid, cell, seed)
        with self.lock:
            if k in {key(r) for r in read_jsonl(self.ledger)}:
                return "already logged"
        c = C.cell(cell)
        inst, prompt, gcmd = prepared or self.prompt(fid, cell)
        rec_dir = self.out / self.label / f"{fid}_{cell}_s{seed}"
        if rec_dir.exists():
            shutil.rmtree(rec_dir)
        rec_dir.mkdir(parents=True)
        pb = prompt.encode("utf-8")
        spec = contract.RunSpec(sandbox.WORK, pb, c.policy(gcmd), self.time_limit_s, self.config,
                                sandbox.proxy_env(self.adapter.name))
        launch = self.adapter.launch(spec)
        image_id, version, version_error = self.agent_info()
        entries = self.entries(fid, cell, pb)
        (rec_dir / "launch.json").write_text(json.dumps({"argv": launch.argv, "cwd": str(spec.work_dir),
                                                         "image": self.adapter.image, "image_id": image_id,
                                                         "freeze": self._fields["freeze"],
                                                         "instrument_sha256": self._fields["instrument_sha256"],
                                                         "vendor_part": self._fields["vendor_part"],
                                                         "vendor_sha256": self._fields["vendor_sha256"]},
                                                        indent=1), encoding="utf-8")
        log = rec_dir / "grader_calls.jsonl"
        with sandbox.Container(self.adapter.image, self.adapter.name) as box:
            box.put(entries)
            t0 = time.time()
            code, timed_out = box.run(launch.argv, launch.env, launch.stdin, self.time_limit_s,
                                      rec_dir / "transcript.txt", rec_dir / "stderr.txt")
            wall = round(time.time() - t0, 1)
            box.get_dir(spec.work_dir, rec_dir / "work")
            if c.grader:
                log.write_bytes(box.get_file(grader_tool.LOG) or b"")
        transcript = (rec_dir / "transcript.txt").read_text(encoding="utf-8", errors="replace")
        stderr = (rec_dir / "stderr.txt").read_text(encoding="utf-8", errors="replace")
        reset = self.adapter.usage_limit(transcript, stderr)
        text = self.adapter.output_text(rec_dir / "work", transcript)
        if reset is not None:
            self.stop.set()
            self.reset = reset
            return f"usage limit, not a sample; resets {reset or 'at an unstated time'}"
        rec, ans, _ = self.R.grade_text(inst, text, f"{self.label}_{cell}", timed_out=timed_out,
                                        ruleset=c.ruleset)
        (rec_dir / "grade.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        if ans is not None:
            (rec_dir / "answer.json").write_text(json.dumps(ans), encoding="utf-8")
        row = {"label": self.label, "vendor": self.adapter.name, "floor_id": fid, "cell": cell,
               "prompt": c.prompt, "mode": c.mode, "grader": c.grader, "seed": seed,
               "date": _date.today().isoformat(), "agent_version": version, "version_error": version_error,
               "image": self.adapter.image, "image_id": image_id, "config": self.config,
               "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
               "argv": launch.argv, "time_limit_s": self.time_limit_s, "wall_s": wall,
               "timed_out": timed_out, "exit_code": code, "output_found": text is not None,
               "output_chars": len(text) if text is not None else None,
               "grader_calls": len(grader_tool.calls(log)) if c.grader else None,
               "usage": self.adapter.usage(transcript), "record": str(rec_dir), **grade_fields(rec),
               "model_id": self.adapter.model_id(transcript), **self._fields}
        with self.lock:
            with open(self.ledger, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")
        return f"logged: {rec['verdict']}, wall {wall} s" + (", timed out" if timed_out else "")

    def run(self, keys, pool=POOL):
        """keys: (floor_id, cell, seed). Prompts are rendered before the pool starts: rendering
        execs the grader module, which races on sys.modules across threads."""
        self.verify()
        self.out.mkdir(parents=True, exist_ok=True)
        jobs = [(fid, cell, seed, self.prompt(fid, cell)) for fid, cell, seed in keys]

        def job(j):
            try:
                s = self.run_one(*j)
            except contract.NotDrafted:
                raise
            except Exception as e:   # one broken run must not take the pool down
                s = f"bench error, not logged: {type(e).__name__}: {e}"
            print(f"{self.label} {j[0]} {j[1]} s{j[2]}: {s}", flush=True)
            return s
        with ThreadPoolExecutor(max_workers=max(1, pool)) as ex:
            res = list(ex.map(job, jobs))
        if self.stop.is_set():
            print(f"usage limit hit; no further run launched; resets {self.reset or 'at an unstated time'}",
                  flush=True)
            return EXIT_USAGE_LIMIT
        return 0 if all(r.startswith(("logged", "already")) for r in res) else 1

    def run_blocks(self, cells, blocks_, seeds=1, pool=POOL, all_blocks=False, past_calibration=False):
        """Run the cells block by block under the stop rule; each round runs the next block of
        every cell still open, then the rule is read again from the ledger. Block 1 (the
        calibration) completes in every cell before block 2 starts in any; then a timed-out run
        of block 1 is the calibration pause (EXIT_CALIBRATION) unless past_calibration."""
        while True:
            states = self.summarise(cells, blocks_, seeds, all_blocks)
            keys = [(f, c, s) for c in cells if states[c]["ended"] is None
                    for f in blocks_[states[c]["blocks_completed"]] for s in range(1, seeds + 1)]
            if any(states[c]["blocks_completed"] == 0 for c in cells):
                keys = [k for k in keys if k[0] in set(blocks_[0])]
            elif not past_calibration and (hits := calibration_hits(read_jsonl(self.ledger), self.label,
                                                                    cells, blocks_[0])):
                print(f"calibration pause: {len(hits)} run(s) of block 1 hit the time limit: "
                      + ", ".join(f"{r['floor_id']}:{r['cell']}:{r['seed']} ({r.get('wall_s')} s of "
                                  f"{r.get('time_limit_s')} s)" for r in hits)
                      + ". If the agent was still producing output, raise --time-limit and repeat them "
                      "with --repeat; otherwise rerun with --past-calibration.", flush=True)
                return EXIT_CALIBRATION
            if not keys:
                return 0
            rc = self.run(keys, pool)
            if rc:      # a usage limit or a run not logged: the block is not complete
                self.summarise(cells, blocks_, seeds, all_blocks)
                return rc

    def drop(self, keys):
        """Move the label's rows of keys (floor_id, cell, seed) from the ledger to <out>/dropped.jsonl
        and rename their record folders *.dropped-N, so that the bench launches them again. Refuses
        a key with no row."""
        rows = read_jsonl(self.ledger)
        want = {(self.label, f, c, s) for f, c, s in keys}
        missing = want - {key(r) for r in rows}
        if missing:
            raise ValueError(f"no ledger row for {sorted(missing)}")
        gone = [r for r in rows if key(r) in want]
        for r in gone:
            rec = Path(r["record"]) if r.get("record") else None
            if rec is not None and rec.exists():
                n = 1
                while rec.with_name(f"{rec.name}.dropped-{n}").exists():
                    n += 1
                r["record"] = str(rec.rename(rec.with_name(f"{rec.name}.dropped-{n}")))
        with open(self.out / "dropped.jsonl", "a", encoding="utf-8") as f:
            f.writelines(json.dumps(r) + "\n" for r in gone)
        self.ledger.write_text("".join(json.dumps(r) + "\n" for r in rows if key(r) not in want),
                               encoding="utf-8")
        return len(gone)

    def summarise(self, cells, blocks_, seeds, all_blocks):
        """The state of every cell from the ledger, written to <out>/summary.json under the label."""
        rows = read_jsonl(self.ledger)
        states = {c: cell_state(rows, self.label, c, blocks_, seeds, all_blocks) for c in cells}
        p = self.out / "summary.json"
        self.out.mkdir(parents=True, exist_ok=True)
        allsum = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
        allsum.setdefault(self.label, {}).update(states)
        p.write_text(json.dumps(allsum, indent=1) + "\n", encoding="utf-8")
        for c, s in states.items():
            print(f"{self.label} {c}: {s['blocks_completed']} blocks, {s['runs']} runs, "
                  + ", ".join(f"{n} {v['pass']}/{v['runs']} +-{100 * v['half_width']:.1f}"
                              for n, v in s["rates"].items())
                  + f"; {s['ended'] or 'open'}", flush=True)
        return states


def parser():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--vendor", required=True)
    ap.add_argument("--config", default="{}", help="the pinned model or configuration, JSON, vendor-specific")
    ap.add_argument("--time-limit", type=float, default=C.TIME_LIMIT_S,
                    help=f"seconds per run, enforced by the bench (default cells.TIME_LIMIT_S, {C.TIME_LIMIT_S}; "
                         "another value for tests, smoke runs or a raised guard)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--cells", default="all")
    ap.add_argument("--manifest", type=Path, default=load_run().INSTANCES / "manifest.json")
    ap.add_argument("--floors", help="comma-separated floor ids, run once each without the stop rule "
                                     "(default the manifest's block order under the rule)")
    ap.add_argument("--all-blocks", action="store_true", help="run every block of every cell")
    ap.add_argument("--seeds", type=int, default=1, help="runs per floor and cell")
    ap.add_argument("--pool", type=int, default=POOL)
    ap.add_argument("--label", help="ledger name of this vendor and configuration (default the vendor)")
    ap.add_argument("--instances-dir", type=Path)
    ap.add_argument("--past-calibration", action="store_true",
                    help="continue past the calibration pause without repeating the timed-out runs")
    ap.add_argument("--repeat", help="FLOOR:CELL[:SEED],... rows of this label to move to dropped.jsonl "
                                     "before the bench runs, so that they are launched again")
    return ap


def main(argv=None):
    a = parser().parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    cells = list(C.CELLS) if a.cells == "all" else [C.cell(x).name for x in a.cells.split(",")]
    b = Bench(contract.load_adapter(a.vendor), a.out, json.loads(a.config), a.time_limit, a.label,
              a.instances_dir)
    if a.repeat:
        keys = [(int(p[0]), C.cell(p[1]).name, int(p[2]) if len(p) > 2 else 1)
                for p in (x.split(":") for x in a.repeat.split(","))]
        print(f"moved {b.drop(keys)} row(s) to {b.out / 'dropped.jsonl'}", flush=True)
    try:
        if a.floors:
            floors = [int(x) for x in a.floors.split(",")]
            return b.run([(f, c, s) for f in floors for c in cells for s in range(1, a.seeds + 1)], a.pool)
        blocks_ = blocks(json.loads(a.manifest.read_text(encoding="utf-8")))
        return b.run_blocks(cells, blocks_, a.seeds, a.pool, a.all_blocks, a.past_calibration)
    except freeze.Mismatch as e:
        print(f"refused: {e}", flush=True)
        return EXIT_FREEZE


if __name__ == "__main__":
    sys.exit(main())
