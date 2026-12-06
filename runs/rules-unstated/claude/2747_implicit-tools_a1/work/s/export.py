import json
from layout import *
def g(p): x,y=G(p); return [round(x,2),round(y,2)]
walls=[]
for x in W[len(CORES):]:
    walls.append({'path':[g(p) for p in x['path']],'thickness':x['thickness']})
core_walls=[]
for c in d['cores']:
    th={'staircase':0.25,'elevator':0.25,'shaft':0.1}[c['type']]
    P=Polygon(c['polygon'])
    b=P.buffer(th/2-0.01,join_style=2,mitre_limit=5)
    pts=[[round(a,2),round(b_,2)] for a,b_ in b.exterior.coords]
    core_walls.append({'path':pts,'thickness':th})
out={'facade':F,'walls':core_walls+walls,
     'labels':[dict(l,at=g(l['at'])) for l in LB],
     'doors':[dict(dd,at=g(dd['at'])) for dd in DR]}
json.dump(out,open('/home/agent/work/layout.json','w'),separators=(',',':'))
print(len(out['walls']),len(out['labels']),len(out['doors']))
