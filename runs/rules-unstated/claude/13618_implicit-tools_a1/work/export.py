import os, json
from design import *
def tw(p): x,y=to_world(p); return [round(x,2),round(y,2)]
out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for path,t in walls: out['walls'].append({"path":[tw(p) for p in path],"thickness":t})
for l in labels: d=dict(l); d['at']=tw(l['at']); out['labels'].append(d)
for d in doors: e=dict(d); e['at']=tw(d['at']); out['doors'].append(e)
json.dump(out,open('layout.json','w'))
print(len(out['walls']),len(out['labels']),len(out['doors']))
