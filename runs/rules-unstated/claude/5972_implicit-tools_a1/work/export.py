import json
exec(open('all.py').read())
def g(p): x,y=toG(p); return [round(x,2),round(y,2)]
cw=[]
for w in walls:
    for p in clipwall(w['path']): cw.append({'path':[g(q) for q in p],'thickness':w['thickness']})
out={'facade':F,'walls':cw,
 'labels':[dict(l,at=g(l['at'])) for l in labels],
 'doors':[dict(dd,at=g(dd['at'])) for dd in doors]}
open('layout.json','w').write(json.dumps(out))
