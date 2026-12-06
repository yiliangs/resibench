import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from frame import *
import build as B

obj = json.load(open('/home/agent/work/layout.json'))
res = B.evaluate(obj, verbose=False)
spaces = [(l, p) for l, p in res if l is not None]

print('== json sanity ==')
assert set(obj) == {'facade', 'walls', 'labels', 'doors'}
for w in obj['walls']:
    assert set(w) == {'path', 'thickness'}
    assert len(w['path']) >= 2
    for a, b in zip(w['path'], w['path'][1:]):
        if a == b:
            print('  duplicate point', w)
    for p in w['path']:
        assert all(abs(v*100-round(v*100)) < 1e-6 for v in p), p
for d in obj['doors']:
    assert set(d) == {'at', 'width', 'kind'}
for l in obj['labels']:
    assert set(l) <= {'at', 'type', 'unit'}
print('  ok; walls', len(obj['walls']), 'labels', len(obj['labels']), 'doors', len(obj['doors']))

print('== public corridor width ==')
for l, p in spaces:
    if l.get('unit') is None:
        # sample widths along the long corridor
        if p.area > 10:
            mn = 99
            for k in range(1, 60):
                a = 0.6 + k*0.31
                q = to_orig((a, 11.6))
                if not p.contains(Point(q)):
                    continue
                # vertical probe in rot frame
                lo, hi = 11.6, 11.6
                while p.contains(Point(to_orig((a, lo-0.01)))):
                    lo -= 0.01
                while p.contains(Point(to_orig((a, hi+0.01)))):
                    hi += 0.01
                mn = min(mn, hi-lo)
            print('  main corridor min clear width ~', round(mn, 2))
        else:
            print('  small public space area', round(p.area, 2), 'bounds_rot',
                  [round(v, 2) for v in to_rot((p.centroid.x, p.centroid.y))])

print('== door opening clearance ==')
for d in obj['doors']:
    q = Point(d['at'])
    best = None
    for w in obj['walls']:
        ls = LineString(w['path'])
        dd = ls.distance(q)
        if dd < 0.06 and (best is None or dd < best[0]):
            best = (dd, w, ls)
    _, w, ls = best
    coords = list(ls.coords)
    bb = None
    for i in range(len(coords)-1):
        seg = LineString([coords[i], coords[i+1]])
        dd = seg.distance(q)
        if bb is None or dd < bb[0]:
            bb = (dd, i, coords[i], coords[i+1])
    _, i, (ax, ay), (bx, by) = bb
    L = math.hypot(bx-ax, by-ay)
    ux, uy = (bx-ax)/L, (by-ay)/L
    t = ls.project(q)
    dstart = t
    dend = ls.length - t
    hw = d['width']/2
    if dstart < hw+0.02 or dend < hw+0.02:
        print('  door near wall END:', d, round(dstart, 2), round(dend, 2))
    # opening must not hit a perpendicular wall
    nx, ny = -uy, ux
    for s in (-1, 1):
        e = Point(q.x+ux*hw*s, q.y+uy*hw*s)
        for w2 in obj['walls']:
            if w2 is w or w2['thickness'] == 0:
                continue
            g = LineString(w2['path']).buffer(w2['thickness']/2, cap_style=2)
            if g.contains(e):
                print('  door end inside other wall:', d, w2['path'])
                break

print('== room shape (min bounding width) ==')
for l, p in spaces:
    rp = rot_geom(p)
    minx, miny, maxx, maxy = rp.bounds
    w, h = maxx-minx, maxy-miny
    if min(w, h) < 0.9 and l['type'] not in ('storeroom',):
        print('  NARROW', l, round(w, 2), round(h, 2), round(p.area, 2))
    if l['type'] in ('living', 'bedroom', 'kitchen', 'bathroom') and min(w, h) < 1.4:
        print('  TIGHT', l, round(w, 2), round(h, 2), round(p.area, 2))

print('== unused ==')
tot = sum(p.area for l, p in res if l is None)
print('  unlabeled area', round(tot, 3))
print('== programme ==')
need = {0: ['living', 'kitchen'], 1: ['living', 'kitchen'], 2: ['living', 'kitchen'],
        3: ['living', 'kitchen'], 4: ['living', 'kitchen'],
        5: ['living', 'bedroom', 'kitchen']}
for u, types in need.items():
    have = [l['type'] for l, p in spaces if l.get('unit') == u]
    miss = [t for t in types if t not in have]
    extra_bed = have.count('bedroom') - (1 if u == 5 else 0)
    print('  unit', u, sorted(have), 'missing', miss, 'bedroom count ok', extra_bed == 0)
print('OK')
