import json
from geom import irot
import design as d

def r2(p):
    x,y = irot(p)
    return [round(x,2), round(y,2)]

out = {'facade': d.FACADE, 'walls': [], 'labels': [], 'doors': []}
for path, th in d.walls:
    out['walls'].append({'path': [r2(p) for p in path], 'thickness': th})
for lb in d.labels:
    e = {'at': r2(lb['at']), 'type': lb['type']}
    if 'unit' in lb: e['unit'] = lb['unit']
    out['labels'].append(e)
for dr in d.doors:
    out['doors'].append({'at': r2(dr['at']), 'width': dr['width'], 'kind': dr['kind']})
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
