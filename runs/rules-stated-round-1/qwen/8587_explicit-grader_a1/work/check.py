import json, math
import build as b
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union

comps, facade, wu, drects = b.convert()
net, areas, comps2, unlabeled, cover = b.report(verbose=False)

# --- rule 17 alignment ---
theta_deg = math.degrees(b.theta) % 180
def aligned(ang):
    d = (ang - theta_deg) % 90
    return min(d, 90-d) <= 2.0
tot = 0.0; ok = 0.0
for at, t, u in b.labels:
    if u is None: continue
    p = Point(b.xy(*at))
    hit = [c for c in comps if c.contains(p)]
    if not hit: continue
    g = hit[0]
    rings = [g.exterior] + list(g.interiors)
    for r in rings:
        cs = list(r.coords)
        for i in range(len(cs)-1):
            a, bb = cs[i], cs[i+1]
            L = math.hypot(bb[0]-a[0], bb[1]-a[1])
            if L <= 0.5: continue
            ang = math.degrees(math.atan2(bb[1]-a[1], bb[0]-a[0])) % 180
            tot += L
            if aligned(ang): ok += L
print(f'rule17 aligned fraction: {100*ok/tot:.1f}% (need 73.2)')

# --- connectivity via doors ---
def comp_at(p):
    for i,c in enumerate(comps):
        if c.contains(p) or c.distance(p) < 0.03: return i
    return None
lab_comp = {}
for at, t, u in b.labels:
    p = Point(b.xy(*at))
    hit = [i for i,c in enumerate(comps) if c.contains(p)]
    lab_comp[(u,t,at)] = hit[0] if hit else None
unit_comps = {}
for (u,t,at), i in lab_comp.items():
    if u is not None and i is not None:
        unit_comps.setdefault(u, set()).add(i)
adj = {i:set() for i in range(len(comps))}
for (at, w, kind, d), r in zip(b.doors, drects):
    touch = [i for i,c in enumerate(comps) if c.distance(r) < 0.02]
    for i in touch:
        for j in touch:
            if i!=j: adj[i].add(j)
    if kind=='entrance':
        core_hit = [c['type'] for c in b.cores if c['poly'].distance(r) < 0.03]
        print('entrance at', at, 'touches comps', touch, 'cores', core_hit)
for u in range(6):
    cs = unit_comps.get(u, set())
    seen = set(); stack = list(cs)[:1]
    while stack:
        x = stack.pop()
        if x in seen: continue
        seen.add(x)
        for y in adj[x]:
            if y in cs and y not in seen: stack.append(y)
    print(f'unit {u}: {len(cs)} spaces, connected through doors: {seen==cs}')

# --- emit JSON ---
out = {'facade': b.FAC, 'walls': [], 'labels': [], 'doors': []}
for path, t in b.walls:
    out['walls'].append({'path': [list(b.xy(s,n)) for s,n in path], 'thickness': t})
for at, t, u in b.labels:
    lab = {'at': list(b.xy(*at)), 'type': t}
    if u is not None: lab['unit'] = u
    out['labels'].append(lab)
for at, w, kind, d in b.doors:
    out['doors'].append({'at': list(b.xy(*at)), 'width': w, 'kind': kind})
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')
