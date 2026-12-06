import json, math, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box as BOX
from shapely.ops import unary_union
from shapely import contains_xy
import build as B
from geom import OUT_AB, CORES_AB, DATA, toXY, r2

polys = B.spaces()
labels = B.LABELS
doors = B.DOORS
cores = CORES_AB
inner = B.INNER

# map labels -> space index
idx = {}
for at, typ, unit in labels:
    hits = [i for i, p in enumerate(polys) if p.contains(Point(at))]
    assert len(hits) == 1, (at, typ, hits)
    idx[at] = hits[0]
name = {}
for at, typ, unit in labels:
    name[idx[at]] = (typ, unit)

print('=== spaces ===')
tot = {}
for i, p in enumerate(polys):
    t, u = name.get(i, ('UNUSED', None))
    print('%2d %-10s u%-4s %7.2f' % (i, t, u, p.area))
    if u is not None: tot[u] = tot.get(u, 0) + p.area
print('totals', {k: round(v, 2) for k, v in tot.items()},
      'targets', {p['unit_index']: p['net_area'] for p in DATA['programme']})

# ---- demising: different units / public must not touch ----
print('=== demising ===')
bad = 0
for i in range(len(polys)):
    for j in range(i+1, len(polys)):
        ti, ui = name.get(i, ('UNUSED', None)); tj, uj = name.get(j, ('UNUSED', None))
        if ui == uj and ui is not None: continue
        d = polys[i].distance(polys[j])
        if d < 0.05:
            print('  TOUCH %s(u%s) / %s(u%s) dist %.3f' % (ti, ui, tj, uj, d)); bad += 1
for i, p in enumerate(polys):
    t, u = name.get(i, ('UNUSED', None))
    if u is None: continue
    for k, c in enumerate(cores):
        d = p.distance(c)
        if d < 0.05:
            print('  CORE TOUCH %s(u%s) core%d dist %.3f' % (t, u, k, d)); bad += 1
print('  problems:', bad)

# ---- doors ----
print('=== doors ===')
def side(pt):
    for i, p in enumerate(polys):
        if p.contains(pt): return ('space', i)
    for k, c in enumerate(cores):
        if c.contains(pt): return ('core', k)
    return None

adj = {}
for at, w, kind in doors:
    pt = Point(at)
    cand = []
    for wi, wl in enumerate(B.W):
        if wl['t'] == 0: continue
        ln = LineString(wl['ring'] if 'ring' in wl else wl['ab'])
        if ln.distance(pt) <= wl['t']/2 + 1e-6:
            # direction at nearest point
            s = ln.project(pt)
            a = ln.interpolate(max(0, s-0.05)); b = ln.interpolate(min(ln.length, s+0.05))
            d = np.array([b.x-a.x, b.y-a.y]); d /= np.linalg.norm(d)
            cand.append((wi, wl['t'], d))
    if not cand:
        print('  DOOR NOT ON WALL', at); continue
    wi, t, d = min(cand, key=lambda c: LineString(B.W[c[0]]['ring'] if 'ring' in B.W[c[0]] else B.W[c[0]]['ab']).distance(pt))
    n = np.array([-d[1], d[0]])
    off = t/2 + 0.04
    s1 = side(Point(np.array(at) + n*off)); s2 = side(Point(np.array(at) - n*off))
    def nm(s):
        if s is None: return 'NONE'
        if s[0] == 'core': return 'core%d(%s)' % (s[1], DATA['cores'][s[1]]['type'])
        return '%s(u%s)' % name.get(s[1], ('UNUSED', None))
    print('  %-9s w%.2f at %-14s : %s  <->  %s' % (kind, w, at, nm(s1), nm(s2)))
    if s1 and s2:
        adj.setdefault(s1, set()).add(s2); adj.setdefault(s2, set()).add(s1)

# open (zero thickness) adjacency
zero = [LineString(w['ab']) for w in B.W if w['t'] == 0]
for i in range(len(polys)):
    for j in range(i+1, len(polys)):
        if polys[i].distance(polys[j]) < 1e-6:
            shared = polys[i].intersection(polys[j])
            if shared.length > 0.05:
                ti, ui = name.get(i, ('UNUSED', None)); tj, uj = name.get(j, ('UNUSED', None))
                if ui == uj:
                    adj.setdefault(('space', i), set()).add(('space', j))
                    adj.setdefault(('space', j), set()).add(('space', i))
                    print('  OPEN %s <-> %s (len %.2f)' % (ti, tj, shared.length))

# ---- reachability ----
print('=== reachability ===')
def reach(start):
    seen = {start}; st = [start]
    while st:
        x = st.pop()
        for y in adj.get(x, ()):
            if y not in seen: seen.add(y); st.append(y)
    return seen
pub = [i for i, (t, u) in name.items() if t == 'corridor' and u is None]
R = reach(('space', pub[0]))
print('  public corridor reaches:', sorted(nm(s) for s in R))
for u in (0, 1):
    ent = [i for i, (t, un) in name.items() if un == u and t == 'corridor']
    r = reach(('space', ent[0]))
    missing = [nm(('space', i)) for i, (t, un) in name.items() if un == u and ('space', i) not in r]
    print('  unit', u, 'unreached:', missing)

# ---- windows / facade contact ----
print('=== facade contact (m) ===')
band = OUT_AB.difference(inner).buffer(0.02)
for i, p in enumerate(polys):
    t, u = name.get(i, ('UNUSED', None))
    inter = p.boundary.intersection(band)
    print('  %-10s u%-4s %6.2f' % (t, u, inter.length))

# ---- door clearance: opening must not hit another wall ----
print('=== door clearance ===')
for at, w, kind in doors:
    pt = Point(at)
    best = None
    for wi, wl in enumerate(B.W):
        if wl['t'] == 0: continue
        ln = LineString(wl['ring'] if 'ring' in wl else wl['ab'])
        d = ln.distance(pt)
        if d <= wl['t']/2 + 1e-6 and (best is None or d < best[0]):
            s = ln.project(pt); a = ln.interpolate(max(0, s-0.05)); b = ln.interpolate(min(ln.length, s+0.05))
            v = np.array([b.x-a.x, b.y-a.y]); v /= np.linalg.norm(v)
            best = (d, wi, wl['t'], v, ln)
    if best is None:
        print('  NOT ON WALL', at); continue
    _, wi, t, v, ln = best
    p0 = np.array(at) - v*w/2; p1 = np.array(at) + v*w/2
    op = LineString([p0, p1])
    s0, s1 = ln.project(Point(p0)), ln.project(Point(p1))
    ends_ok = 0.02 < min(s0, s1) and max(s0, s1) < ln.length - 0.02
    others = unary_union([B.wall_poly(x) for k, x in enumerate(B.W) if k != wi and x['t'] > 0])
    clash = op.intersection(others.buffer(-0.005)).length
    print('  %-14s ends_ok=%s clash=%.3f' % (at, ends_ok, clash))

# ---- dimensions ----
print('=== min width (max inscribed disc diameter) ===')
for i, p in enumerate(polys):
    t, u = name.get(i, ('UNUSED', None))
    r = 0.0
    from shapely.ops import polylabel
    try:
        c = polylabel(p, tolerance=0.02)
        r = p.exterior.distance(c)
        for h in p.interiors: r = min(r, h.distance(c))
    except Exception as e:
        pass
    print('  %-10s u%-4s area %6.2f  maxdisc %.2f' % (t, u, p.area, 2*r))
