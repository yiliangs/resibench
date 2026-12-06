"""Run benchmark instances through an in-process participant and grade what comes back.

  python -E benchmark/harness/run.py <floor_id> --participant stub [--cell C]
  python -E benchmark/harness/run.py <floor_id> --participant file --output-file F
  python -E benchmark/harness/run.py --batch instances/rerun150/manifest.json --participant stub --procs 2

One run: read the instance, render the prompt of the cell (render()), hand it to a participant,
cap the output at --max-output-chars (recording an overrun), grade it with grade_text() (the
output is the wall format of prompt_output.md: walls.grade_spec parses it, converts it to the
answer the grader reads and grades it) and append one JSON line to the results file. The prompt,
the raw output, the converted answer and the grade record are written under the run directory.
render() and grade_text() are the ones bench.py, the runner of the vendors' agents, uses.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Protocol

HERE = Path(__file__).resolve().parent
RUNS = HERE.parents[1] / "records" / "frontier-v1" / "harness" / "runs"
V1 = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import cells as C  # noqa: E402

CONDITION = "given"   # the one instance condition: every cell gives the cores (the first author, 2026-11-14)
# agent judgment: the only instance set the final batch uses, and the only one built without the
# structural walls the prompts no longer show
INSTANCES = V1 / "instances" / "rerun150"


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_walls():
    """The wall-format converter (walls/walls.py), the one reader of a participant's output."""
    return _load("frontier_v1_walls", V1 / "walls" / "walls.py")


def load_grader():
    """The grader, the same module object walls.py grades with (walls.grader())."""
    return load_walls().grader()


# ---------------------------------------------------------------- participants

@dataclass
class Reply:
    """What a participant returns: the output text and, when it reports them, token counts."""
    text: str
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None


class Participant(Protocol):
    """An in-process participant: respond maps the prompt text to the output text. The vendors'
    agents are not participants; they run through bench.py and an adapter (contract.py)."""
    name: str

    def respond(self, prompt: str) -> Reply: ...


class StubParticipant:
    """Returns the built floor's own layout restated in the wall format (answers/<floor>.json
    through walls/reverse.py), so the built floor reaches the grader by the path a participant's
    output takes. On a set whose round trip passes (walls/DESIGN.md, Coverage) the converted
    floor grades as the built one does, so a dry run is feasible by construction: every check
    except the locally repairable door widths passes, the admission rule of task-spec Section 6.
    The answers are read from <instances_dir>/answers/ when that folder exists, else answers/."""
    name = "stub"

    def __init__(self, floor_id, instances_dir=INSTANCES, answers_dir=None):
        self.floor_id = floor_id
        self.instances_dir = Path(instances_dir)
        own = self.instances_dir / "answers"
        self.answers_dir = Path(answers_dir) if answers_dir else (own if own.is_dir() else V1 / "answers")

    def respond(self, prompt):
        W = load_walls()
        if str(V1 / "walls") not in sys.path:   # reverse.py imports its sibling walls.py by name
            sys.path.insert(0, str(V1 / "walls"))
        R = _load("frontier_v1_walls_reverse", V1 / "walls" / "reverse.py")
        inst = json.loads((self.instances_dir / f"{self.floor_id}_{CONDITION}.json")
                          .read_text(encoding="utf-8"))
        ans = json.loads((self.answers_dir / f"{self.floor_id}.json").read_text(encoding="utf-8"))
        return Reply(json.dumps(R.reverse(ans, inst, W.grader())))


class FileParticipant:
    """Replays a saved output file, for example a trial output under outputs/."""
    name = "file"

    def __init__(self, path):
        self.path = Path(path)

    def respond(self, prompt):
        return Reply(self.path.read_text(encoding="utf-8", errors="replace"))


def make_participant(kind, floor_id, output_file=None, instances_dir=INSTANCES):
    if kind == "stub":
        return StubParticipant(floor_id, instances_dir)
    if kind == "file":
        if not output_file:
            raise SystemExit("--participant file needs --output-file")
        return FileParticipant(output_file)
    raise SystemExit(f"unknown participant {kind}")


# ---------------------------------------------------------------- one run

def shown(path):
    """A path relative to benchmark/ when under it, else absolute."""
    p = Path(path).resolve()
    try:
        return p.relative_to(V1).as_posix()
    except ValueError:
        return str(p)


def render(inst, cell):
    """The prompt of a cell, without the bench's footer: the template prompt_<prompt>.md with its
    output section (prompt_output.md), the thickest wall the grader allows (clause R03), the least
    share of the outline the drawing covers (clause R04), the blocks of the cell's mode kept and
    those of the other modes removed, and the instance."""
    c = C.cell(cell)
    G = load_grader()
    p = V1 / f"prompt_{c.prompt}_{c.ruleset or G.RULESET}.md"   # a table rule set's explicit prompt
    p = p if p.is_file() else V1 / f"prompt_{c.prompt}.md"
    t = p.read_text(encoding="utf-8")
    t = t.replace("{{OUTPUT}}", (V1 / "prompt_output.md").read_text(encoding="utf-8").rstrip("\n"))
    t = t.replace("{{WALL_MAX}}", f"{G.WALL_MAX:g}")
    t = t.replace("{{TILE_MIN_PCT}}", f"{G.TILE_MIN * 100:g}")
    for m in C.MODES:
        if m == c.mode:
            t = t.replace("{{#" + m + "}}", "").replace("{{/" + m + "}}", "")
        else:
            t = re.sub(r"\{\{#" + m + r"\}\}.*?\{\{/" + m + r"\}\}", "", t, flags=re.S)
    if "{{" in t.replace("{{INSTANCE_JSON}}", ""):
        raise ValueError(f"unfilled template field in {p.name}")
    return t.replace("{{INSTANCE_JSON}}", json.dumps(inst))


