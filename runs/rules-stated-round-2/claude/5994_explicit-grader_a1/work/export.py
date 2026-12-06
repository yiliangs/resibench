exec(open('build.py').read())
import json
out={'facade':F,'walls':[],'labels':[],'doors':[]}
for p,t in WL:
    for seg in clipwall(p,F):
        out['walls'].append({'path':[pg(q) for q in seg],'thickness':t})
for lb in LB:
    d={'at':pg(lb['at']),'type':lb['type']}
    if lb['unit'] is not None: d['unit']=lb['unit']
    out['labels'].append(d)
for d in DR:
    out['doors'].append({'at':pg(d['at']),'width':d['width'],'kind':d['kind']})
json.dump(out,open('layout.json','w'))
print(len(out['walls']),len(out['labels']),len(out['doors']))
