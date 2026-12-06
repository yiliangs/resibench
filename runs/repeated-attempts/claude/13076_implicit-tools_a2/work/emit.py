import json
from design import *
from geo import tw
def toW(p): return list(tw((p[0]-16.75,p[1])))
outj={"facade":f,
 "walls":[{"path":[toW(p) for p in w['path']],"thickness":w['thickness']} for w in walls],
 "labels":[dict(l,at=toW(l['at'])) for l in labels],
 "doors":[dict(dd,at=toW(dd['at'])) for dd in doors]}
open('layout.json','w').write(json.dumps(outj))
