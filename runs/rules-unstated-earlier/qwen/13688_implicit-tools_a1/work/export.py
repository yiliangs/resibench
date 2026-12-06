import json
from shapely.geometry import Point
from build import P, plan, faces_of, OUT, INNER
from geo import to_global

walls, labels, doors = plan(P)
closed, free, solid = faces_of(walls, doors, False)

def g(p):
    q = to_global(p)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

out = {"facade": 0.3, "walls": [], "labels": [], "doors": []}
for pts, t in walls:
    out["walls"].append({"path": [g(p) for p in pts], "thickness": t})

for (u, v, ty, unit) in labels:
    f = [f for f in closed if f.covers(Point(u, v))][0]
    rp = f.representative_point()
    cand = [(rp.x, rp.y), (u, v)]
    chosen = None
    for c in cand:
        gg = g(c)
        # verify rounded global point maps back inside the same face
        from geo import to_local
        back = to_local(gg)
        if f.covers(Point(back)):
            chosen = gg
            break
    assert chosen is not None, (u, v, ty)
    lab = {"at": chosen, "type": ty}
    if unit is not None:
        lab["unit"] = unit
    out["labels"].append(lab)

for (u, v, w, kind, d) in doors:
    out["doors"].append({"at": g((u, v)), "width": w, "kind": kind})

with open("/home/agent/work/layout.json", "w") as fh:
    json.dump(out, fh, separators=(",", ":"))
print("walls", len(out["walls"]), "labels", len(out["labels"]), "doors", len(out["doors"]))
