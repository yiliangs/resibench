from geom import *
from design import W, L, D
import json

def rnd(g):
    def fix(c):
        return [round(c[0],2), round(c[1],2)]
    if isinstance(g, Polygon):
        return g
    return g

out = {'facade': FACADE, 'walls': [], 'labels': [], 'doors': []}
for wl in W:
    pts = [list(to_orig(Point(p)).coords)[0] for p in wl['path']]
    out['walls'].append({'path': [[round(x,2),round(y,2)] for x,y in pts], 'thickness': wl['thickness']})
for l in L:
    x,y = list(to_orig(Point(l['at'])).coords)[0]
    d = {'at': [round(x,2),round(y,2)], 'type': l['type']}
    if l.get('unit') is not None: d['unit'] = l['unit']
    out['labels'].append(d)
for d in D:
    x,y = list(to_orig(Point(d['at'])).coords)[0]
    out['doors'].append({'at': [round(x,2),round(y,2)], 'width': d['width'], 'kind': d['kind']})

json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print('written', len(out['walls']), 'walls', len(out['labels']), 'labels', len(out['doors']), 'doors')

# ---- round trip check ----
back = json.load(open('/home/agent/work/layout.json'))
W2 = [{'path': [list(to_rot(Point(p)).coords)[0] for p in wl['path']], 'thickness': wl['thickness']} for wl in back['walls']]
L2 = []
for l in back['labels']:
    x,y = list(to_rot(Point(l['at'])).coords)[0]
    L2.append({'at':[x,y], 'type':l['type'], 'unit':l.get('unit')})
polys, solid = spaces(W2)
print('roundtrip spaces', len(polys))
tot={}
unmatched=0
for p in polys:
    hits=[l for l in L2 if p.contains(Point(l['at']))]
    if len(hits)!=1:
        unmatched+=1
        print('  PROBLEM', len(hits), round(p.area,3), [round(v,2) for v in p.bounds])
        continue
    u=hits[0]['unit']
    tot[u]=tot.get(u,0)+p.area
print('roundtrip net areas', {k:round(v,2) for k,v in tot.items()}, 'unmatched', unmatched)
