import json
from core import to_orig
from plan import walls, FACADE, L, DOORS

out = {"facade": FACADE, "walls": [], "labels": [], "doors": []}
for w in walls:
    out["walls"].append({"path": [to_orig(p) for p in w.path], "thickness": round(w.t, 2)})
for lb in L:
    d = {"at": to_orig(lb['at_rot']), "type": lb['type']}
    if lb.get('unit') is not None:
        d["unit"] = lb['unit']
    out["labels"].append(d)
for (p, wid, kind) in DOORS:
    out["doors"].append({"at": to_orig(p), "width": round(wid, 2), "kind": kind})

with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f, separators=(',', ':'))
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')
