import json, build as B
def r(v): return round(v+0.0, 2)
obj = {
  "facade": B.FACADE,
  "walls": [{"path": [[r(x), r(y)] for x, y in p], "thickness": t} for p, t in B.WALLS],
  "labels": [({"at": [r(x), r(y)], "type": ty, "unit": u} if u is not None
              else {"at": [r(x), r(y)], "type": ty}) for x, y, ty, u in B.LABELS],
  "doors": [{"at": [r(x), r(y)], "width": w, "kind": k} for x, y, w, k in B.DOORS],
}
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(obj, f)
print('walls', len(obj['walls']), 'labels', len(obj['labels']), 'doors', len(obj['doors']))
