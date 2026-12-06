import json, build
from shapely.geometry import Point

def r2(v): return round(float(v)+0.0, 2)

out = {
  "facade": 0.45,
  "walls": [{"path": [[r2(x),r2(y)] for x,y in w["path"]], "thickness": r2(w["thickness"])} for w in build.walls],
  "labels": [{"at": [r2(L["at"][0]),r2(L["at"][1])], "type": L["type"], **({"unit": L["unit"]} if "unit" in L else {})} for L in build.labels],
  "doors": [{"at": [r2(d["at"][0]),r2(d["at"][1])], "width": r2(d["width"]), "kind": d["kind"]} for d in build.doors],
}
with open('/home/agent/work/layout.json','w') as f:
    json.dump(out, f)
print('written', len(out['walls']),'walls', len(out['labels']),'labels', len(out['doors']),'doors')

# validate: one label per face, no face unlabeled except tiny slivers
inner,wu,cu,faces = build.build()
from collections import Counter
cnt = Counter()
for L in build.labels:
    for i,f in enumerate(faces):
        if f.contains(Point(L['at'])):
            cnt[i]+=1; break
dup = [i for i,c in cnt.items() if c>1]
print('faces with >1 label:', dup)
unlab = [round(f.area,3) for i,f in enumerate(faces) if i not in cnt]
print('unlabeled face areas:', unlab)
# max thickness
print('max wall thickness', max(w['thickness'] for w in out['walls']), 'facade', out['facade'])
