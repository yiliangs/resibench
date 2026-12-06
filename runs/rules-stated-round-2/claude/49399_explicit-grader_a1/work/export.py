import json
from base import toW
from layout import *
out={'facade':F,
 'walls':[{'path':[list(toW(p)) for p in w['path']],'thickness':w['thickness']} for w in walls],
 'labels':[dict(l,at=list(toW(l['at']))) for l in labels],
 'doors':[dict(d,at=list(toW(d['at']))) for d in doors]}
open('layout.json','w').write(json.dumps(out))
print(len(walls),len(labels),len(doors))
