import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
OUT = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]
facade = OUT['facade']
inner = outline.buffer(-facade, join_style=2)

bands = []
for w in OUT['walls']:
    t = w['thickness']
    assert t >= 0
    ls = LineString(w['path'])
    if t > 0:
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
solid = unary_union(bands + cores)
free = inner.difference(solid)
parts = [p for p in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if p.area > 0.02]
print('spaces:', len(parts))

info = []
for lab in OUT['labels']:
    pt = Point(lab['at'])
    hit = [i for i, p in enumerate(parts) if p.contains(pt)]
    assert len(hit) == 1, ('label', lab, hit)
    info.append((lab, hit[0], parts[hit[0]].area))
    print(f"{lab['type']:10s} unit={lab.get('unit')} area={parts[hit[0]].area:6.2f}")

net = {}
rooms = {}
for lab, i, a in info:
    u = lab.get('unit')
    if u is None: continue
    if lab['type'] != 'balcony':
        net[u] = net.get(u, 0) + a
    rooms.setdefault(u, []).append(lab['type'])
print('NET', {k: round(v, 2) for k, v in net.items()}, 'targets', {p['unit_index']: p['net_area'] for p in DATA['programme']})
for u, ts in rooms.items():
    conv = ts.count('living') + ts.count('bedroom') + 0.5*ts.count('kitchen')
    print('unit', u, 'room convention', conv, 'target', DATA['programme'][u]['rooms'])

labeled = set(i for _, i, _ in info)
unused = [(i, round(p.area, 3)) for i, p in enumerate(parts) if i not in labeled]
print('unused spaces:', unused)

# core intrusion
for w in OUT['walls']:
    if w['thickness'] == 0: continue
    b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
    for c, cc in zip(DATA['cores'], cores):
        a = b.intersection(cc).area
        if a > 0.003: print('CORE INTRUSION', c['type'], round(a, 4))

# doors on walls + connectivity graph
names = {i: (lab['type'], lab.get('unit')) for lab, i, a in info}
def space_of(pt):
    for i, p in enumerate(parts):
        if p.contains(pt): return i
adj = {i: set() for i in range(len(parts))}
ent = {0: 0, 1: 0}
for d in OUT['doors']:
    pt = Point(d['at'])
    j = next((j for j, w in enumerate(OUT['walls']) if LineString(w['path']).distance(pt) < 0.03), None)
    assert j is not None, ('door off wall', d)
    w = OUT['walls'][j]; ls = LineString(w['path']); t = w['thickness']
    dd = ls.project(pt); p0 = ls.interpolate(dd)
    pa = ls.interpolate(max(0, dd-0.01)); pb = ls.interpolate(min(ls.length, dd+0.01))
    tx, ty = pb.x-pa.x, pb.y-pa.y; ln = math.hypot(tx, ty)
    nx, ny = -ty/ln, tx/ln; off = t/2+0.06
    s1 = space_of(Point(p0.x+nx*off, p0.y+ny*off)); s2 = space_of(Point(p0.x-nx*off, p0.y-ny*off))
    print('door', d['at'], d['kind'], names.get(s1), names.get(s2))
    if s1 is not None and s2 is not None:
        adj[s1].add(s2); adj[s2].add(s1)
    if d['kind'] == 'entrance':
        for s in (s1, s2):
            if s is not None and names[s][1] is not None:
                ent[names[s][1]] += 1
print('entrance doors per unit', ent)

# reachability from public corridor
pub = [i for i in range(len(parts)) if names.get(i) == ('corridor', None)]
seen = set(pub); stack = list(pub)
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
unreach = [names[i] for i in range(len(parts)) if i not in seen and i in names]
print('unreachable spaces:', unreach)

# coordinate precision
for w in OUT['walls']:
    for x, y in w['path']:
        assert abs(x*100 - round(x*100)) < 1e-6 and abs(y*100 - round(y*100)) < 1e-6
print('OK precision; walls', len(OUT['walls']), 'labels', len(OUT['labels']), 'doors', len(OUT['doors']))
