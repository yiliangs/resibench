import json
from geo import toG
lay=json.load(open('local.json'))
r=lambda p:[round(v,2) for v in toG(p)]
g={"facade":lay['facade'],
   "walls":[{"path":[r(p) for p in w['path']],"thickness":w['thickness']} for w in lay['walls']],
   "labels":[dict(l,at=r(l['at'])) for l in lay['labels']],
   "doors":[dict(d,at=r(d['at'])) for d in lay['doors']]}
json.dump(g,open('layout.json','w'))
