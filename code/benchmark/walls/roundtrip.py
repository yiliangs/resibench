"""Coverage check: every built floor restated in the wall format and converted back.

For each instance of a set (instances/<set>/: its manifest, instances and answers/): reverse.py
restates the built answer as a wall-format file (serialised to JSON text and parsed back), every
built wall, thick or thin, as an ordinary drawn wall; walls.py converts that file to an answer,
which is graded. The reference (answers/<fid>.json through grade.answer_to_output) is graded with
the same wall bands, so the two differ only in their spaces and doors. The floor passes when
  - the code, practice and preference verdicts are identical,
  - every reference room has a round-trip room of the same type in the same unit, every
    corridor a corridor, each with an area within AREA_REL of the reference (or AREA_ABS m2,
    whichever is larger),
  - every reference door is placed.

It also reports what the built floors measure in the wall format: the thickness distribution
of the walls and facades reverse.py restates (the basis of grade.WALL_MAX), and how many
round-trip answers pass the wall thickness and tiling checks.

  python -E benchmark/walls/roundtrip.py [--set rerun150] [--ids 81,452] [--procs 4] [--out FILE]

Prints one line per failing instance, the failures grouped by cause, the measurements and one
result line.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent
sys.path.insert(0, str(HERE))

AREA_REL = 0.01   # 1 per cent
AREA_ABS = 0.05   # m2


def _poly(G, obj):
    import shapely
    g = G.to_poly(obj)
    return g if g.is_valid else shapely.make_valid(g)


NOTE_START = "verdict depends on the ring start"     # a grader property, not a round-trip loss
NOTE_DOOR = "built door joins fewer than two graded spaces"  # refused by the converter, as it should be
NOTES = (NOTE_START, NOTE_DOOR)


def _restart(G, ref, out):
    """out with each room ring rotated to start at the vertex nearest its reference ring's
    first vertex (the reference room of the same unit and type it overlaps most)."""
    import copy
    import math
    out = copy.deepcopy(out)
    for ru, ou in zip(ref["units"], out["units"]):
        for r in ou["rooms"]:
            g = _poly(G, r["polygon"])
            cands = [x for x in ru["rooms"] if x["type"] == r["type"]]
            if not cands or isinstance(r["polygon"], dict):
                continue
            best = max(cands, key=lambda x: _poly(G, x["polygon"]).intersection(g).area)
            ring = best["polygon"]["exterior"] if isinstance(best["polygon"], dict) else best["polygon"]
            p0 = ring[0]
            k = min(range(len(r["polygon"])), key=lambda i: math.dist(r["polygon"][i], p0))
            r["polygon"] = r["polygon"][k:] + r["polygon"][:k]
    return out


def _match(G, ref, got):
    """Problems matching reference spaces [(key, poly)] to round-trip spaces [(key, poly)]."""
    probs = []
    pool = defaultdict(list)
    for k, p in got:
        pool[k].append(_poly(G, p))
    for k, p in ref:
        g = _poly(G, p)
        if g.area <= 0:
            continue
        best = max(pool.get(k, []), key=lambda h: h.intersection(g).area, default=None)
        if best is None or best.intersection(g).area < 0.5 * g.area:
            probs.append(("space missing", f"{k} {g.area:.2f} m2"))
            continue
        tol = max(AREA_REL * g.area, AREA_ABS)
        if abs(best.area - g.area) > tol:
            probs.append(("area off", f"{k} {g.area:.2f} -> {best.area:.2f} m2"))
    return probs


def _verdicts(r):
    """The three verdicts of an evaluate result: code, practice, preference."""
    return r["verdict"], r["practice_verdict"], r["preference_verdict"]


def _status(r, name):
    return next((c["status"] for c in r["checks"] if c["check"] == name), None)


def one(job):
    fid, cond, folder = job
    import walls as W
    import reverse as R
    G = W.grader()
    try:
        inst = json.loads((folder / f"{fid}_{cond}.json").read_text(encoding="utf-8"))
        ans = json.loads((folder / "answers" / f"{fid}.json").read_text(encoding="utf-8"))
        spec = R.reverse(ans, inst, G)
        text = json.dumps(spec)
        out, rep = W.convert(inst, W.parse_spec(text, inst))
        ref = dict(G.answer_to_output(ans, cond), walls=out["walls"])
        r0 = G.evaluate(inst, json.dumps(ref), 0.05)
        r1 = G.evaluate(inst, json.dumps(out), 0.05)
    except Exception as e:  # noqa: BLE001
        return {"floor_id": fid, "condition": cond, "ok": False,
                "causes": [("error", f"{type(e).__name__}: {e}")]}
    causes = []
    if _verdicts(r0) != _verdicts(r1):
        # the format carries no ring start; the grader's angle check simplifies each room by
        # 0.02 m, which depends on it. Grade once more with every round-trip ring started where
        # its reference ring starts: a match then is that grader property, not a loss.
        r2 = G.evaluate(inst, json.dumps(_restart(G, ref, out)), 0.05)
        if _verdicts(r0) == _verdicts(r2):
            causes.append((NOTE_START, "; ".join(map(str, _verdicts(r1))) + " with the converter's ring starts"))
            r1 = r2
    if r0["verdict"] != r1["verdict"]:
        causes.append(("code verdict differs", f"{r0['verdict']} -> {r1['verdict']}"))
    for tier in ("practice", "preference"):
        if r0[f"{tier}_verdict"] != r1[f"{tier}_verdict"]:
            causes.append((f"{tier} verdict differs",
                           f"{r0[f'{tier}_verdict']} -> {r1[f'{tier}_verdict']}"))
    rk = [((u["unit_index"], r["type"]), r["polygon"]) for u in ref["units"] for r in u["rooms"]]
    gk = [((u["unit_index"], r["type"]), r["polygon"]) for u in out["units"] for r in u["rooms"]]
    rk += [(("public", "corridor"), c) for c in ref["corridors"]]
    gk += [(("public", "corridor"), c) for c in out["corridors"]]
    causes += _match(G, rk, gk)
    if len(out["doors"]) != len(spec["doors"]):
        # a built door that touches fewer than two distinct spaces (and not the outside) joins
        # nothing in the reference either: the converter rightly refuses it
        idx = [int(s.split("]")[0].split("[")[1]) for s in rep.bad_doors]
        spec_door_polys = [W.poly_json(q) for d in ans["doors"]
                           for q in W._parts(_poly(G, d["polygon"])) if q.area > 0]
        spaces = [_poly(G, r["polygon"]) for u in ans["units"] for r in u["rooms"]]
        # the spaces the grader reads; other_public spaces are not in its schema, so a door
        # between them joins nothing graded (floor 12863, door 7)
        spaces += [_poly(G, c) for c in ans["corridors"]] + [_poly(G, c["polygon"]) for c in ans["cores"]]
        outline = _poly(G, inst["outline"])
        real = []
        for i in idx:
            dg = _poly(G, spec_door_polys[i]).buffer(G.TOUCH)
            n = sum(1 for s in spaces if s.intersects(dg)) + (0 if outline.contains(dg) else 1)
            if n >= 2:
                real.append(rep.bad_doors[idx.index(i)])
        if real:
            causes.append(("door not placed", f"{len(real)} of {len(spec['doors'])}: {real[:2]}"))
        else:
            causes.append((NOTE_DOOR, f"{len(idx)}: {rep.bad_doors[:2]}"))
    if rep.bad_labels:
        causes.append(("label not placed", "; ".join(rep.bad_labels[:2])))
    thick = [w["thickness"] for w in spec["walls"] if w["thickness"] > 0]
    if spec["facade"] > 0:
        thick.append(spec["facade"])
    return {"floor_id": fid, "condition": cond, "ok": all(c in NOTES for c, _ in causes),
            "noted": any(c in NOTES for c, _ in causes), "causes": causes,
            "ref": list(_verdicts(r0)), "rt": list(_verdicts(r1)),
            "walls": len(spec["walls"]), "labels": len(spec["labels"]), "doors": len(spec["doors"]),
            "thickness": thick, "coverage": r1["coverage"], "unlabelled_area": round(rep.unlabelled_area, 4),
            "wall_thickness": _status(r1, "wall thickness"), "tiling": _status(r1, "tiling")}


def jobs(which, ids):
    folder = V1 / "instances" / which
    man = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    keys = sorted((r["floor_id"], r["condition"]) for r in man["instances"])
    if ids:
        keys = [k for k in keys if k[0] in ids]
    return [(f, c, folder) for f, c in keys]


def _q(xs, p):
    """The p-quantile of sorted xs (nearest rank)."""
    return xs[min(len(xs) - 1, max(0, round(p * len(xs) + 0.5) - 1))]


def measurements(rows):
    """Lines describing the restated walls and the round-trip answers' wall and tiling checks."""
    import math
    W = sorted((t, r["floor_id"]) for r in rows if "thickness" in r for t in r["thickness"])
    if not W:
        return []
    ts = [t for t, _ in W]
    top, seen = [], set()
    for t, f in reversed(W):
        if f not in seen:
            seen.add(f)
            top.append(f"{t:.3f} m (floor {f})")
        if len(top) == 8:
            break
    cap = math.ceil(round(ts[-1] / 0.05, 6)) * 0.05
    graded = [r for r in rows if r.get("tiling")]
    cov = sorted(r["coverage"] for r in graded if r.get("coverage") is not None)
    L = [f"restated wall and facade thicknesses: {len(ts)} walls on {len({f for _, f in W})} floors; "
         f"median {_q(ts, 0.5):.3f} m, p95 {_q(ts, 0.95):.3f} m, p99 {_q(ts, 0.99):.3f} m, "
         f"max {ts[-1]:.3f} m",
         f"  thickest, one per floor: {', '.join(top)}",
         f"  smallest 0.05 m step every restated wall meets: {cap:.2f} m",
         f"wall thickness check on the round-trip answers: "
         f"{sum(r['wall_thickness'] == 'pass' for r in graded)} of {len(graded)} pass"]
    if cov:
        L.append(f"tiling check on the round-trip answers: "
                 f"{sum(r['tiling'] == 'pass' for r in graded)} of {len(graded)} pass; coverage "
                 f"min {cov[0]:.4f}, median {_q(cov, 0.5):.4f}")
    return L


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="rerun150", help="a folder under instances/ with a manifest")
    ap.add_argument("--ids", default="")
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--out")
    a = ap.parse_args()
    ids = {int(x) for x in a.ids.split(",") if x.strip()}
    J = jobs(a.set, ids)
    procs = max(1, min(a.procs, 4))
    with ProcessPoolExecutor(procs) as ex:
        rows = list(ex.map(one, J, chunksize=1))
    if a.out:
        Path(a.out).write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    groups = defaultdict(list)
    for r in rows:
        if r["causes"]:
            print(f"{r['floor_id']}_{r['condition']}{'' if r['ok'] else ' FAIL'}: "
                  + " | ".join(f"{c}: {d}" for c, d in r["causes"]))
            for c in sorted({c for c, _ in r["causes"]}):
                groups[c].append(f"{r['floor_id']}_{r['condition']}")
    print("\ncauses (instances):")
    for c, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        print(f"  {c}{' [note, not a failure]' if c in NOTES else ''}: {len(v)} "
              f"({', '.join(v[:12])}{' ...' if len(v) > 12 else ''})")
    print()
    for line in measurements(rows):
        print(line)
    n_ok = sum(r["ok"] for r in rows)
    n_note = sum(r["ok"] and r.get("noted", False) for r in rows)
    print(f"\nround trip ({a.set}): {n_ok} of {len(rows)} instances pass "
          f"({n_note} of them with a note)")
    return 0 if n_ok == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
