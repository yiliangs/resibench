import json
from geom import to_xy
import build as B

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

out = {"facade": B.FAC, "walls": [], "labels": [], "doors": []}
for pts, t in B.W:
    out["walls"].append({"path": [r2(to_xy(p)) for p in pts], "thickness": round(t, 2)})
for (p, ty, un) in B.L:
    d = {"at": r2(to_xy(p)), "type": ty}
    if un is not None: d["unit"] = un
    out["labels"].append(d)
for (p, w, k) in B.D:
    out["doors"].append({"at": r2(to_xy(p)), "width": round(w, 2), "kind": k})

json.dump(out, open('/home/agent/work/layout.json', 'w'), separators=(',', ':'))
print('wrote layout.json', len(out['walls']), 'walls', len(out['labels']), 'labels', len(out['doors']), 'doors')
