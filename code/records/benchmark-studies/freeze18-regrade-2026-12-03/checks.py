"""Checks A to C of freeze18-regrade-2026-12-03.md over the five grades files of this folder.

    python -E -B checks.py [--f17-units <units-f17-corrected-2.jsonl>] [--out <tables.md>]

A  statement statuses: per plan, the (id, status) list in order and each statement's by_unit, against the
   stored per-statement grades of the same plan; every plan that differs is listed with the statements that
   differ and what the two grades record about its parse (stored first failure, the freeze-18 format error,
   repeated wall points in the text).
B  unit rows: per unit, the freeze-18 unit row against the stored row with the programme and bedroom-door
   corrections (score within 1e-4, disqualified, the set of (cut id, step), a stored `missing` m mapped to
   (programme.missing_<m>, death) and a stored cut to <family>.<kind>). The freeze-17 batch's corrected
   units were written outside the repository; pass their file with --f17-units, or that set is skipped.
C  pass counts per set and cell on the floors named: law (verdict PASS), practice, the architects' judgment
   and all three (tables.all_three), a ledger row that is not a valid plan counting as failing, validity as
   papers/paper2/f16/core.py defines it per set. Beside them the same counts under the rules of the
   parent agent's recount (law: no tier-1 rule other than the two door rules with status fail; practice:
   fewer than 3 distinct tier-2 rules with status fail; architects: no unit with a death cut or a programme
   miss), once on the freeze-18 grades and once on the stored grades and stored corrected units, so that a
   difference from the expected counts can be placed on one side.
Reads only, apart from --out (default tables-freeze18-regrade.md in this folder).
"""
from __future__ import annotations

import gzip
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tasks as T  # noqa: E402

ROOT, STUDIES = T.ROOT, T.STUDIES
sys.path.insert(0, str(ROOT / "benchmark"))
ARCH = STUDIES / "architect-score-corrections-2026-12-01"
BUILT_G = STUDIES / "built-plans-per-statement-freeze16-2026-12-01"
SETS = ("built", "batch", "stated", "round1", "earlier")
STORED_GRADES = {"built": BUILT_G / "grades-built.jsonl", "batch": T.F17G / "grades-batch.jsonl.gz",
                 "stated": T.STATED / "grades-batch.jsonl.gz", "round1": T.F1 / "grades-batch.jsonl.gz",
                 "earlier": BUILT_G / "grades-plans.jsonl.gz"}
STORED_UNITS = {"built": ARCH / "units-built-corrected-2.jsonl", "batch": None,
                "stated": T.STATED / "units-batch-corrected-2.jsonl", "round1": T.F1 / "units-batch-corrected-2.jsonl",
                "earlier": ARCH / "units-record-corrected-2.jsonl"}
DOOR_RULES = {"entrance door width", "room door width"}
VERD = (("law", "verdict"), ("practice", "practice_verdict"), ("architects", "architect_verdict"))
# Expected counts on the 90 shared floors (law, practice, architects, all three), copied from the brief of
# 2026-12-03: the parent agent's independent recount on the stored grades under the rules of the docstring.
EXPECTED = {("built", "built"): (81, 86, 67, 62),
            ("claude", "implicit-once"): (55, 73, 38, 27), ("claude", "implicit-tools"): (61, 75, 48, 34),
            ("claude", "explicit-once"): (63, 72, 69, 62),
            ("codex", "implicit-once"): (60, 49, 41, 27), ("codex", "implicit-tools"): (73, 53, 41, 27),
            ("codex", "explicit-once"): (71, 84, 77, 67),
            ("qwen", "implicit-once"): (10, 34, 16, 5), ("qwen", "implicit-tools"): (15, 33, 16, 5),
            ("qwen", "explicit-once"): (3, 37, 13, 3)}


