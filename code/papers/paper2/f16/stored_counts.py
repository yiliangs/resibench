"""Four counts that Paper 2's draft gave as not stored, recounted from the stored runs.

From the repository root (a worktree or the main checkout):

    python -E -B papers/paper2/f16/stored_counts.py [--part bath,door,events] [--workers 4]

Writes stored_counts.md and stored_counts.json beside this file. Read only: no model is called and no
grade record is written. The run folders are untracked; RUNS is benchmark/harness/runs under the first
folder at or above this file that holds benchmark/harness/runs/freeze17-goal (the main checkout).

bath    The split of `bathroom.main` failures between area and short side, on the plans of Table F17:
        one attempt, the earlier request with the rules unstated (core.Data().E, implicit-once) against
        round 1 (core.round1(), explicit-once), paired by floor as paired.py of
        first-round-per-rule-paired-2026-12-01 pairs them (both valid). Each plan is rebuilt from its
        work/layout.json as grade.evaluate rebuilds it (walls.parse_spec, walls.convert,
        grade.check_parse, grade.fixed) and its units made by tables.units_of; the cell of clause
        V2-BATHROOM-MAIN is then run by tables.run_room_cell, the grader's own evaluator, with its
        tables._Judge wrapped so that each test's verdict and measure is logged per unit. Nothing is
        measured outside the grader: the area is the room polygon's area (test min_area) and the short
        side grade.mrr_sides (test min_short_side), each against its limit as _Judge compares it. The
        per-unit statuses are compared with the stored freeze-16 statuses of the same plans.
door    Entrance doors below the clear width of R07, as batch-vendor-dispositions-2026-11-24/measure.py
        counts them: the converted opening of every entrance door in answer.json (grade.door_geom) less
        grade.FRAME, offending below W_ENTRANCE - W_TOL; "near miss" = every offending door at least
        W_ENTRANCE - NEAR (NEAR imported from that script). Run on the freeze-13 batch (its own set, as
        the check) and on the freeze-17 batch with the rules unstated (the plans of record), the stored
        grade.json of each run giving R07's status.
events  Transcript events as rules-stated-batch-freeze16-final-2026-12-01/build.py counts them
        (transcript_events, imported): "Output token limit hit" messages and "safeguards stopped the
        response" lines, per run; and the models each run's usage block names (that build.py's models
        field). Run on the freeze-17 batch with the rules unstated, and on the rules-stated batch as the
        check against its committed run-events.jsonl.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TOP = next(p for p in (HERE, *HERE.parents) if (p / "benchmark/harness/runs/freeze17-goal").is_dir())
RUNS = TOP / "benchmark" / "harness" / "runs"
REC = REPO / "records" / "benchmark-studies"
INST = REPO / "benchmark" / "instances" / "rerun150"
VENDORS = ["claude", "codex", "qwen"]


def load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def core():
    return load("core16", HERE / "core.py")


def grader():
    """The grader and its table module, loaded as the harness loads them (run.load_walls().grader())."""
    sys.path.insert(0, str(REPO / "benchmark" / "harness"))
    import run as R  # noqa: E402
    W = R.load_walls()
    G = W.grader()
    return W, G, G.tables()


def rd(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


def rec_dir(record):
    return TOP / str(record).replace("\\", "/")


# ------------------------------------------------------------------ bath
def bath_one(task):
    """(key, {unit: {status, area, short, area_bad, short_bad}}, stored by_unit) of one plan."""
    key, fid, record, stored = task
    W, G, T = grader()
    inst = json.loads((INST / f"{fid}_given.json").read_text(encoding="utf-8"))
    text = (rec_dir(record) / "work" / "layout.json").read_text(encoding="utf-8", errors="replace")
    try:
        ans, _ = W.convert(inst, W.parse_spec(text, inst))
        sub, _ = G.check_parse(json.dumps(ans), inst)
        F = G.fixed(inst, sub)
        units = T.units_of(G, sub, F)
    except Exception as e:  # noqa: BLE001
        return key, {"error": f"{type(e).__name__}: {e}"}, stored
    c = next(c for c in T.select(T.load_clauses(), "v2", G.TYPES).ordered() if T.cell_id(c) == "bathroom.main")
    log = []
    base = T._Judge

    class Logged(base):
        def __call__(self, u, g):
            r = super().__call__(u, g)
            if r is not None:
                log.append((u.index, self.T.measure is T.TESTS["min_area"].measure, r[0], r[1]))
            return r
    T._Judge = Logged
    try:
        _, _, _, _, by = T.run_room_cell(G, c, units)
    finally:
        T._Judge = base
    out = {}
    for ui, s in by.items():
        x = {"status": s}
        for idx, is_area, bad, shown in log:
            if idx == ui:
                k = "area" if is_area else "short"
                x[k], x[k + "_bad"] = shown, bool(bad)
        out[str(ui)] = x
    return key, out, stored


def part_bath(workers):
    K = core()
    X, R1 = K.Data(), K.round1()
    rec1 = {}
    for v, c, tag in K.ROUND1:
        if c == "explicit-once":
            for r in rd(K.F1 / f"regraded-{tag}-{c}.jsonl"):
                rec1[(v, int(r["floor_id"]))] = r["record"]
    tasks, pairs = [], {}
    for v in VENDORS:
        U = {r["fid"]: r for r in X.E[(v, "implicit-once")]}
        B = {r["fid"]: r for r in R1[(v, "explicit-once")]}
        fs = sorted(f for f in U if f in B and U[f]["valid"] and B[f]["valid"])
        pairs[v] = fs
        for f in fs:
            sU = (U[f]["st"].get("bathroom.main") or {}).get("by_unit") or {}
            sB = (B[f]["st"].get("bathroom.main") or {}).get("by_unit") or {}
            tasks.append(((v, "unstated", f), f, U[f]["led"]["record"], sU))
            tasks.append(((v, "round 1", f), f, rec1[(v, f)], sB))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        res = list(ex.map(bath_one, tasks, chunksize=4))
    rows, errors, mism = [], [], []
    agg = defaultdict(lambda: Counter())
    vals = defaultdict(lambda: {"area": [], "short": []})
    for (v, kind, f), out, stored in res:
        if "error" in out:
            errors.append([v, kind, f, out["error"]])
            continue
        for ui, x in out.items():
            sst = stored.get(ui)
            if sst != x["status"]:
                mism.append([v, kind, f, ui, sst, x["status"]])
            a = agg[(v, kind)]
            if x["status"] in ("pass", "fail"):
                a["applies"] += 1
                vals[(v, kind)]["area"].append(x.get("area"))
                vals[(v, kind)]["short"].append(x.get("short"))
            if x["status"] == "fail":
                a["fail"] += 1
                ab, sb = x.get("area_bad"), x.get("short_bad")
                a["area only" if ab and not sb else "short side only" if sb and not ab else "both"] += 1
        a = agg[(v, kind)]
        a["plans"] += 1
        a["plans failing"] += any(x["status"] == "fail" for x in out.values())
    for v in VENDORS:
        for kind in ("unstated", "round 1"):
            a, vv = agg[(v, kind)], vals[(v, kind)]
            ar = [x for x in vv["area"] if x is not None]
            sh = [x for x in vv["short"] if x is not None]
            rows.append({"agent": v, "kind": kind, "n_floors": len(pairs[v]), "plans": a["plans"],
                         "plans_failing": a["plans failing"], "units_applies": a["applies"],
                         "units_fail": a["fail"], "area_only": a["area only"], "short_only": a["short side only"],
                         "both": a["both"], "median_area_m2": round(st.median(ar), 2) if ar else None,
                         "median_short_m": round(st.median(sh), 2) if sh else None,
                         "units_area_below": sum(x < 3.8 for x in ar), "units_short_below": sum(x < 1.70 - 0.005 for x in sh)})
    return {"rows": rows, "errors": errors, "status_mismatches": mism,
            "clause": "V2-BATHROOM-MAIN (benchmark/clauses.toml): min_area 3.8 m2, min_short_side 1.70 m"}


# ------------------------------------------------------------------ door
def door_case(G, grade, ans_p, lay_p, near):
    """R07 status and, for a failing plan, the offending clear widths, as the dispositions script reads them."""
    st_ = {c["check"]: (c["status"], c["detail"]) for c in grade.get("checks", [])}
    s, det = st_.get("entrance door width", (None, ""))
    stated = []
    if lay_p.is_file():
        try:
            lay = json.loads(lay_p.read_text(encoding="utf-8"))
            stated = [round(float(x["width"]), 3) for x in (lay.get("doors") or []) if isinstance(x, dict)
                      and x.get("kind") == "entrance" and isinstance(x.get("width"), (int, float))]
        except (ValueError, AttributeError):
            pass
    if s != "fail":
        return {"status": s, "stated": stated}
    ans = json.loads(ans_p.read_text(encoding="utf-8")) if ans_p.is_file() else {}
    conv = [G.door_geom(x)[1] for x in ans.get("doors", []) if x.get("kind") == "entrance"]
    lim = G.W_ENTRANCE - G.W_TOL
    off = [round(w - G.FRAME, 3) for w in conv if w - G.FRAME < lim]
    near_miss = bool(off) and all(x >= G.W_ENTRANCE - near - 0.001 for x in off)
    return {"status": s, "detail": det, "offending": sorted(off), "entrances": len(conv),
            "near_miss": near_miss, "stated": stated}


def door_summary(cases):
    fails = [c for c in cases if c["status"] == "fail"]
    off = [x for c in fails for x in c["offending"]]
    stated = [x for c in cases for x in c["stated"]]
    return {"plans": len(cases), "plans_failing_R07": len(fails),
            "plans_near_miss": sum(c["near_miss"] for c in fails), "offending_doors": len(off),
            "offending_at_0.85": sum(abs(x - 0.85) < 0.001 for x in off),
            "offending_values": dict(sorted(Counter(off).items())),
            "stated_entrances": len(stated), "stated_below_0.95": sum(x < 0.95 - 0.001 for x in stated),
            "stated_values": dict(sorted(Counter(stated).items()))}


def part_door():
    W, G, T = grader()
    D = load("dispositions", REC / "batch-vendor-dispositions-2026-11-24" / "measure.py")
    near = D.NEAR
    out = {"near_band_m": near, "frame_m": G.FRAME, "w_entrance_m": G.W_ENTRANCE, "w_tol_m": G.W_TOL}
    # the check: the freeze-13 batch, implicit-tools, the dispositions script's own set and loader
    M = D.sibling()
    old = defaultdict(list)
    for r in M.load(RUNS):
        if r["cell"] != D.CELL or r["_ledger"] not in ("rerun-claude-f13", "rerun-codex-f13"):
            continue
        d = D.run_dir(RUNS, r)
        old[r["vendor"]].append(door_case(G, r["_grade"], d / "answer.json", d / "work" / "layout.json", near))
    out["freeze13_batch_implicit_tools"] = {v: door_summary(cs) for v, cs in sorted(old.items())}
    # the plans of record: the freeze-17 batch with the rules unstated, valid runs (core.Data())
    K = core()
    X = K.Data()
    new = {}
    for v in VENDORS:
        for c in K.UNSTATED_CELLS:
            cs = []
            for r in X.G[(v, c)]:
                if not r["valid"]:
                    continue
                d = rec_dir(r["led"]["record"])
                g = json.loads((d / "grade.json").read_text(encoding="utf-8"))
                cs.append(door_case(G, g, d / "answer.json", d / "work" / "layout.json", near))
            new[f"{v}|{c}"] = door_summary(cs)
    out["freeze17_batch"] = new
    return out


# ------------------------------------------------------------------ events
def part_events():
    BLD = load("stated_build", REC / "rules-stated-batch-freeze16-final-2026-12-01" / "build.py")
    K = core()
    pins = {"claude": "claude-opus-5-5"}

    def count(rows_by_col):
        res = {}
        for col, rs in rows_by_col.items():
            otl_runs = otl_msgs = safe_runs = safe_n = multi = 0
            outcome = Counter()
            fb, safe_f, otl_noplan = [], [], Counter()
            for r, d, valid in rs:
                t = d / "transcript.txt"
                text = t.read_text(encoding="utf-8", errors="replace") if t.is_file() else ""
                otl, safe = BLD.transcript_events(text)
                otl_runs += otl > 0
                otl_msgs += otl
                safe_runs += safe > 0
                safe_n += safe
                o = "valid plan" if valid else ("time limit" if r.get("timed_out") else
                                                "no answer file" if not r.get("output_found") else "no valid plan")
                if safe:
                    outcome[o] += 1
                    safe_f.append(r["floor_id"])
                if otl and not valid:
                    otl_noplan[o] += 1
                u = r.get("usage") if isinstance(r.get("usage"), dict) else {}
                models = sorted((u.get("model_usage") or {}).keys()) or ([u["model"]] if u.get("model") else [])
                if len(models) > 1:
                    multi += 1
                    fb.append([r["floor_id"], models])
            res[col] = {"runs": len(rs), "runs_with_output_limit": otl_runs, "output_limit_messages": otl_msgs,
                        "runs_with_safeguard_stop": safe_runs, "safeguard_stops": safe_n,
                        "safeguard_floors": sorted(safe_f), "safeguard_outcomes": dict(outcome),
                        "invalid_runs_with_output_limit": dict(otl_noplan),
                        "runs_naming_two_models": multi, "two_model_runs": fb,
                        "invalid_runs": sum(not v for _, _, v in rs)}
        return res
    X = K.Data()
    unstated, stated = defaultdict(list), defaultdict(list)
    for r in X.runs:
        d = rec_dir(r["led"]["record"]) if r["led"].get("record") else None
        if r["tag"].startswith("freeze17"):
            unstated[f"{r['vendor']}|{r['cell']}"].append((r["led"], d or Path("-"), r["valid"]))
        else:
            dd = BLD.run_dir(r["tag"], r["led"])
            stated[f"{r['vendor']}|{r['cell']}"].append((r["led"], dd, r["valid"]))
    out = {"pins": pins, "freeze17_batch": count(unstated), "rules_stated_batch": count(stated)}
    # the check against the committed run-events.jsonl of the rules-stated batch
    ev = rd(K.STATED / "run-events.jsonl")
    com = defaultdict(Counter)
    for e in ev:
        k = f"{e['agent']}|{e['cell']}"
        com[k]["runs"] += 1
        com[k]["runs_with_output_limit"] += e["output_limit_messages"] > 0
        com[k]["output_limit_messages"] += e["output_limit_messages"]
        com[k]["safeguard_stops"] += e["safeguard_stops"]
    out["rules_stated_committed"] = {k: dict(v) for k, v in sorted(com.items())}
    return out


# ------------------------------------------------------------------ report
def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
                     + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="bath,door,events")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    parts = a.part.split(",")
    jp = HERE / "stored_counts.json"
    J = json.loads(jp.read_text(encoding="utf-8")) if jp.is_file() else {}
    if "bath" in parts:
        J["bath"] = part_bath(min(a.workers, 4))
    if "door" in parts:
        J["door"] = part_door()
    if "events" in parts:
        J["events"] = part_events()
    jp.write_text(json.dumps(J, indent=1) + "\n", encoding="utf-8", newline="\n")
    L = ["# Counts from the stored runs\n",
         "Generated by `python -E -B papers/paper2/f16/stored_counts.py`; definitions in its docstring.\n"]
    if "bath" in J:
        b = J["bath"]
        L += ["## bath: `bathroom.main` failures by test, paired one-attempt plans of Table F17\n",
              table(["agent", "plans", "n floors", "plans failing", "units failing / applies", "area only",
                     "short side only", "both", "units area < 3.8", "units short < 1.70", "median area m2",
                     "median short side m"],
                    [[r["agent"], r["kind"], r["n_floors"], r["plans_failing"], f"{r['units_fail']} / {r['units_applies']}",
                      r["area_only"], r["short_only"], r["both"], r["units_area_below"], r["units_short_below"],
                      r["median_area_m2"], r["median_short_m"]] for r in b["rows"]]), "",
              f"Plans not rebuilt: {len(b['errors'])}. Units whose recomputed status differs from the stored "
              f"freeze-16 status: {len(b['status_mismatches'])}.", ""]
    if "door" in J:
        d = J["door"]
        rows = [["freeze-13 batch, implicit-tools", v, s["plans"], s["plans_failing_R07"], s["plans_near_miss"],
                 s["offending_doors"], s["offending_at_0.85"], s["stated_entrances"], s["stated_below_0.95"]]
                for v, s in d["freeze13_batch_implicit_tools"].items()]
        rows += [["freeze-17 batch, " + k.split("|")[1], k.split("|")[0], s["plans"], s["plans_failing_R07"],
                  s["plans_near_miss"], s["offending_doors"], s["offending_at_0.85"], s["stated_entrances"],
                  s["stated_below_0.95"]] for k, s in d["freeze17_batch"].items()]
        L += ["## door: entrance doors below the clear width of R07\n",
              table(["set", "agent", "valid plans", "plans failing R07", "of them near misses", "offending doors",
                     "offending at 0.85 m clear", "stated entrances", "stated below 0.95 m"], rows), ""]
    if "events" in J:
        e = J["events"]
        rows = []
        for name, key in (("freeze-17 batch", "freeze17_batch"), ("rules stated", "rules_stated_batch")):
            for k, s in sorted(e[key].items()):
                rows.append([name, k, s["runs"], s["invalid_runs"], s["runs_with_output_limit"],
                             s["output_limit_messages"], s["safeguard_stops"],
                             ", ".join(map(str, s["safeguard_floors"])) or "-",
                             json.dumps(s["safeguard_outcomes"]) if s["safeguard_outcomes"] else "-",
                             json.dumps(s["invalid_runs_with_output_limit"]) if s["invalid_runs_with_output_limit"] else "-",
                             s["runs_naming_two_models"]])
        L += ["## events: transcript events per run\n",
              table(["batch", "agent|cell", "runs", "invalid", "runs with output-limit message", "messages",
                     "safeguard stops", "floors", "outcome of stopped runs", "invalid runs with an output-limit message",
                     "runs naming two models"], rows), "",
              "Committed run-events.jsonl of the rules-stated batch: " + json.dumps(e["rules_stated_committed"]), ""]
    (HERE / "stored_counts.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    print("written", jp)


if __name__ == "__main__":
    main()
