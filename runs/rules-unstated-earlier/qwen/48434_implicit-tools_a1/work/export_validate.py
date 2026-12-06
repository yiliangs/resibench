import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import layout_design as LD
from builder import to_xy

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

out = {'facade': LD.FAC, 'walls': [], 'labels': [], 'doors': []}
for w in LD.walls:
    path = [r2(to_xy(p)) for p in w['path']]
    # keep closed rings closed
    if w['path'][0] == w['path'][-1]:
        path[-1] = path[0]
    out['walls'].append({'path': path, 'thickness': w['thickness']})
for lb in LD.labels:
    d = {'at': r2(to_xy(lb['at'])), 'type': lb['type']}
    if 'unit' in lb: d['unit'] = lb['unit']
    out['labels'].append(d)
for d in LD.doors:
    out['doors'].append({'at': r2(to_xy(d['at'])), 'width': d['width'], 'kind': d['kind']})

json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')

# ---- validate in xy frame against original geometry ----
FAC = out['facade']
outline = Polygon(data['outline'])
cores = [(c['type'], Polygon(c['polygon']) if isinstance(c['polygon'], list) else Polygon(c['polygon']['exterior'], c['polygon']['holes'])) for c in data['cores']]
core_u = unary_union([p for _, p in cores])

def wall_poly(path, t):
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

bands = [wall_poly(w['path'], w['thickness']) for w in out['walls'] if w['thickness'] > 0]
band_u = unary_union(bands)
inner = outline.buffer(-FAC).difference(core_u).difference(band_u)
spaces = list(inner.geoms) if isinstance(inner, MultiPolygon) else [inner]
spaces = [s for s in spaces if s.area > 1e-9]
assigned = {}; probs = []
for lb in out['labels']:
    pt = Point(lb['at'])
    hits = [i for i, s in enumerate(spaces) if s.covers(pt)]
    if len(hits) != 1: probs.append(('label', lb, len(hits)))
    else:
        i = hits[0]
        if i in assigned: probs.append(('dup', lb))
        assigned[i] = lb
unl = [(i, round(s.area,3), tuple(round(c,2) for c in s.representative_point().coords[0])) for i,s in enumerate(spaces) if i not in assigned]
ua = {}
for i, lb in assigned.items():
    if 'unit' in lb: ua[lb['unit']] = ua.get(lb['unit'],0)+spaces[i].area
print('XY spaces:', len(spaces), 'labeled:', len(assigned))
print('XY unit nets:', {k: round(v,2) for k,v in sorted(ua.items())})
print('XY public:', round(sum(spaces[i].area for i,lb in assigned.items() if 'unit' not in lb),2))
if unl: print('XY UNLABELED:', unl)
if probs: print('XY LABEL PROBS:', probs)

# doors
adj = {i:set() for i in range(len(spaces))}
dmsgs = []
for d in out['doors']:
    pt = Point(d['at'])
    cand = [w for w in out['walls'] if LineString(w['path']).distance(pt) < 0.03]
    if not cand: dmsgs.append(('not-on-wall', d)); continue
    w = cand[0]; ls = LineString(w['path']); s = ls.project(pt)
    p1 = ls.interpolate(max(0,s-0.05)); p2 = ls.interpolate(min(ls.length,s+0.05))
    dx,dy = p2.x-p1.x, p2.y-p1.y; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
    t = max(w['thickness'],0.02)+0.08; hw=d['width']/2; cx,cy=pt.x,pt.y
    rect = Polygon([(cx-dx*hw-dy*t/2, cy-dy*hw+dx*t/2),(cx+dx*hw-dy*t/2, cy+dy*hw+dx*t/2),
                    (cx+dx*hw+dy*t/2, cy+dy*hw-dx*t/2),(cx-dx*hw+dy*t/2, cy-dy*hw-dx*t/2)])
    touch = [i for i,sp in enumerate(spaces) if sp.intersection(rect).area>0.005]
    ct = [ty for ty,cp in cores if cp.intersection(rect).area>0.005]
    if len(touch)+len(ct)<2: dmsgs.append(('connects<2', d, touch, ct))
    for i in touch:
        for j in touch:
            if i!=j: adj[i].add(j)
    if d['kind']=='entrance':
        ok=False
        for i in touch:
            lb=assigned.get(i)
            if lb and 'unit' in lb:
                if ct: ok=True
                for j in touch:
                    lb2=assigned.get(j)
                    if lb2 and 'unit' not in lb2: ok=True
        if not ok: dmsgs.append(('entrance-bad', d, touch, ct))
if dmsgs:
    print('XY DOOR PROBS:')
    for m in dmsgs: print('  ', m)
# connectivity
units = set(lb['unit'] for lb in assigned.values() if 'unit' in lb)
pub = [i for i,lb in assigned.items() if 'unit' not in lb]
cmsgs=[]
for u in units:
    idxs=[i for i,lb in assigned.items() if lb.get('unit')==u]
    seeds=[i for i in idxs if any(j in pub for j in adj[i])]
    seen=set(seeds); stack=list(seeds)
    while stack:
        i=stack.pop()
        for j in adj[i]:
            if j in idxs and j not in seen: seen.add(j); stack.append(j)
    miss=[assigned[i] for i in idxs if i not in seen]
    if miss: cmsgs.append(('unreachable', u, miss))
if cmsgs:
    print('XY CONNECTIVITY:', cmsgs)
# room count check
from collections import Counter
for u in sorted(units):
    types=Counter(lb['type'] for lb in assigned.values() if lb.get('unit')==u)
    print('unit', u, dict(types))
print('DONE' if not (unl or probs or dmsgs or cmsgs) else 'ISSUES REMAIN')
