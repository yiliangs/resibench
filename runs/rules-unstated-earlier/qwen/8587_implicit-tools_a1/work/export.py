import json
import build as b
from geom import to_xy

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

out = {"facade": b.FAC, "walls": [], "labels": [], "doors": []}
for path, t in b.walls:
    out["walls"].append({"path": [r2(to_xy(p)) for p in path], "thickness": round(t, 2)})
for at, typ, unit in b.labels:
    lab = {"at": r2(to_xy(at)), "type": typ}
    if unit is not None:
        lab["unit"] = unit
    out["labels"].append(lab)
for at, w, kind, d in b.doors:
    out["doors"].append({"at": r2(to_xy(at)), "width": round(w, 2), "kind": kind})

with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f)
print('wrote layout.json', len(out['walls']), 'walls', len(out['labels']), 'labels', len(out['doors']), 'doors')
