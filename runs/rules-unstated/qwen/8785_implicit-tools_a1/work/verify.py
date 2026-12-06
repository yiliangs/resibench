import json, collections
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
fac = lay['facade']
assert fac <= 0.45
band = outline.difference(outline.buffer(-fac, join_style=2))
wp, zl = [], []
for w in lay['walls']:
    assert w['thickness'] <= 0.45
    ls = LineString(w['path'])
    if w['thickness'] <= 0: zl.append(ls)
    else: wp.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
wu = unary_union(wp)
cu = unary_union([Polygon(c['polygon']) for c in data['cores']])
lines = unary_union([outline.boundary, band.boundary, wu.boundary, cu.boundary] + zl)
rooms = []
for r in polygonize(lines):
    rp = r.representative_point()
    if not outline.contains(rp) or band.contains(rp) or wu.contains(rp) or cu.contains(rp):
        continue
    rooms.append(r)
lab_of = {}
for i, r in enumerate(rooms):
    for l in lay['labels']:
        if r.contains(Point(l['at'])):
            lab_of[i] = l
            break
# labels clear of walls/facade and inside outline
for l in lay['labels']:
    p = Point(l['at'])
    assert outline.contains(p), l
    assert not band.contains(p) and not wu.contains(p) and not cu.contains(p), l
    assert any(r.contains(p) for r in rooms), l
net = collections.defaultdict(float)
counts = collections.defaultdict(lambda: collections.defaultdict(int))
unused = 0.0
for i, r in enumerate(rooms):
    l = lab_of.get(i)
    if l is None:
        unused += r.area
        continue
    if 'unit' in l:
        counts[l['unit']][l['type']] += 1
        if l['type'] != 'balcony':
            net[l['unit']] += r.area
print('rooms', len(rooms), 'labelled', len(lab_of))
for u, tgt in zip(range(4), [120, 113, 109, 112]):
    print(f'unit {u} net {net[u]:.2f} target {tgt} ({100*(net[u]-tgt)/tgt:+.2f}%) rooms {dict(counts[u])}')
print('coverage %.2f%%' % (100*(outline.area-unused)/outline.area))
# doors on wall centrelines
for d in lay['doors']:
    p = Point(d['at'])
    ok = any(LineString(w['path']).distance(p) < 0.011 for w in lay['walls'])
    assert ok, d
# connectivity
def room_at(pt):
    for i, r in enumerate(rooms):
        if r.contains(pt): return i
    return None
edges = set()
def link(a, b):
    i, j = room_at(a), room_at(b)
    if i is not None and j is not None and i != j: edges.add((min(i,j), max(i,j)))
for d in lay['doors']:
    p = np.array(d['at'])
    for w in lay['walls']:
        ls = LineString(w['path'])
        if ls.distance(Point(p)) < 0.011:
            pr = ls.project(Point(p))
            a = np.array(ls.interpolate(max(0, pr-0.3)).coords[0])
            b = np.array(ls.interpolate(min(ls.length, pr+0.3)).coords[0])
            dv = b-a; n = np.array([-dv[1], dv[0]]); n = n/np.linalg.norm(n)
            link(Point(p+n*0.3), Point(p-n*0.3))
            break
for ls in zl:
    a = np.array(ls.coords[0]); b = np.array(ls.coords[-1])
    dv = b-a; dv = dv/np.linalg.norm(dv); n = np.array([-dv[1], dv[0]])
    for f in np.arange(0.3, ls.length, 0.5):
        q = np.array(ls.interpolate(f).coords[0])
        link(Point(q+n*0.08), Point(q-n*0.08))
adj = collections.defaultdict(set)
for a, b in edges: adj[a].add(b); adj[b].add(a)
for u in range(4):
    ids = [i for i, l in lab_of.items() if l.get('unit') == u]
    start = None
    for d in lay['doors']:
        if d['kind'] != 'entrance': continue
        for i in ids:
            if rooms[i].distance(Point(d['at'])) < 0.35: start = i
    seen = {start}; st = [start]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    miss = [lab_of[i]['type'] for i in ids if i not in seen]
    print(f'unit {u}: {len(ids)} rooms, unreachable {miss}')
    assert not miss
# entrance doors connect unit to public corridor
for d in lay['doors']:
    if d['kind'] != 'entrance': continue
    p = np.array(d['at'])
    for w in lay['walls']:
        ls = LineString(w['path'])
        if ls.distance(Point(p)) < 0.011:
            pr = ls.project(Point(p))
            a = np.array(ls.interpolate(max(0, pr-0.3)).coords[0])
            b = np.array(ls.interpolate(min(ls.length, pr+0.3)).coords[0])
            dv = b-a; n = np.array([-dv[1], dv[0]]); n = n/np.linalg.norm(n)
            i, j = room_at(Point(p+n*0.3)), room_at(Point(p-n*0.3))
            types = sorted([lab_of.get(i, {}).get('unit', 'P'), lab_of.get(j, {}).get('unit', 'P')], key=str)
            print('entrance', d['at'], types)
            break
print('ALL CHECKS PASSED')
