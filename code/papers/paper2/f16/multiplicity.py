"""Multiplicity of the per-rule paired comparisons of Appendix F.12 and F.13 (Table F15 and the 711 tests).

From the repository root:

    .venv/Scripts/python.exe -E -B papers/paper2/f16/multiplicity.py

Writes multiplicity.md and multiplicity.json next to itself. No grading run and no model call.

Data: the plans and statuses of core.py beside this file (the freeze-18 grades, read by core.Data and
core.round1), the unstated plans of the earlier request and round 1; the round-2 plans do not enter. A rule
fails in a plan when its status is fail; a skipped rule is not a failure (Section 4 of the draft), as
core.p_fail counts it. The paired bootstrap of each test is core.p_boot_ratio (floor resampling, seed
core.P_SEED), the form of Table F8 and of the recount record
records/benchmark-studies/first-round-per-rule-paired-failures-only-2026-12-03, whose loader was core.py as of
commit 36a8a25 (grades before freeze 18) and is no longer read.

Tests: for each agent, comparison and rule of rule set v2 (tiers 1 to 4), the exact two-sided McNemar test
on the discordant paired floors (mcnemar() of the same loader, the form Table F1 uses). Families: one per
agent and comparison, 79 rules each, as the draft counts them (Table F15 is comparison a); also the pooled
711 tests. Within a family: Holm (family-wise error 0.05) and Benjamini-Hochberg (false discovery rate
0.05), with m = all 79 rules (primary) and with m = the rules with at least one discordant floor.
The bootstrap verdict of each test (interval excludes zero) is that of the same paired floors.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core as K  # noqa: E402

ALPHA = 0.05
VEND = ["claude", "codex", "qwen"]
COMPS = [("a", "unstated one attempt to round 1 one attempt (Table F15)", "U once", "R1 once", None),
         ("b", "unstated own tools to round 1 grader, block 1", "U tools", "R1 grader", "F30"),
         ("c", "unstated one attempt to round 1 grader, block 1", "U once", "R1 grader", "F30")]


def holm(ps):
    m, order = len(ps), sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [0.0] * m, 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * ps[i]))
        out[i] = run
    return out


def bh(ps):
    m, order = len(ps), sorted(range(len(ps)), key=lambda i: ps[i])
    out, run = [0.0] * m, 1.0
    for k in range(m - 1, -1, -1):
        i = order[k]
        run = min(run, m * ps[i] / (k + 1))
        out[i] = min(1.0, run)
    return out


def adjust(rows, key):
    """Add Holm and BH under m = all rows ('all') and m = discordant rows ('disc')."""
    ps = [r["p"] for r in rows]
    for r, h, q in zip(rows, holm(ps), bh(ps)):
        r[f"holm_{key}_all"], r[f"bh_{key}_all"] = h, q
    dr = [r for r in rows if r["b"] + r["c"] > 0]
    for r, h, q in zip(dr, holm([r["p"] for r in dr]), bh([r["p"] for r in dr])):
        r[f"holm_{key}_disc"], r[f"bh_{key}_disc"] = h, q
    for r in rows:
        if r["b"] + r["c"] == 0:
            r[f"holm_{key}_disc"] = r[f"bh_{key}_disc"] = None


X = K.Data()
R1 = K.round1(X)
marks = {k: v[0] for k, v in json.loads((K.F1 / "marks.json").read_text(encoding="utf-8")).items()
         if not k.startswith("_")}
rules = [s for s, t, ty in X.meta if t in (1, 2, 3, 4) and ty == "rule"]
F30 = set(X.F30)
KIND = {}
for v in VEND:
    KIND[(v, "U once")] = {r["fid"]: r for r in X.E[(v, "implicit-once")]}
    KIND[(v, "U tools")] = {r["fid"]: r for r in X.E[(v, "implicit-tools")]}
    KIND[(v, "R1 once")] = {r["fid"]: r for r in R1[(v, "explicit-once")]}
    KIND[(v, "R1 grader")] = {r["fid"]: r for r in R1[(v, "explicit-grader")]}


def failed(r, sid):
    return (r["st"].get(sid) or {}).get("status") == "fail"


rows = []
for v in VEND:
    for cid, _lab, ka, kb, flo in COMPS:
        A, B = KIND[(v, ka)], KIND[(v, kb)]
        fs = sorted(f for f in A if f in B and A[f]["valid"] and B[f]["valid"] and (flo is None or f in F30))
        fam = []
        for sid in rules:
            fa = [failed(A[f], sid) for f in fs]
            fb = [failed(B[f], sid) for f in fs]
            up = sum((not x) and y for x, y in zip(fa, fb))    # fails in round 1 only
            down = sum(x and (not y) for x, y in zip(fa, fb))  # fails unstated only
            bt = K.p_boot_ratio([K.p_fail(A[f], sid) for f in fs], [1] * len(fs),
                                [K.p_fail(B[f], sid) for f in fs], [1] * len(fs))
            excl = bt["lo"] is not None and (bt["lo"] > 0 or bt["hi"] < 0)
            fam.append(dict(agent=v, comp=cid, rule=sid, mark=marks[sid], n=len(fs),
                            fail_unstated=sum(fa), fail_round1=sum(fb), b=up, c=down,
                            d=bt["d"], lo=bt["lo"], hi=bt["hi"],
                            boot=("up" if excl and bt["d"] > 0 else "down" if excl else "holds 0"),
                            p=K.mcnemar(up, down)))
        adjust(fam, "fam")
        rows += fam
adjust(rows, "pool")


def summary(rs, key):
    out = dict(tests=len(rs), discordant=sum(r["b"] + r["c"] > 0 for r in rs),
               boot_excl0=sum(r["boot"] != "holds 0" for r in rs),
               boot_up=sum(r["boot"] == "up" for r in rs), boot_down=sum(r["boot"] == "down" for r in rs),
               mcnemar_p05=sum(r["p"] < ALPHA for r in rs))
    for adj in ("holm", "bh"):
        for m in ("all", "disc"):
            k = f"{adj}_{key}_{m}"
            out[f"{adj}_{m}"] = sum(r[k] is not None and r[k] < ALPHA for r in rs)
    def lab(r):
        d = "up" if r["b"] > r["c"] else "down"
        return f"{r['rule']} ({d})" if key == "fam" else f"{r['agent']} {r['comp']} {r['rule']} ({d})"
    out["holm_rules"] = [lab(r) for r in sorted(rs, key=lambda r: r["p"]) if r[f"holm_{key}_all"] < ALPHA]
    out["bh_rules"] = [lab(r) for r in sorted(rs, key=lambda r: r["p"]) if r[f"bh_{key}_all"] < ALPHA]
    return out


SUM = {f"{v} {cid}": summary([r for r in rows if r["agent"] == v and r["comp"] == cid], "fam")
       for v in VEND for cid, *_ in COMPS}
SUM["pooled 711"] = summary(rows, "pool")


def fp(x):
    # mcnemar() of the loader rounds p to 6 decimals, so 0 means below 5e-07
    return "-" if x is None else "<1e-06" if x == 0 else (f"{x:.2g}" if x < 0.001 else f"{x:.3f}")


md = ["# Multiplicity of the per-rule paired comparisons (Appendix F.12, F.13)", "",
      "Built by multiplicity.py (this folder); see its docstring. b: floors where the rule fails in the round 1 "
      "plan only; c: in the unstated plan only. p: exact two-sided McNemar on b and c. Holm and BH within the "
      "family (agent and comparison, m = 79), and Holm and BH over the pooled 711 tests. Boot: the floor "
      "bootstrap interval of core.py (core.p_boot_ratio), count b.", "",
      "## Summary", "",
      "| Family | Tests | Discordant | Boot excludes 0 (up/down) | McNemar p<0.05 | Holm (m=79) | BH (m=79) "
      "| Holm (m=discordant) | BH (m=discordant) |",
      "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for k, s in SUM.items():
    md.append(f"| {k} | {s['tests']} | {s['discordant']} | {s['boot_excl0']} ({s['boot_up']}/{s['boot_down']}) "
              f"| {s['mcnemar_p05']} | {s['holm_all']} | {s['bh_all']} | {s['holm_disc']} | {s['bh_disc']} |")
for v in VEND:
    for cid, lab, *_ in COMPS:
        fam = sorted([r for r in rows if r["agent"] == v and r["comp"] == cid], key=lambda r: (r["p"], r["rule"]))
        md += ["", f"## {v}, comparison ({cid}): {lab}", "",
               "| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p "
               "| BH q | Holm p, pooled 711 | BH q, pooled 711 |",
               "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for r in fam:
            ci = "-" if r["lo"] is None else f"{r['d']:+.1f} [{r['lo']:.1f}, {r['hi']:.1f}]"
            md.append(f"| `{r['rule']}` | {r['mark']} | {r['n']} | {r['fail_unstated']} | {r['fail_round1']} "
                      f"| {r['b']} | {r['c']} | {ci} | {r['boot']} | {fp(r['p'])} | {fp(r['holm_fam_all'])} "
                      f"| {fp(r['bh_fam_all'])} | {fp(r['holm_pool_all'])} | {fp(r['bh_pool_all'])} |")
(HERE / "multiplicity.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
(HERE / "multiplicity.json").write_text(json.dumps(dict(summary=SUM, rows=rows), indent=1) + "\n",
                                        encoding="utf-8", newline="\n")
for k, s in SUM.items():
    print(k, {x: y for x, y in s.items() if not x.endswith("_rules")})
    print("  holm:", s["holm_rules"])
    print("  bh:", s["bh_rules"])
