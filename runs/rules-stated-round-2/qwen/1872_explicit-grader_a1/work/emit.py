import json
import design as d
from framework import tg

out={'facade':0.3,'walls':[],'labels':[],'doors':[]}
for path,th in d.walls:
    out['walls'].append({'path':[tg(p) for p in path],'thickness':round(th,2)})
for lab in d.labels:
    o={'at':tg(lab['at']),'type':lab['type']}
    if 'unit' in lab: o['unit']=lab['unit']
    out['labels'].append(o)
for dr in d.doors:
    out['doors'].append({'at':tg(dr['at']),'width':dr['width'],'kind':dr['kind']})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
