import json
import build as B

out = {
    "facade": B.FAC,
    "walls": [{"path": [B.xy(p) for p in path], "thickness": t} for path, t in B.WALLS_UV],
    "labels": [],
    "doors": [{"at": B.xy(p), "width": w, "kind": k} for p, w, k, ax in B.DOORS_UV],
}
for p, t, u in B.LABELS_UV:
    d = {"at": B.xy(p), "type": t}
    if u is not None:
        d["unit"] = u
    out["labels"].append(d)
out["labels"] = [l for l in out["labels"] if l["type"] != "unused"]
json.dump(out, open('layout.json', 'w'), indent=1)
print('walls', len(out['walls']), 'labels', len(out['labels']), 'doors', len(out['doors']))
