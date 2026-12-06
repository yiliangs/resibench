import json, math
import design
from engine import to_orig, to_rot, simulate

ANG = 40.0
def inv(pt):
    a = math.radians(ANG); c, s = math.cos(a), math.sin(a)
    x, y = pt
    return [round(x*c - y*s, 2), round(x*s + y*c, 2)]

out = {'facade': 0.3, 'walls': [], 'labels': [], 'doors': []}
for w in design.walls:
    out['walls'].append({'path': [inv(p) for p in w['path']], 'thickness': w['thickness']})
for lab in design.labels:
    d = {'at': inv(lab['at']), 'type': lab['type']}
    if 'unit' in lab: d['unit'] = lab['unit']
    out['labels'].append(d)
for dr in design.doors:
    out['doors'].append({'at': inv(dr['at']), 'width': dr['width'], 'kind': dr['kind']})

with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f, separators=(',', ':'))
print('wrote layout.json: walls=%d labels=%d doors=%d' % (len(out['walls']), len(out['labels']), len(out['doors'])))

# ---- verify exported file in original coords by rotating back ----
rw = [{'path': to_rot(w['path']), 'thickness': w['thickness']} for w in out['walls']]
rl = []
for lab in out['labels']:
    d = {'at': to_rot([lab['at']])[0], 'type': lab['type']}
    if 'unit' in lab: d['unit'] = lab['unit']
    rl.append(d)
rd = [{'at': to_rot([d['at']])[0], 'width': d['width'], 'kind': d['kind']} for d in out['doors']]
print('=== VERIFY EXPORTED (rotated back) ===')
simulate(rw, rl, rd, 0.3, verbose=True)
