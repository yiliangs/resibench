import json
from chk import *
lay=json.load(open('local.json'))
g={"facade":lay['facade'],
   "walls":[{"path":[G(p) for p in w['path']],"thickness":w['thickness']} for w in lay['walls']],
   "labels":[dict(l,at=G(l['at'])) for l in lay['labels']],
   "doors":[dict(d_,at=G(d_['at'])) for d_ in lay['doors']]}
json.dump(g,open('layout.json','w'))
analyse(json.load(open('layout.json')),local=False)
