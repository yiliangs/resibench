import json, math
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union
import geom, layout, check

L = layout.build(layout.P)
obj = L.to_json()
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(obj, f)

# ---------- independent verification in original XY space ----------
D = json.load(open('/home/agent/work/input.json'))
J = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
cores = [Polygon(c['polygon']) for c in D['cores']]
fac = J['facade']
fb = OUT.difference(OUT.buffer(-fac, join_style=2))
bands = []
for w in J['walls']:
    th = w['thickness']
    assert 0 <= th <= 0.45, th
    bands.append(LineString(w['path']).buffer((th if th > 0 else 0.0004)/2.0, cap_style=2, join_style=2))
wb = unary_union(bands)
cb = unary_union(cores)
spaces = OUT.difference(unary_union([wb, fb, cb]))
comps = list(spaces.geoms) if spaces.geom_type != 'Polygon' else [spaces]
labels = J['labels']
rooms = []
unlab = 0.0
for c in comps:
    hits = [l for l in labels if c.contains(Point(l['at']))]
    if not hits:
        unlab += c.area
    else:
        assert len(hits) == 1, hits
        rooms.append((hits[0], c))
nets = {}
for l, c in rooms:
    if 'unit' in l:
        nets[l['unit']] = nets.get(l['unit'], 0)+c.area
print('XY verification')
print('  spaces:', len(comps), 'rooms labeled:', len(rooms), 'unlabeled area: %.4f' % unlab)
print('  coverage: %.4f' % (1-unlab/OUT.area))
tg = {0: 90, 1: 89, 2: 74, 3: 75}
for u in sorted(nets):
    print('  unit %d net %.2f  target %d  dev %+.2f%%' % (u, nets[u], tg[u], (nets[u]-tg[u])/tg[u]*100))
tot = sum(nets.values())
print('  total %.2f dev %+.2f%%' % (tot, (tot-328)/328*100))
# wall/core overlap
ov = wb.intersection(cb).area
print('  wall-band overlap with cores: %.4f m2' % ov)
# doors on walls
bad = 0
for d in J['doors']:
    p = Point(d['at'])
    ok = any(LineString(w['path']).distance(p) < 0.025 and w['thickness'] > 0 for w in J['walls'])
    if not ok:
        bad += 1
        print('  BAD door', d)
print('  doors:', len(J['doors']), 'misplaced:', bad)
# labels clear of walls
badl = [l for l in labels if wb.contains(Point(l['at'])) or fb.contains(Point(l['at'])) or cb.contains(Point(l['at']))]
print('  labels inside walls/cores:', len(badl))
# coordinate precision
mx = max(abs(round(v, 2)-v) for w in J['walls'] for pt in w['path'] for v in pt)
print('  max rounding error: %.5f' % mx)
assert 1-unlab/OUT.area >= 0.95
assert all(abs(nets[u]-tg[u])/tg[u] <= 0.03 for u in tg)
assert abs(tot-328)/328 <= 0.01
print('OK')
