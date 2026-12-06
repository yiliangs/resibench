import json,math
exec(open('geo.py').read())
L=json.load(open('rot.json'))
r=lambda p:[round(v,2) for v in rot(p,A)]
out={"facade":L['facade'],
 "walls":[{"path":[r(p) for p in w['path']],"thickness":w['thickness']} for w in L['walls']],
 "labels":[dict(l,at=r(l['at'])) for l in L['labels']],
 "doors":[dict(d,at=r(d['at'])) for d in L['doors']]}
open('layout.json','w').write(json.dumps(out))
