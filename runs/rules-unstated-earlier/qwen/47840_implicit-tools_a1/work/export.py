import json
from build import P, make_walls, make_labels, make_doors, FACADE, build
from geom import to_xy

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

W = make_walls(P); L = make_labels(P); D = make_doors(P)
walls = [{'path': [r2(to_xy(p)) for p in pts], 'thickness': t} for pts, t in W]
labels = []
for p, t, u in L:
    lab = {'at': r2(to_xy(p)), 'type': t}
    if u is not None:
        lab['unit'] = u
    labels.append(lab)
doors = [{'at': r2(to_xy(p)), 'width': w, 'kind': k} for p, w, k, d in D]
out = {'facade': FACADE, 'walls': walls, 'labels': labels, 'doors': doors}
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f)
print('wrote layout.json:', len(walls), 'walls,', len(labels), 'labels,', len(doors), 'doors')

# verify in xy frame with rounded coordinates
W2 = [(w['path'], w['thickness']) for w in walls]
L2 = [(l['at'], l['type'], l.get('unit')) for l in labels]
# door directions: recompute from uv directions transformed
import math
from geom import ct, st
D2 = []
for (p, w, k, d), dd in zip(D, doors):
    dx, dy = d
    rx = dx * ct - dy * st
    ry = dx * st + dy * ct
    D2.append((dd['at'], w, k, (rx, ry)))
assigned, areas, adj, labs, regs, ok = build(W2, L2, D2, FACADE, 'xy', True)
targets = {0: 76, 1: 78, 2: 73, 3: 41}
for u in targets:
    dev = areas.get(u, 0) - targets[u]
    print(f'unit {u}: net {areas.get(u,0):.2f} target {targets[u]} dev {dev:+.2f} ({dev/targets[u]*100:+.1f}%)')
print('connectivity ok:', ok)
