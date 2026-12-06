import json, math
from common import to_xy
import build as B

def r2(p):
    x, y = to_xy(p)
    return [round(x, 2), round(y, 2)]

_, clipped = B.build()
walls = []
for cp, t in clipped:
    walls.append({"path": [r2(p) for p in cp], "thickness": round(t, 2)})
labels = []
for (u, v, ty, un) in B.LABELS:
    d = {"at": r2((u, v)), "type": ty}
    if un is not None: d["unit"] = un
    labels.append(d)
doors = [{"at": r2((u, v)), "width": round(w, 2), "kind": k} for (u, v, w, k) in B.DOORS]
out = {"facade": 0.3, "walls": walls, "labels": labels, "doors": doors}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
