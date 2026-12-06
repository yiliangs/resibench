import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA, outline, to_world
from model import build, check_connectivity, wall_band
from design import layout, P, Od, cores_d

W, L, D = layout(P)

def conv(pts):
    loc = np.array([[u, -v] for u, v in pts])
    w = to_world(loc)
    return [[round(float(x), 2), round(float(y), 2)] for x, y in w]

out = {'facade': 0.3, 'walls': [], 'labels': [], 'doors': []}
for w in W:
    out['walls'].append({'path': conv(w['path']), 'thickness': w['thickness']})
for l in L:
    d = {'at': conv([l['at']])[0], 'type': l['type']}
    if 'unit' in l: d['unit'] = l['unit']
    out['labels'].append(d)
for d in D:
    out['doors'].append({'at': conv([d['at']])[0], 'width': d['width'], 'kind': d['kind']})

with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f)

# ---- re-validate the exported (rounded, world-frame) file ----
exp = json.load(open('/home/agent/work/layout.json'))
rep = build(exp['walls'], exp['labels'], exp['doors'], verbose=False)
probs = check_connectivity(rep)
print('world-frame problems:', probs if probs else 'none')
for u in sorted(rep['unit_areas']):
    a = rep['unit_areas'][u]; t = DATA['programme'][u]['net_area']
    print(f'unit {u}: net {a:.2f} target {t} dev {100*(a-t)/t:+.2f}%')
unlab = [j for j in range(len(rep['comps'])) if j not in rep['comp_labels']]
print('unlabeled area:', round(sum(rep['comps'][j].area for j in unlab), 3))

# room counts
from collections import Counter
for u in range(DATA['units']):
    c = Counter(l['type'] for l in exp['labels'] if l.get('unit') == u)
    rooms = c['living'] + c['bedroom'] + 0.5 * c['kitchen']
    print(f'unit {u} rooms {rooms} target {DATA["programme"][u]["rooms"]}', dict(c))

# door fit: opening must not overlap other walls, must bridge exactly 2 spaces (or core)
bands = [wall_band(w['path'], w['thickness']) for w in exp['walls'] if w['thickness'] > 0]
for i, d in enumerate(exp['doors']):
    p = np.array(d['at'])
    own = None
    for w in exp['walls']:
        if LineString(w['path']).distance(Point(p)) < 0.06:
            own = w; break
    ls = LineString(own['path'])
    proj = ls.project(Point(p))
    pa = np.array(ls.interpolate(max(0, proj - 0.05)).coords[0])
    pb = np.array(ls.interpolate(min(ls.length, proj + 0.05)).coords[0])
    dv = pb - pa; dv /= np.linalg.norm(dv)
    nv = np.array([-dv[1], dv[0]])
    t = max(own['thickness'], 0.02) + 0.04
    hw = d['width'] / 2
    rect = Polygon([p - dv*hw - nv*t/2, p + dv*hw - nv*t/2, p + dv*hw + nv*t/2, p - dv*hw + nv*t/2])
    others = unary_union([b for w, b in zip([w for w in exp['walls'] if w['thickness'] > 0], bands) if w is not own])
    ov = rect.intersection(others).area
    if ov > 0.005:
        print(f'DOOR {i} {d} overlaps other walls {ov:.3f}')
    # distance to wall ends
    ends = [np.array(own['path'][0]), np.array(own['path'][-1])]
    for e in ends:
        if np.linalg.norm(e - p) < hw + 0.03:
            print(f'DOOR {i} {d} too close to wall end')

# label clearance
for l in exp['labels']:
    p = Point(l['at'])
    for w in exp['walls']:
        b = wall_band(w['path'], w['thickness'])
        if b is not None and b.distance(p) < 0.03:
            print('LABEL too close to wall:', l)
    if rep['facade_band'].distance(p) < 0.03:
        print('LABEL too close to facade:', l)

# min room areas
for j, ls in rep['comp_labels'].items():
    for l in ls:
        a = rep['comps'][j].area
        if l['type'] == 'bedroom' and a < 9.5: print('SMALL bedroom', l, round(a,2))
        if l['type'] == 'living' and a < 14: print('SMALL living', l, round(a,2))
        if l['type'] == 'bathroom' and a < 3.0: print('SMALL bathroom', l, round(a,2))
print('export done')
