"""Build the v1 benchmark instances, hidden answers and filled prompts.

  python -E -P benchmark/build_instances.py --out DIR [floor_id ...]

Run from the repository root. Reads MSD v2 through benchmark/egress/egress_probe.py.

An instance is the outline, the floor plate area, the cores and the programme, nothing else:
the cores are given in every instance and no interior structural wall appears in any
(Author decisions of 2026-11-14 and 2026-11-15, which dropped the cores-free condition and
the structural walls). The "condition" field stays "given" because the grader, the prompts and
the runner still read it. The instance sets committed before 2026-11-15 (v1/instances/*_given.json
and *_free.json, with walls) are the record of the earlier runs and are not rebuilt.

Writes, per floor, under DIR:
  instances/<floor>_given.json            what the model sees
  answers/<floor>.json                    the built geometry in the output format (hidden)
  prompts/<floor>_given_<blind|rules>.md
The instance sets themselves are written by instances/build_set.py.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "egress"))
sys.path.insert(0, str(HERE))
import importlib.util  # noqa: E402
import egress_probe as ep  # noqa: E402
import grade as G  # noqa: E402  (the v1 grader: typology rule)
import room_labels  # noqa: E402  (labels of built rooms, rules L1 to L5 and L7)

_spec = importlib.util.spec_from_file_location("frontier_v0_build", HERE / "build_instances_v0.py")
v0 = importlib.util.module_from_spec(_spec)  # the v0 trial builder: outline, snapping, vocabulary
_spec.loader.exec_module(v0)

DEFAULT_FLOORS = [23763, 42966, 23055, 15314, 452]
# the example prompt written per floor and template: the once cell of each template, as the
# zero-shot mode was the default of the prompt filling this replaces (agent judgment: keeps the
# committed example prompts, prompts/<floor>_given_<blind|rules>.md, unchanged)
PROMPT_CELLS = {"blind": "implicit-once", "rules": "explicit-once"}


def load_run():
    """harness/run.py, whose render() is the one prompt renderer (the module name bench.py uses)."""
    mod = sys.modules.get("frontier_v1_run")
    if mod is None:
        spec = importlib.util.spec_from_file_location("frontier_v1_run", HERE / "harness" / "run.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules["frontier_v1_run"] = mod
        spec.loader.exec_module(mod)
    return mod


def build(fid, rows):
    """(instance, answer) of one floor; ValueError when the floor cannot be an instance."""
    p = ep.parse_floor(rows)
    out = v0.outline_of(p)
    dx, dy = out.bounds[0], out.bounds[1]
    out_s = v0.main_part(v0.snap(out, dx, dy))

    cores, corridors, other_public = [], [], []
    for st, rt, g in p["public"]:
        for q in v0.snap(g, dx, dy):
            if st in v0.CORE_TYPES:
                cores.append({"type": v0.CORE_TYPES[st], "polygon": v0.poly_json(q, dx, dy), "_g": q})
            elif st in ep.CORRIDOR_SUBTYPES:
                corridors.append(v0.poly_json(q, dx, dy))
            else:
                other_public.append({"subtype": st, "polygon": v0.poly_json(q, dx, dy)})

    uids = sorted(p["rooms"].keys())
    units, dropped, unknown = [], Counter(), Counter()
    for k, u in enumerate(uids):
        rooms = []
        for st, rt, g in p["rooms"][u]:
            if st not in v0.VOCAB:
                unknown[st] += 1
                continue
            t = v0.VOCAB[st]
            if t is None:
                dropped[st] += 1
                continue
            for q in v0.snap(g, dx, dy):
                rooms.append({"type": t, "subtype": st, "polygon": v0.poly_json(q, dx, dy), "_g": q})
        units.append({"unit_index": k, "unit_id": u, "rooms": rooms})
    if unknown:
        raise ValueError(f"unmapped residential subtypes {dict(unknown)}")

    doors = []
    for kind, gs in (("entrance", p["edoors"]), ("room", p["doors"])):
        for g in gs:
            for q in v0.snap(g, dx, dy):
                doors.append({"kind": kind, "polygon": v0.poly_json(q, dx, dy), "_g": q})

    # Room types from the source subtype and the door graph (room_labels, rules L1 to L5 and L7);
    # the programme below and the answer read the labelled types.
    dgs = [d["_g"] for d in doors]
    egs = [d["_g"] for d in doors if d["kind"] == "entrance"]
    for un in units:
        typ, rules = room_labels.label_unit(
            [(r["subtype"], r["type"], r["_g"]) for r in un["rooms"]], dgs, egs)
        for r, t in zip(un["rooms"], typ):
            r["type"] = t
        un["label_rules"] = rules
    doors = [{k: v for k, v in d.items() if k != "_g"} for d in doors]

    programme = []
    for un in units:
        types = [r["type"] for r in un["rooms"]]
        net = sum(r["_g"].area for r in un["rooms"] if r["type"] != "balcony")
        programme.append({"unit_index": un["unit_index"], "rooms": G.zimmer(types),
                          "net_area": int(round(net)),
                          "_net_built": round(net, 2)})

    plate = round(out_s.area, 2)
    inst = {"floor_id": fid, "units": len(units),
            "outline": v0.ring(out_s.exterior.coords, 0, 0), "plate_area": plate,
            "condition": "given",
            "cores": [{"type": c["type"], "polygon": c["polygon"]} for c in cores],
            "programme": [{k: v for k, v in q.items() if not k.startswith("_")} for q in programme]}
    unit_net = sum(q["_net_built"] for q in programme)
    answer = {
        "floor_id": fid, "offset": [dx, dy],
        "units": [{"unit_index": u["unit_index"], "unit_id": u["unit_id"],
                   "label_rules": u["label_rules"],
                   "rooms": [{"type": r["type"], "subtype": r["subtype"], "polygon": r["polygon"]}
                             for r in u["rooms"]]} for u in units],
        "corridors": corridors,
        "cores": [{"type": c["type"], "polygon": c["polygon"]} for c in cores],
        "other_public": other_public,
        "doors": doors,
        "dropped": dict(dropped),
        "built_net_to_gross": round(unit_net / plate, 4),
        "built_net_area": [q["_net_built"] for q in programme],
    }
    # Eligibility uses the grader's entrance rule (check 7): every entrance door touching a unit
    # counts, so a built unit with other than one entrance door is refused here, not graded.
    emap, _ = G.entrance_map(G.check_parse(json.dumps(G.answer_to_output(answer, "given")), inst)[0])
    bad = {i: len(ds) for i, ds in emap.items() if len(ds) != 1}
    if bad:
        raise ValueError(f"units with other than one entrance door {bad}")
    return inst, answer


def floor_files(fid, inst, ans, instances="instances", answers="answers"):
    """The committed files of one floor, {relative path: bytes}: the hidden answer and the
    instance. The one serialisation of an instance (json.dumps defaults, UTF-8, no trailing
    newline), shared by main() and instances/build_set.py."""
    return {f"{answers}/{fid}.json": json.dumps(ans).encode("utf-8"),
            f"{instances}/{fid}_{inst['condition']}.json": json.dumps(inst).encode("utf-8")}


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True,
                    help="folder for instances/, answers/ and prompts/ (never v1 itself: the "
                         "committed sets there are records of earlier runs)")
    ap.add_argument("floors", type=int, nargs="*")
    a = ap.parse_args()
    floors = a.floors or DEFAULT_FLOORS
    data, _ = ep.load(limit_floors=set(floors))
    R = load_run()
    for d in ("instances", "answers", "prompts"):
        (a.out / d).mkdir(parents=True, exist_ok=True)
    for fid in floors:
        try:
            inst, ans = build(fid, data[fid])
        except ValueError as e:
            print(f"{fid}: skipped, {e}")
            continue
        for name, data_bytes in floor_files(fid, inst, ans).items():
            (a.out / name).write_bytes(data_bytes)
        sizes = []
        for c, cell in PROMPT_CELLS.items():
            prompt = R.render(inst, cell)
            (a.out / "prompts" / f"{fid}_{inst['condition']}_{c}.md").write_text(prompt, encoding="utf-8")
            sizes.append(f"{c} {len(prompt)}")
        print(f"{fid}: units {inst['units']}, plate {inst['plate_area']} m2, cores {len(inst['cores'])}, "
              f"programme {[(q['rooms'], q['net_area']) for q in inst['programme']]}, "
              f"prompts {', '.join(sizes)} chars")


if __name__ == "__main__":
    main()