def readj(p):
    p = Path(p)
    op = gzip.open if p.suffix == ".gz" else open
    with op(p, "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def key(r):
    return r["column"], int(r["floor"])


def table(head, rows):
    return "\n".join([" | ".join(head), "|".join(["---"] * len(head))]
                     + [" | ".join(str(x) for x in r) for r in rows])


# ------------------------------------------------------------------ A

def stmt_sig(row):
    st = row.get("statements") or []
    return [(s["id"], s["status"]) for s in st], [s.get("by_unit") for s in st]


def check_a(name, new, stored):
    sto = {key(r): r for r in stored}
    equal, diff, missing = 0, [], []
    for k, n in new.items():
        s = sto.get(k)
        if s is None:
            missing.append(k)
            continue
        if "error" not in s and "error" not in n and stmt_sig(s) == stmt_sig(n):
            equal += 1
            continue
        if "error" in s or "error" in n:
            what = [f"stored error {s.get('error')}" if "error" in s else "",
                    f"new error {n.get('error')}" if "error" in n else ""]
            diff.append((k, "; ".join(x for x in what if x), s, n))
            continue
        a, b = stmt_sig(s), stmt_sig(n)
        parts = []
        if [i for i, _ in a[0]] != [i for i, _ in b[0]]:
            parts.append("statement lists differ")
        else:
            for (i, x), (_j, y), ux, uy in zip(a[0], b[0], a[1], b[1]):
                if x != y:
                    parts.append(f"{i} {x} -> {y}")
                elif ux != uy:
                    parts.append(f"{i} by_unit")
        diff.append((k, ", ".join(parts[:6]) + (f" (+{len(parts) - 6} more)" if len(parts) > 6 else ""), s, n))
    return equal, diff, missing, len(set(sto) - set(new))


def reason(s, n):
    sf = s.get("first_failure") if "first_failure" in s else None
    sv = s.get("verdict")
    was_parse = sf == "parse" or sv == "FAIL at parse"
    rp = n.get("repeated_points")
    if "error" in s:
        return (f"the stored row carries its driver's error instead of statuses; the text repeats {rp} wall "
                f"point(s), dropped since freeze 17, and freeze 18 grades it (law first failure "
                f"{n.get('first_failure')})")
    if was_parse and n.get("first_failure") != "parse" and rp:
        return f"stored as a parse failure ({sv}); its text repeats {rp} wall point(s), dropped since freeze 17, so it converts now"
    return (f"stored verdict {sv}, freeze-18 verdict {n.get('verdict')}, format error {n.get('format_error')}, "
            f"repeated points {rp}")


# ------------------------------------------------------------------ B

def stored_cutset(u):
    return ({(f"{c['family']}.{c['kind']}", c["step"]) for c in u.get("cuts") or []}
            | {(f"programme.missing_{m}", "death") for m in u.get("missing") or []})


def check_b(new, stored):
    sto = defaultdict(list)
    for u in stored:
        sto[key(u)].append(u)
    nu = {k: r.get("unit_scores") for k, r in new.items() if r.get("unit_scores")}
    counts, mism = Counter(), []
    for k in sorted(set(sto) | set(nu), key=lambda x: (x[0], x[1])):
        a, b = sto.get(k), nu.get(k)
        if a is None:
            counts["plans scored only under freeze 18"] += 1
            mism.append((k, None, f"no stored unit row; freeze 18 has {len(b)} unit row(s); the run timed out: "
                                  f"{bool(new[k].get('timed_out'))}"))
            continue
        if b is None:
            counts["plans with stored unit rows and no freeze-18 unit row"] += 1
            r = new.get(k)
            errs = [u["error"] for u in a if "error" in u]
            mism.append((k, None, (f"stored error row ({'; '.join(errs)})" if errs else f"{len(a)} stored unit rows")
                         + ", freeze 18 none" + (
                f" (freeze-18 verdict {r.get('verdict')})" if r else " (plan not graded under freeze 18)")))
            continue
        counts["plans compared"] += 1
        aerr = [u for u in a if "error" in u]
        berr = [u for u in b if "error" in u]
        if aerr or berr:
            if aerr and berr and len(a) == len(b) == 1:
                counts["plans with an error row on both sides"] += 1
            else:
                counts["plans with an error row on one side"] += 1
                mism.append((k, None, f"stored {[u.get('error') for u in aerr] or len(a)} units, freeze 18 "
                                      f"{[u.get('error') for u in berr] or len(b)} units"))
            continue
        ai = {u["unit_index"]: u for u in a}
        bi = {u["unit"]: u for u in b}
        if set(ai) != set(bi):
            counts["plans with a different unit set"] += 1
            mism.append((k, None, f"units stored {sorted(ai)}, freeze 18 {sorted(bi)}"))
            continue
        for i in sorted(ai):
            x, y = ai[i], bi[i]
            counts["unit rows compared"] += 1
            bad = []
            if abs(x["score"] - y["score"]) > 1e-4:
                bad.append(f"score {x['score']} -> {y['score']}")
            if bool(x["disqualified"]) != bool(y["disqualified"]):
                bad.append(f"disqualified {x['disqualified']} -> {y['disqualified']}")
            cx, cy = stored_cutset(x), {(c["id"], c["step"]) for c in y["cuts"]}
            if cx != cy:
                bad.append(f"cuts only stored {sorted(cx - cy)}, only freeze 18 {sorted(cy - cx)}")
            if bad:
                counts["unit rows that differ"] += 1
                mism.append((k, i, "; ".join(bad)))
            else:
                counts["unit rows equal"] += 1
    return counts, mism


# ------------------------------------------------------------------ C

def law_recount(row):
    return not any(s["tier"] == 1 and s["type"] == "rule" and s["status"] == "fail" and s["id"] not in DOOR_RULES
                   for s in row.get("statements") or [])


def practice_recount(row):
    return len({s["id"] for s in row.get("statements") or []
                if s["tier"] == 2 and s["type"] == "rule" and s["status"] == "fail"}) < 3


def arch_recount_new(row):
    return bool(row.get("unit_scores")) and not any(c["step"] == "death" for u in row["unit_scores"]
                                                    for c in u.get("cuts") or [])


def arch_recount_stored(units):
    return not any(c["step"] == "death" for u in units for c in u.get("cuts") or []) and not any(
        u.get("missing") for u in units)


def ledger_runs(name):
    """[(agent, cell, column, floor, valid)] of a set's ledger rows, validity as papers/paper2/f16/core.py."""
    if name == "built":
        return None
    runs = []
    plans = None
    if name == "round1":
        scored = {(u["agent"], u["column"].split("|")[1], int(u["floor"])) for u in readj(T.F1 / "units-batch-corrected-2.jsonl")
                  if "error" not in u}
        graded = {(g["agent"], g["column"].split("|")[1], int(g["floor"])) for g in readj(T.F1 / "grades-batch.jsonl.gz")}
    if name == "earlier":
        plans = {key(p) for p in readj(T.EARLIER / "plans-record.jsonl")}
    for tag, cells, path, pl in T.ledgers(name):
        seen = set()
        for r in readj(path):
            if r["cell"] not in cells:
                continue
            v, fid, cell = r["vendor"], int(r["floor_id"]), r["cell"]
            if (v, cell, fid) in seen:
                continue
            seen.add((v, cell, fid))
            col, to = f"{tag}|{cell}", bool(r.get("timed_out"))
            if name == "round1":
                valid = (not to) and (v, cell, fid) in scored and (v, cell, fid) in graded
            else:
                valid = (not to) and (col, fid) in (pl if pl is not None else plans)
            runs.append((v, cell, col, fid, valid))
    return runs


def counts_for(rows, floors):
    """rows: {floor: (valid, new row, stored row, stored units)}; four tuples of four counts."""
    out = {"freeze 18": [0] * 4, "recount rules, freeze-18 grades": [0] * 4, "recount rules, stored grades": [0] * 4}
    import tables as TB
    for f in floors:
        valid, n, s, su = rows.get(f, (False, None, None, None))
        if not valid:
            continue
        if n and "error" not in n:
            p = [n.get(k) == "PASS" for _, k in VERD]
            out["freeze 18"] = [a + b for a, b in zip(out["freeze 18"], p + [TB.all_three(n)])]
            q = [law_recount(n), practice_recount(n), arch_recount_new(n)]
            out["recount rules, freeze-18 grades"] = [a + b for a, b in zip(out["recount rules, freeze-18 grades"],
                                                                             q + [all(q)])]
        if s and "error" not in s:
            q = [law_recount(s), practice_recount(s), su is not None and arch_recount_stored(su)]
            out["recount rules, stored grades"] = [a + b for a, b in zip(out["recount rules, stored grades"],
                                                                          q + [all(q)])]
    return out


# ------------------------------------------------------------------ main

def main():
    a = sys.argv[1:]
    f17u = Path(a[a.index("--f17-units") + 1]) if "--f17-units" in a else None
    out = Path(a[a.index("--out") + 1]) if "--out" in a else HERE / "tables-freeze18-regrade.md"
    STORED_UNITS["batch"] = f17u
    man = json.loads((ROOT / "benchmark/instances/rerun150/manifest.json").read_text(encoding="utf-8"))
    order = [r["floor_id"] for r in man["order"]]
    inst_order = [r["floor_id"] for r in man["instances"]]
    block = {f: i // 30 + 1 for i, f in enumerate(order)}
    F90 = [f for f in order if block[f] <= 3]
    F30 = [f for f in order if block[f] == 1]
    md = ["# Checks of the freeze-18 regrade (written by checks.py)", ""]
    md.append(f"Manifest: {len(order)} floors in `order`; `order` equals the order of `instances`: "
              f"{order == inst_order}; the first 90 floors of the two lists are the same set: "
              f"{set(order[:90]) == set(inst_order[:90])}. Blocks are cut from `order`, as bench.py blocks() and "
              f"papers/paper2/f16/core.py cut them; blocks 1 to 3 hold {len(F90)} floors, block 1 {len(F30)}.")
    new = {n: {key(r): r for r in readj(HERE / f"grades-{n}.jsonl.gz")} for n in SETS}
    stored = {n: readj(STORED_GRADES[n]) for n in SETS}
    stored["earlier"] = [r for r in stored["earlier"] if r["column"].split("|")[0] in T.EARLIER_TAGS]
    units = {n: (readj(STORED_UNITS[n]) if STORED_UNITS[n] and Path(STORED_UNITS[n]).is_file() else None) for n in SETS}

    # A
    md += ["", "## A. Statement statuses against the stored grades", ""]
    rows, lines = [], []
    for n in SETS:
        eq, diff, miss, extra = check_a(n, new[n], stored[n])
        rows.append([n, len(new[n]), len(stored[n]), eq, len(diff), len(miss), extra])
        for k, what, s, nn in diff:
            lines.append(f"- {n} `{k[0]}` floor {k[1]}: {what}. Reason: {reason(s, nn)}.")
        for k in miss:
            lines.append(f"- {n} `{k[0]}` floor {k[1]}: graded under freeze 18, no stored grade.")
    md += [table(["set", "plans graded", "stored rows", "equal", "differ", "no stored row",
                  "stored rows not graded"], rows), "", "Plans that differ:", ""] + (lines or ["- none"])

    # B
    md += ["", "## B. Unit rows against the stored corrected rows", ""]
    rows, lines = [], []
    for n in SETS:
        if units[n] is None:
            rows.append([n, "stored file not given", "", "", "", ""])
            continue
        c, mism = check_b(new[n], units[n])
        rows.append([n, c["plans compared"], c["unit rows compared"], c["unit rows equal"], c["unit rows that differ"],
                     "; ".join(f"{k} {v}" for k, v in c.items() if k not in
                               ("plans compared", "unit rows compared", "unit rows equal", "unit rows that differ"))
                     or "none"])
        for k, i, what in mism:
            lines.append(f"- {n} `{k[0]}` floor {k[1]}" + (f" unit {i}" if i is not None else "") + f": {what}")
    md += [table(["set", "plans compared", "unit rows compared", "equal", "differ", "other"], rows), "",
           "Mismatches:", ""] + (lines or ["- none"])

    # C
    md += ["", "## C. Pass counts", ""]
    per = {}
    for n in SETS:
        su = defaultdict(list)
        for u in units[n] or []:
            su[key(u)].append(u)
        sg = {key(r): r for r in stored[n]}
        if n == "built":
            per[("built", "built", "built")] = {f: (True, new[n].get(("built", f)), sg.get(("built", f)),
                                                    su.get(("built", f)) if units[n] is not None else None)
                                                for f in order}
            continue
        for v, cell, col, fid, valid in ledger_runs(n):
            per.setdefault((n, v, cell), {})[fid] = (valid, new[n].get((col, fid)), sg.get((col, fid)),
                                                     su.get((col, fid), []) if units[n] is not None else None)
    head = ["set", "agent", "cell", "floors", "valid", "expected (law / practice / architects / all three)",
            "freeze 18", "recount rules, freeze-18 grades", "recount rules, stored grades"]
    rows90 = []
    for (n, v, cell), rs in per.items():
        if n not in ("built", "batch", "stated") or cell == "explicit-grader":
            continue
        c = counts_for(rs, F90)
        exp = EXPECTED.get((v, cell))
        rows90.append([n, v, cell, len(F90), sum(rs.get(f, (False,))[0] for f in F90),
                       " / ".join(map(str, exp)) if exp else "",
                       " / ".join(map(str, c["freeze 18"])) + ("" if exp and tuple(c["freeze 18"]) == exp else " *"),
                       " / ".join(map(str, c["recount rules, freeze-18 grades"])),
                       " / ".join(map(str, c["recount rules, stored grades"]))])
    md += ["On the 90 shared floors (blocks 1 to 3). An asterisk marks freeze-18 counts that differ from the "
           "expected counts. The stored-grades recount for the freeze-17 batch needs --f17-units for the "
           "architects' column.", "", table(head, rows90), ""]
    rows_new = []
    for (n, v, cell), rs in per.items():
        if n == "built":
            fl, lab = order, "all 150"
        elif n in ("batch", "stated") and cell != "explicit-grader":
            continue
        elif cell == "explicit-grader" and n == "stated":
            fl, lab = F30, "block 1"
        elif n == "round1":
            fl, lab = sorted(rs), "all of the cell"
        elif n == "earlier":
            fl, lab = (F90, "blocks 1 to 3") if cell == "implicit-once" else (order, "all 150")
        else:
            continue
        c = counts_for(rs, fl)
        rows_new.append([n, v, cell, f"{len(fl)} ({lab})", sum(rs.get(f, (False,))[0] for f in fl), "",
                         " / ".join(map(str, c["freeze 18"])),
                         " / ".join(map(str, c["recount rules, freeze-18 grades"])),
                         " / ".join(map(str, c["recount rules, stored grades"]))])
    md += ["Other counts (no expected value):", "", table(head, rows_new), ""]
    text = "\n".join(md) + "\n"
    out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
