import json
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from geom import to_ab, cores, outline
import engine, design

out = design.out
f = out['facade']
# 1. labels clear of walls/facade
obs = [engine.facade_band(f)] + [g for t, g in cores]
for w in out['walls']:
    if w['thickness'] > 0:
        obs.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
OBS = unary_union(obs)
bad = [L for L in out['labels'] if OBS.covers(Point(L['at']))]
print('labels inside walls/facade/core:', len(bad))

# 2. walls overlapping core interiors (excluding ring touching boundary)
core_union = unary_union([g for t, g in cores])
overlap = 0.0
for w in out['walls']:
    if w['thickness'] > 0:
        wb = LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
        inter = wb.intersection(core_union)
        overlap += inter.area
print('wall area inside cores (should be ~0):', round(overlap, 3))

# 3. unused spaces identity
rooms = engine.build_rooms(out['walls'], out['labels'], f)
print('unused spaces:')
for p, l in rooms:
    if l is None and p.area > 0.3:
        c = to_ab(p.representative_point().coords[0])
        print('  area %.2f a %.2f b %.2f' % (p.area, c[0], c[1]))

# 4. room counts & types per unit
from collections import Counter
cnt = {}
for p, l in rooms:
    if l and l.get('unit') is not None:
        cnt.setdefault(l['unit'], Counter())[l['type']] += 1
for u in range(7):
    print('unit', u, dict(cnt.get(u, {})))

# 5. doors
print('doors:', len(out['doors']), 'entrances:', sum(d['kind'] == 'entrance' for d in out['doors']))
print('walls:', len(out['walls']), 'labels:', len(out['labels']))
# 6. coordinate precision
mx = 0
def chk(o):
    global mx
    if isinstance(o, dict):
        for v in o.values(): chk(v)
    elif isinstance(o, list):
        for v in o: chk(v)
    elif isinstance(o, float):
        mx = max(mx, abs(round(o, 2) - o))
chk(out)
print('max coord precision error:', mx)
