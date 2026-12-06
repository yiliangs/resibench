"""Validate layout.json in the original XY coordinates (the real deliverable)."""
import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize, polylabel
from shapely import contains_xy

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
FAC = L['facade']
INNER = OUT.buffer(-FAC, join_style=2)
CORES = [Polygon(c['polygon']) for c in D['cores']]

def wpoly(w):
    pts = w['path']
    ring = pts[0] == pts[-1]
    ln = LineString(pts)
    if w['thickness'] == 0: return None
    return ln.buffer(w['thickness']/2, join_style=2, cap_style=2)

walls = [wpoly(w) for w in L['walls']]
solid = unary_union([w for w in walls if w] + CORES)
openr = INNER.difference(solid)
zero = [LineString(w['path']) for w in L['walls'] if w['thickness'] == 0]
faces = list(polygonize(unary_union([openr.boundary] + zero)))
polys = [f for f in faces if f.area > 1e-4 and openr.contains(f.representative_point())]

name = {}
for lab in L['labels']:
    pt = Point(lab['at'])
    hits = [i for i, p in enumerate(polys) if p.contains(pt)]
    assert len(hits) == 1, ('label', lab, hits)
    name[hits[0]] = (lab['type'], lab.get('unit'))
print('spaces:', len(polys), ' labelled:', len(name))
tot = {}
for i, p in enumerate(polys):
    t, u = name.get(i, ('*** UNUSED ***', None))
    print('%2d %-11s u%-4s %7.2f' % (i, t, u, p.area))
    if u is not None: tot[u] = tot.get(u, 0) + p.area
for pr in D['programme']:
    u = pr['unit_index']; got = tot.get(u, 0)
    print('unit %d net %.2f target %.1f  err %+.2f%%' % (u, got, pr['net_area'], 100*(got-pr['net_area'])/pr['net_area']))
    rooms = sum(1 for t, uu in name.values() if uu == u and t in ('bedroom', 'living'))
    rooms += 0.5*sum(1 for t, uu in name.values() if uu == u and t == 'kitchen')
    print('   rooms %.1f target %.1f' % (rooms, pr['rooms']))

print('--- demising ---')
prob = 0
for k, c in enumerate(CORES):
    for lab in L['labels']:
        if c.contains(Point(lab['at'])): print('  LABEL IN CORE', lab); prob += 1
for i in range(len(polys)):
    for j in range(i+1, len(polys)):
        ti, ui = name.get(i, ('UNUSED', None)); tj, uj = name.get(j, ('UNUSED', None))
        if ui == uj and ui is not None: continue
        d = polys[i].distance(polys[j])
        if d < 0.02:
            print('  TOUCH', ti, ui, tj, uj, round(d, 4)); prob += 1
for i, p in enumerate(polys):
    t, u = name.get(i, ('UNUSED', None))
    if u is None: continue
    for k, c in enumerate(CORES):
        if p.distance(c) < 0.02:
            print('  CORE TOUCH', t, u, k, round(p.distance(c), 4)); prob += 1
print('  problems', prob)

print('--- doors / connectivity ---')
def side(pt):
    for i, p in enumerate(polys):
        if p.contains(pt): return ('space', i)
    for k, c in enumerate(CORES):
        if c.contains(pt): return ('core', k)
    return None
adj = {}
for dr in L['doors']:
    at = np.array(dr['at'], float); pt = Point(at); w = dr['width']
    best = None
    for wi, wl in enumerate(L['walls']):
        if wl['thickness'] == 0: continue
        ln = LineString(wl['path']); d = ln.distance(pt)
        if d <= wl['thickness']/2 + 1e-6 and (best is None or d < best[0]):
            s = ln.project(pt); a = ln.interpolate(max(0, s-0.05)); b = ln.interpolate(min(ln.length, s+0.05))
            v = np.array([b.x-a.x, b.y-a.y]); v /= np.linalg.norm(v)
            best = (d, wi, wl['thickness'], v, ln)
    assert best, ('door not on wall', dr)
    _, wi, t, v, ln = best
    n = np.array([-v[1], v[0]])*(t/2+0.04)
    s1, s2 = side(Point(at+n)), side(Point(at-n))
    def nm(s):
        if s is None: return 'NONE'
        if s[0] == 'core': return 'core:%s' % D['cores'][s[1]]['type']
        return '%s(u%s)' % name.get(s[1], ('UNUSED', None))
    op = LineString([at-v*w/2, at+v*w/2])
    others = unary_union([walls[k] for k in range(len(walls)) if k != wi and walls[k]])
    clash = op.intersection(others.buffer(-0.005)).length
    s0, s1p = ln.project(Point(at-v*w/2)), ln.project(Point(at+v*w/2))
    ok = min(s0, s1p) > 0.02 and max(s0, s1p) < ln.length-0.02
    print('  %-9s %-22s <-> %-22s clash %.3f ends %s' % (dr['kind'], nm(s1), nm(s2), clash, ok))
    assert s1 and s2 and clash < 1e-6 and ok, dr
    adj.setdefault(s1, set()).add(s2); adj.setdefault(s2, set()).add(s1)
for i in range(len(polys)):
    for j in range(i+1, len(polys)):
        if polys[i].distance(polys[j]) < 1e-6:
            sh = polys[i].intersection(polys[j])
            if sh.length > 0.05 and name.get(i, (None, None))[1] == name.get(j, (None, None))[1]:
                adj.setdefault(('space', i), set()).add(('space', j))
                adj.setdefault(('space', j), set()).add(('space', i))
def reach(s):
    seen = {s}; st = [s]
    while st:
        x = st.pop()
        for y in adj.get(x, ()):
            if y not in seen: seen.add(y); st.append(y)
    return seen
pub = [i for i, (t, u) in name.items() if t == 'corridor' and u is None][0]
R = reach(('space', pub))
assert ('core', 8) in R, 'staircase not reachable'
for u in (0, 1):
    e = [i for i, (t, uu) in name.items() if uu == u and t == 'corridor'][0]
    r = reach(('space', e))
    miss = [name[i] for i, (t, uu) in name.items() if uu == u and ('space', i) not in r]
    print('  unit', u, 'unreached', miss); assert not miss
    assert ('space', pub) in r or ('core', 8) in r

print('--- windows / widths ---')
band = OUT.difference(INNER).buffer(0.02)
for i, p in enumerate(polys):
    t, u = name.get(i, ('UNUSED', None))
    win = p.boundary.intersection(band).length
    c = polylabel(p, tolerance=0.02)
    disc = 2*min([p.exterior.distance(c)] + [h.distance(c) for h in p.interiors])
    flag = ''
    if t in ('living', 'bedroom', 'kitchen') and win < 1.0: flag = '  <-- NO WINDOW'
    if t in ('living', 'bedroom') and p.area < 10: flag += '  <-- SMALL'
    print('  %-11s u%-4s area %6.2f win %5.2f disc %4.2f%s' % (t, u, p.area, win, disc, flag))
print('OK')
