"""The grader as a tool, for the one cell that has it (cells.py, explicit-grader), after METR's
protected scoring: the agent can run the grader but cannot read it (the first author, 2026-11-17).

In that cell the bench puts into the run's container (entries()), owned by root and readable by root
only: /protected/repo, the grader's files at their repository paths (FILES), with the content the
shared freeze check verified (freeze.py; the grader holds no vendor file), and
/protected/instance.json, the run's floor and no other; and, readable by all, the command
/usr/local/bin/grade with a sudoers rule that lets the user "agent" run that command and nothing
else as root. The agent grades its answer file with COMMAND (the cell's footer names it):

  sudo -n /usr/local/bin/grade layout.json

The command takes no other argument, reads the work folder's layout.json as the agent (so a link
cannot point it at a protected file) and runs this file as root, one call at a time:

  python3 -E grader_tool.py <instance file> <call log> <cap> <site folder> [<rule set>]   (the answer on stdin)

which prints the converter report of the draft, then its grade record without reference values
(the path every output takes: walls.grade_spec), all tiers, by the cell's rule set (the fifth
argument, default the grader's; a table rule set also lists the rules broken and the preferences
met and missed by statement id); each call is appended to the call log LOG, and a call past the cap
is refused. A call the grader crashes on is logged with its error and counts toward no cap; the agent
sees the same traceback as before. The bench copies LOG out after the run (grader_calls.jsonl, every
line; the ledger's grader_calls counts the calls graded).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
# every file the grader reads, copied for every grader cell: the default rule set of grade.py
# (grade.RULESET) is a table rule set, so a cell that names none still loads tables.py by path, the
# cells of the clause file, the measures of the architects' rules (archgeo, archplan, archshape) and
# the unit score of the architects' verdict (unitscore with its parameters, unit_score.json);
# copying them only for a cell that named its rule set crashed every call of the 2026-11-29 runs
FILES = ("benchmark/harness/grader_tool.py", "benchmark/harness/run.py",
         "benchmark/harness/cells.py", "benchmark/walls/walls.py",
         "benchmark/grade.py", "benchmark/egress/egress_probe.py",
         "benchmark/tables.py", "benchmark/clauses.toml", "benchmark/archgeo.py", "benchmark/archplan.py",
         "benchmark/archshape.py", "benchmark/unitscore.py", "benchmark/unit_score.json")
PROTECTED = PurePosixPath("/protected")
LOG = PROTECTED / "calls.jsonl"
SITE = "/opt/grader-site"     # the grader's own libraries, the bench's versions (env/images/base)
COMMAND = "sudo -n /usr/local/bin/grade"

GRADE_SH = f"""#!/bin/sh
# The grade command of the explicit-grader cell (harness/grader_tool.py).
if [ "$#" -ne 1 ]; then echo "usage: grade layout.json" >&2; exit 2; fi
case "$1" in
    layout.json|./layout.json|/home/agent/work/layout.json) ;;
    *) echo "usage: grade layout.json" >&2; exit 2 ;;
esac
runuser -u agent -- cat /home/agent/work/layout.json 2>/dev/null | \\
    flock {PROTECTED}/lock python3 -E {PROTECTED}/repo/{FILES[0]} {PROTECTED}/instance.json {LOG} "$CAP" {SITE}
