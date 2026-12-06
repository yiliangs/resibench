import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import *
import build as B

D = B.D
comps, assigned, walls_xy, labels_xy, doors_xy, net, unlabeled = D.analyse(verbose=False)
interior = OUT_XY.buffer(-D.facade, join_style=2)
bands = [band(p, t) for p, t in walls_xy]

lab_of = {}
for j, i in assigned.items():
    lab_of[i] = labels_xy[j]

def comp_at(pt):
    for i, c in enumerate(comps):
        if c.contains(Point(pt)):
            return i
    return None

def core_at(pt):
    for k, c in enumerate(CORES_XY):
        if c.contains(Point(pt)):
            return k
    return None

def node_at(pt):
    i = comp_at(pt)
    if i is not None:
        return ('space', i)
    k = core_at(pt)
    if k is not None:
        return ('core', k)
    return None

print('=== spaces ===')
for i, c in enumerate(comps):
    lab = lab_of.get(i)
    print('%2d area %6.2f  %s' % (i, c.area, lab))
print('unlabeled:', [(round(a, 3), np.round(to_local([rp.x, rp.y]), 2).tolist()) for _, a, rp in unlabeled])

print('=== unit areas ===')
for u in sorted(net):
    tgt = data['programme'][u]['net_area']
    print('unit %d net %6.2f target %d dev %+.1f%%' % (u, net[u], tgt, 100 * (net[u] / tgt - 1)))
print('total %.2f / %d' % (sum(net.values()), sum(p['net_area'] for p in data['programme'])))

print('=== room programme ===')
for u in sorted(net):
    types = [t for _, t, uu in labels_xy if uu == u]
    n = types.count('living') + types.count('bedroom') + types.count('dining') + 0.5 * types.count('kitchen')
    print('unit %d rooms %.1f target %.1f  %s' % (u, n, data['programme'][u]['rooms'], sorted(types)))

print('=== doors ===')
graph = {}
def link(a, b):
    graph.setdefault(a, set()).add(b)
    graph.setdefault(b, set()).add(a)

problems = []
for (pt, w, kind) in doors_xy:
    P = Point(pt)
    hits = [k for k, b in enumerate(bands) if b.distance(P) < 0.02]
    if not hits:
        problems.append(('door not on wall', pt, w, kind)); continue
    k = hits[0]
    path, t = walls_xy[k]
    # nearest segment direction
    best = None
    for a, b in zip(path[:-1], path[1:]):
        seg = LineString([a, b])
        dd = seg.distance(P)
        if best is None or dd < best[0]:
            best = (dd, np.array(a), np.array(b))
    a, b = best[1], best[2]
    dirv = (b - a) / np.linalg.norm(b - a)
    nrm = np.array([-dirv[1], dirv[0]])
    off = max(t / 2, 0.0) + 0.08
    n1 = node_at(np.array(pt) + nrm * off)
    n2 = node_at(np.array(pt) - nrm * off)
    e1 = np.array(pt) + dirv * (w / 2 - 0.01)
    e2 = np.array(pt) - dirv * (w / 2 - 0.01)
    inband = bands[k].contains(Point(e1)) and bands[k].contains(Point(e2))
    if n1 is None or n2 is None:
        problems.append(('door side has no space', pt, kind, n1, n2))
    elif n1 == n2:
        problems.append(('door connects same space', pt, kind, n1))
    else:
        link(n1, n2)
    if not inband:
        problems.append(('opening not fully inside wall', pt, w, k))
    print('door %-8s w%.2f at %s -> %s | %s  inband=%s' % (kind, w, pt, n1, n2, inband))

print('=== open plan links ===')
for k, (path, t) in enumerate(walls_xy):
    if t > 0:
        continue
    ls = LineString(path)
    n = max(2, int(ls.length / 0.25))
    pairs = set()
    for j in range(n + 1):
        s = ls.length * j / n
        p = np.array(ls.interpolate(s).coords[0])
        seg = None
        for a, b in zip(path[:-1], path[1:]):
            if LineString([a, b]).distance(Point(p)) < 1e-6:
                seg = (np.array(a), np.array(b)); break
        if seg is None:
            continue
        dv = (seg[1] - seg[0]) / np.linalg.norm(seg[1] - seg[0])
        nv = np.array([-dv[1], dv[0]])
        n1 = node_at(p + nv * 0.06); n2 = node_at(p - nv * 0.06)
        if n1 and n2 and n1 != n2:
            pairs.add((n1, n2))
    for a, b in pairs:
        link(a, b)
        print('  open:', lab_of.get(a[1], a), '<->', lab_of.get(b[1], b))

print('=== connectivity ===')
# public node
pub = [i for i, l in lab_of.items() if l[1] == 'corridor' and l[2] is None]
print('public corridor comps:', pub)
def reach(start):
    seen = {start}; stack = [start]
    while stack:
        x = stack.pop()
        for y in graph.get(x, ()):
            if y not in seen:
                seen.add(y); stack.append(y)
    return seen
if pub:
    R = reach(('space', pub[0]))
    print('reachable from public corridor:', sorted(R))
for u in sorted(net):
    idxs = [i for i, l in lab_of.items() if l[2] == u]
    ent = [d for d in doors_xy if d[2] == 'entrance']
    ok = all(('space', i) in R for i in idxs) if pub else False
    print('unit %d all rooms reachable from public corridor: %s' % (u, ok))
    if not ok:
        print('   missing:', [lab_of[i] for i in idxs if ('space', i) not in R])

print('=== daylight (habitable rooms touch outline) ===')
outline_band = OUT_XY.boundary.buffer(0.35)
for i, l in lab_of.items():
    if l[1] in ('living', 'bedroom', 'kitchen', 'dining'):
        touches = comps[i].distance(OUT_XY.boundary) < 0.32
        if not touches:
            print('  NO FACADE:', l, 'dist %.2f' % comps[i].distance(OUT_XY.boundary))

print('=== problems ===')
for p in problems:
    print(' ', p)
if not problems:
    print('  none')
