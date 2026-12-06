import json, math, sys
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import gen, check
from data import OUT, CORES

obj = check.load()
r = check.analyse(obj, verbose=False)
faces, assigned, adj = r['faces'], r['assigned'], r['adj']

print('=== demising: different units touching without a wall ===')
bad = 0
for i in range(len(faces)):
    for j in range(i + 1, len(faces)):
        if i not in assigned or j not in assigned:
            continue
        ti, ui = assigned[i]
        tj, uj = assigned[j]
        if ui == uj:
            continue
        if ui is not None and uj is not None:
            d = faces[i].distance(faces[j])
            if d < 0.05:
                print('!! unit %s(%s) touches unit %s(%s) dist %.3f' % (ui, ti, uj, tj, d))
                bad += 1
print('violations:', bad)

print('=== unit rooms touching a core without a wall ===')
bad = 0
for i, (ty, un) in assigned.items():
    if un is None:
        continue
    for k, c in enumerate(CORES):
        d = faces[i].distance(c)
        if d < 0.05:
            print('!! unit %s %s touches core %d (dist %.3f)' % (un, ty, k, d))
            bad += 1
print('violations:', bad)

print('=== doors crossing between units ===')
bad = 0
for d, a, b in r['dobj']:
    if a is None or b is None:
        continue
    ua = assigned.get(a, ('?', '?'))[1]
    ub = assigned.get(b, ('?', '?'))[1]
    if ua != ub:
        if d['kind'] != 'entrance' or not (ua is None or ub is None):
            print('!! bad door', d, ua, ub)
            bad += 1
print('violations:', bad)

print('=== walls outside the outline ===')
bad = 0
for w in obj['walls']:
    ls = LineString(w['path'])
    if not OUT.buffer(0.02).covers(ls):
        print('!! wall outside outline', w)
        bad += 1
print('violations:', bad)

print('=== doors: opening actually inside its wall segment ===')
bad = 0
for d in obj['doors']:
    pt = Point(d['at'])
    hits = [w for w in obj['walls'] if LineString(w['path']).distance(pt) < 0.06]
    if not hits:
        print('!! door with no wall', d)
        bad += 1
        continue
    w = hits[0]
    ls = LineString(w['path'])
    s = ls.project(pt)
    if s - d['width'] / 2 < 0.0 or s + d['width'] / 2 > ls.length:
        print('!! door spans past wall end', d, round(s, 2), round(ls.length, 2))
        bad += 1
print('violations:', bad)

print('=== narrow habitable rooms (min width) ===')
for i, (ty, un) in assigned.items():
    if ty not in ('living', 'bedroom', 'kitchen'):
        continue
    p = faces[i]
    # largest inscribed circle radius approximates half the min width
    from shapely.ops import polylabel
    try:
        c = polylabel(p, tolerance=0.05)
        rad = p.exterior.distance(c)
    except Exception:
        rad = 0
    if rad < 1.1:
        print('!! narrow room unit %s %s area %.1f  inscribed r=%.2f' % (un, ty, p.area, rad))

print('=== corridor clear width ===')
for i, (ty, un) in assigned.items():
    if un is None:
        p = faces[i]
        from shapely.ops import polylabel
        c = polylabel(p, tolerance=0.05)
        print('public corridor area %.1f  max inscribed r %.2f' % (p.area, p.exterior.distance(c)))

print('=== summary ===')
tot = 0
for un in sorted(r['units']):
    s = sum(x[2] for x in r['units'][un])
    tot += s
print('total net %.2f (target 586)' % tot)
print('unused %.2f' % r['unused'])