"""
SUDOERS = "agent ALL=(root) NOPASSWD: /usr/local/bin/grade\n"


def _run():
    mod = sys.modules.get("frontier_v1_run")
    if mod is None:
        spec = importlib.util.spec_from_file_location("frontier_v1_run", HERE / "run.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
    return mod


def entries(instance: bytes, snap, cap: int, ruleset=None) -> list:
    """The sandbox entries of the grader for one run: instance is the run's verified instance file
    and the grader's files are the content the freeze check verified (snap, a freeze.Snapshot),
    never a second read of the working tree. ruleset, the cell's rule set when it names one, is
    the grade command's fifth argument; None leaves the grader's default."""
    from sandbox import Entry
    sh = GRADE_SH.replace('"$CAP"', str(int(cap)))
    if ruleset is not None:
        sh = sh.replace(f" {SITE}\n", f" {SITE} {ruleset}\n")
    out = [Entry(PROTECTED, None, 0o700), Entry(PROTECTED / "instance.json", instance, 0o600)]
    out += [Entry(PROTECTED / "repo" / f, snap.content(f), 0o600) for f in FILES]
    out += [Entry(PurePosixPath("/usr/local/bin/grade"), sh.encode(), 0o755),
            Entry(PurePosixPath("/etc/sudoers.d/grade"), SUDOERS.encode(), 0o440)]
    return out


def log_lines(log: Path) -> list:
    log = Path(log)
    if not log.is_file():
        return []
    return [json.loads(ln) for ln in log.read_text(encoding="utf-8").splitlines() if ln.strip()]


def calls(log: Path) -> list:
    """The graded calls of the log (a crashed call's line carries "error" and is left out)."""
    return [c for c in log_lines(log) if "error" not in c]


def shown_of(rec) -> dict:
    """What the tool prints of a grade record: the code ladder and both tiers' first failures for
    every rule set; for a table rule set (a record with statements) also the rule set, the rules
    broken (type rule, status fail or skip, in verdict order) and the preferences met and missed."""
    shown = {k: rec[k] for k in ("verdict", "first_failure", "feasibility", "repairable_failures",
                                 "checks", "practice_verdict", "preference_verdict", "architect_verdict",
                                 "format")}
    for tier in ("practice", "preference"):
        pf = next((p for p in rec[tier] or [] if p["status"] == "fail"), None)
        shown[f"{tier}_first_failure"] = pf and {"rule": pf["check"], "detail": pf["detail"]}
        shown[tier] = rec[tier]
    if "statements" in rec:
        st = rec["statements"]
        detail = {s["id"]: s["detail"] for s in st}
        shown["ruleset"] = rec["ruleset"]
        shown["rules_broken"] = [{"id": s["id"], "tier": s["tier"], "detail": s["detail"]} for s in st
                                 if s["type"] == "rule" and s["status"] in ("fail", "skip")]
        shown["preferences_met"] = [p["id"] for p in rec["preferences"] if p["met"] is True]
        shown["preferences_missed"] = [{"id": p["id"], "detail": detail[p["id"]]} for p in rec["preferences"]
                                       if p["met"] is False]
        shown["preferences_met_count"] = rec["preferences_met"]
        shown["preferences_applicable"] = rec["preferences_applicable"]
    return shown


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) not in (4, 5):
        print("usage: grader_tool.py <instance file> <call log> <cap> <site folder> [<rule set>]  "
              "(answer on stdin)", file=sys.stderr)
        return 2
    inst_path, log, cap, site = Path(argv[0]), Path(argv[1]), int(argv[2]), argv[3]
    ruleset = argv[4] if len(argv) == 5 else None
    if len(calls(log)) >= cap:
        print(f"refused: all {cap} grader calls are used", file=sys.stderr)
        return 3
    sys.path.insert(0, site)
    R = _run()
    inst = json.loads(inst_path.read_text(encoding="utf-8"))
    text = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    try:
        rec, _, rep = R.grade_text(inst, text, "grader_tool", ruleset=ruleset)
    except BaseException as e:   # logged, then raised unchanged: the agent sees the traceback as before
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps({"error": f"{type(e).__name__}: {e}"[:500], "chars": len(text)}) + "\n")
        raise
    sys.stdout.reconfigure(encoding="utf-8")
    if rep is not None:
        print(rep.text())
        print()
    with open(log, "a", encoding="utf-8") as f:
        f.write(json.dumps({"verdict": rec["verdict"], "first_failure": rec["first_failure"],
                            "practice_verdict": rec["practice_verdict"],
                            "preference_verdict": rec["preference_verdict"],
                            "architect_verdict": rec["architect_verdict"], "chars": len(text)}) + "\n")
    print(json.dumps(shown_of(rec), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
