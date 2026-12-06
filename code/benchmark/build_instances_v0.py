"""Build the frontier-trial instances, hidden answers and filled prompts.

  python -E -P benchmark/build_instances_v0.py [floor_id ...]

Run from the repository root. Reads MSD v2 through benchmark/egress/egress_probe.py
(imported, not modified). Writes, per floor:
  records/frontier-v0/instances/<floor_id>.json   what the model sees
  records/frontier-v0/answers/<floor_id>.json     the built geometry (hidden)
  records/frontier-v0/prompts/<floor_id>.md       prompt_template.md with the instance inlined
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "egress"))
import egress_probe as ep  # noqa: E402

DEFAULT_FLOORS = [23763, 42966, 23055, 15314, 452]

# entity_subtype of a RESIDENTIAL area row -> trial vocabulary (None: dropped)
VOCAB = {
    "BEDROOM": "bedroom", "ROOM": "bedroom",
    "LIVING_ROOM": "living", "LIVING_DINING": "living",
    "KITCHEN": "kitchen", "KITCHEN_DINING": "kitchen",
    "DINING": "dining",
    "BATHROOM": "bathroom",
    "CORRIDOR": "corridor", "CORRIDORS_AND_HALLS": "corridor",
    "STOREROOM": "storeroom",
    "BALCONY": "balcony", "TERRACE": "balcony",
    "VOID": None, "SHAFT": None, "COLUMN": None,
}
CORE_TYPES = {"STAIRCASE": "staircase", "ELEVATOR": "elevator", "SHAFT": "shaft"}
CLOSE = 0.25  # m, morphological closing of the outline
ORDER = ["living", "kitchen", "dining", "bedroom", "bathroom", "corridor", "storeroom", "balcony"]


def ring(coords, dx, dy):
    pts = [[round(x - dx, 2), round(y - dy, 2)] for x, y in coords]
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    return pts


def poly_json(g, dx, dy):
    """A ring, or {"exterior", "holes"} when the polygon has holes. g is already snapped."""
    ext = ring(g.exterior.coords, 0, 0)
    if len(g.interiors) == 0:
        return ext
    return {"exterior": ext, "holes": [ring(h.coords, 0, 0) for h in g.interiors]}


def snap(g, dx, dy):
    """Translate to the instance frame and snap to the 0.01 m grid (valid output);
    simplify(0) then drops collinear vertices."""
    import shapely
    from shapely import affinity
    if g is None or g.is_empty:
        return []
    q = shapely.set_precision(affinity.translate(g, -dx, -dy), 0.01)
    q = q.simplify(0)
    return [r for r in parts(q) if r.area > 0]


def parts(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for q in getattr(g, "geoms", []) if q.geom_type == "Polygon" and q.area > 0]


def main_part(ps):
    """The largest part of a snapped outline (snap(out, dx, dy)), not the first: on floors 2416,
    9046 and 13720 of the corpus the snap leaves a sliver first (0.02 to 0.06 m2), and every room
    then reads no facade (practice-candidates-2026-11-06, "Outline sliver"). A largest part that
    self-touches after the snap (floor 3039) is repaired by buffer(0) and its largest part kept."""
    q = max(ps, key=lambda q: q.area)
    if not q.is_valid:
        q = max(parts(q.buffer(0)), key=lambda x: x.area)
    return q


def outline_of(p):
    import shapely
    from shapely.geometry import Polygon
    u = shapely.union_all(p["areas"] + p["seps"])
    # closing by CLOSE joins balconies that sit off the facade by a thin gap
    # (unioned with the input, since a mitre closing can clip acute corners)
    u = shapely.union_all([u, u.buffer(CLOSE, join_style="mitre").buffer(-CLOSE, join_style="mitre")])
    filled = shapely.union_all([Polygon(q.exterior) for q in parts(u)])
    ps = parts(filled)
    big = [q for q in ps if q.area >= 0.5]
    if len(big) != 1:
        raise ValueError(f"outline has {len(ps)} parts, areas "
                         f"{sorted(round(q.area, 2) for q in ps)}")
    return big[0]


def build(fid, rows):
    import shapely
    p = ep.parse_floor(rows)
    out = outline_of(p)
    dx, dy = out.bounds[0], out.bounds[1]
    out_s = main_part(snap(out, dx, dy))

    cores, corridors, other_public = [], [], []
    for st, rt, g in p["public"]:
        for q in snap(g, dx, dy):
            if st in CORE_TYPES:
                cores.append({"type": CORE_TYPES[st], "polygon": poly_json(q, dx, dy)})
            elif st in ep.CORRIDOR_SUBTYPES:
                corridors.append(poly_json(q, dx, dy))
            else:
                other_public.append({"subtype": st, "polygon": poly_json(q, dx, dy)})

    # residential rows, re-read so that VOID/SHAFT/COLUMN subtypes are visible
    uids = sorted(p["rooms"].keys())
    index = {u: i for i, u in enumerate(uids)}
    units = []
    dropped = Counter()
    unknown = Counter()
    for u in uids:
        rooms = []
        for st, rt, g in p["rooms"][u]:
            if st not in VOCAB:
                unknown[st] += 1
                continue
            t = VOCAB[st]
            if t is None:
                dropped[st] += 1
                continue
            for q in snap(g, dx, dy):
                rooms.append({"type": t, "subtype": st, "polygon": poly_json(q, dx, dy)})
        units.append({"unit_index": index[u], "unit_id": u, "rooms": rooms})
    if unknown:
        raise ValueError(f"unmapped residential subtypes {dict(unknown)}")

    doors = []
    for kind, gs in (("entrance", p["edoors"]), ("room", p["doors"])):
        for g in gs:
            for q in snap(g, dx, dy):
                doors.append({"kind": kind, "polygon": poly_json(q, dx, dy)})

    programme = []
    for un in units:
        c = Counter(r["type"] for r in un["rooms"])
        programme.append({"unit_index": un["unit_index"],
                          "rooms": [{"type": t, "count": c[t]} for t in ORDER if c[t]]})

    instance = {
        "floor_id": fid,
        "units": len(units),
        "outline": ring(out_s.exterior.coords, 0, 0),
        "cores": cores,
        "programme": programme,
    }
    seps = [poly_json(q, dx, dy) for g in p["seps"] for q in snap(g, dx, dy)]
    answer = {
        "floor_id": fid,
        "offset": [dx, dy],
        "units": units,
        "corridors": corridors,
        "other_public": other_public,
        "doors": doors,
        "separators": seps,
        "dropped": dict(dropped),
    }
    return instance, answer


def main():
    floors = [int(a) for a in sys.argv[1:]] or DEFAULT_FLOORS
    data, _ = ep.load(limit_floors=set(floors))
    template = (HERE / "prompt_template.md").read_text(encoding="utf-8")
    for d in ("instances", "answers", "prompts"):
        (HERE / d).mkdir(exist_ok=True)
    for fid in floors:
        try:
            inst, ans = build(fid, data[fid])
        except ValueError as e:
            print(f"{fid}: skipped, {e}")
            continue
        (HERE / "instances" / f"{fid}.json").write_text(json.dumps(inst), encoding="utf-8")
        (HERE / "answers" / f"{fid}.json").write_text(json.dumps(ans), encoding="utf-8")
        prompt = template.replace("{{INSTANCE_JSON}}", json.dumps(inst))
        (HERE / "prompts" / f"{fid}.md").write_text(prompt, encoding="utf-8")
        print(f"{fid}: units {inst['units']}, cores {Counter(c['type'] for c in inst['cores'])}, "
              f"corridors {len(ans['corridors'])}, other public {[o['subtype'] for o in ans['other_public']]}, "
              f"outline vertices {len(inst['outline'])}, dropped {ans['dropped']}, "
              f"prompt {len(prompt)} chars")


if __name__ == "__main__":
    main()