def grade_text(inst, text, label, grid=0.05, timed_out=False, ruleset=None):
    """The one grading path of an output text: walls.grade_spec, then grade.grade_record.
    text None means no answer file exists (a parse failure, "no answer in time" if timed_out).
    Returns (grade record, converted answer or None, converter Report or None). The record holds
    no reference value of the built floor. ruleset (default grade.RULESET) is the rule set graded by."""
    r, ans, rep = load_walls().grade_spec(inst, text, grid, timed_out, ruleset=ruleset)
    for k in [k for k in r if k.startswith("_")]:
        r.pop(k)
    return load_grader().grade_record(inst["floor_id"], inst["condition"], label, r, grid), ans, rep


def run_one(floor_id, participant, cell=C.HEADLINE, run_dir=RUNS / "default",
            results=None, max_output_chars=None, instances_dir=INSTANCES):
    """Run one instance through one participant; returns the results row (also appended to
    results, a JSONL path, when given). instances_dir defaults to INSTANCES (instances/rerun150)."""
    inst = json.loads((Path(instances_dir) / f"{floor_id}_{CONDITION}.json").read_text(encoding="utf-8"))
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{floor_id}_{cell}_{participant.name}"
    prompt = render(inst, cell)
    (run_dir / f"{stem}_prompt.md").write_text(prompt, encoding="utf-8")
    t0 = time.perf_counter()
    reply = participant.respond(prompt)
    text = reply.text
    overrun = max_output_chars is not None and len(text) > max_output_chars
    if overrun:
        text = text[:max_output_chars]
    out_p = run_dir / f"{stem}_output.json"
    out_p.write_text(text, encoding="utf-8")
    rec, ans, _ = grade_text(inst, text, f"{cell}_{participant.name}")
    if ans is not None:
        (run_dir / f"{stem}_answer.json").write_text(json.dumps(ans), encoding="utf-8")
    rec_p = run_dir / f"{stem}_grade.json"
    rec_p.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    line = {"floor_id": floor_id, "participant": participant.name,
            "cell": cell, "output": shown(out_p), "grade_record": shown(rec_p),
            "verdict": rec["verdict"], "first_failure": rec["first_failure"],
            "feasibility": rec["feasibility"],
            "format": rec["format"], "output_chars": len(reply.text), "max_output_chars": max_output_chars,
            "overrun": overrun, "wall_s": round(time.perf_counter() - t0, 3),
            "input_tokens": reply.input_tokens, "output_tokens": reply.output_tokens}
    if results:
        with open(results, "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
    return line


def _batch_task(task):
    fid, kind, cell, run_dir, max_chars, instances_dir = task
    return run_one(fid, make_participant(kind, fid, instances_dir=instances_dir),
                   cell, run_dir, None, max_chars, instances_dir)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("floor_id", type=int, nargs="?")
    ap.add_argument("--batch", type=Path, help="a file with an instances list, such as instances/rerun150/manifest.json")
    ap.add_argument("--participant", choices=["stub", "file"], default="stub")
    ap.add_argument("--output-file", help="the saved output the file participant replays")
    ap.add_argument("--cell", choices=list(C.CELLS), default=C.HEADLINE)
    ap.add_argument("--run-dir", type=Path, default=RUNS / "default")
    ap.add_argument("--results", type=Path, help="results JSONL (default <run-dir>/results.jsonl)")
    ap.add_argument("--max-output-chars", type=int,
                    help="truncate the output to this many characters and flag the overrun")
    ap.add_argument("--instances-dir", type=Path, default=INSTANCES)
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args(argv)
    results = a.results or a.run_dir / "results.jsonl"
    if a.batch:
        if a.participant != "stub":
            ap.error("--batch runs the stub participant only")
        rows = json.loads(a.batch.read_text(encoding="utf-8"))["instances"]
        tasks = [(r["floor_id"], a.participant, a.cell, a.run_dir,
                  a.max_output_chars, a.instances_dir) for r in rows]
        t0 = time.perf_counter()
        if a.procs > 1:
            import multiprocessing as mp
            with mp.get_context("spawn").Pool(min(a.procs, 4)) as pool:
                lines = pool.map(_batch_task, tasks, chunksize=1)
        else:
            lines = [_batch_task(t) for t in tasks]
        a.run_dir.mkdir(parents=True, exist_ok=True)
        with open(results, "a", encoding="utf-8") as f:
            for ln in lines:
                f.write(json.dumps(ln) + "\n")
        passed = sum(ln["verdict"] == "PASS" for ln in lines)
        feasible = sum(ln["feasibility"] == "feasible" for ln in lines)
        print(f"runs {len(lines)}, feasible {feasible}, code PASS {passed}, "
              f"wall {time.perf_counter() - t0:.0f} s")
        for ln in lines:
            if ln["verdict"] != "PASS":
                print(f"  {ln['floor_id']}: {ln['verdict']}; {ln['feasibility']}")
        # the stub's pass condition is the admission rule (task-spec Section 6): the built floor
        # is feasible; the repairable door-width checks may fail its graded verdict
        return 0 if feasible == len(lines) else 1
    if a.floor_id is None:
        ap.error("give floor_id, or --batch")
    p = make_participant(a.participant, a.floor_id, a.output_file, a.instances_dir)
    ln = run_one(a.floor_id, p, a.cell, a.run_dir, results, a.max_output_chars, a.instances_dir)
    print(json.dumps(ln))
    return 0


if __name__ == "__main__":
    sys.exit(main())
