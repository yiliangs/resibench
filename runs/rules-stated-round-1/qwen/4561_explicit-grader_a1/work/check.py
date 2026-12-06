import json, math, sys
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely.validation import explain_validity
from frame import DATA, OUT, CORES, to_local

LAY = json.load(open('/home/agent/work/layout.json'))
FAC = LAY['facade']
INTER = OUT.buffer(-FAC, join_style=2)

bands = []
zeros = []
wallinfo = []
for w in LAY['walls']:
    pts = [tuple(p) for p in w['path']]
    t = w['thickness']
    ls = LineString(pts)
    wallinfo.append((ls, t))
    if t > 0:
        bands.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    else:
        zeros.append(ls)
WU = unary_union(bands) if bands else Polygon()
SOLID = unary_union([WU] + CORES)

lines = unary_union([INTER.boundary, SOLID.boundary] + zeros)
faces = list(polygonize(lines))
spaces = []
for f in faces:
    if f.area < 1e-6:
        continue
    rp = f.representative_point()
    if not INTER.contains(rp):
        continue
    if SOLID.contains(rp):
        continue
    if f.intersection(SOLID).area > 1e-6:
        continue
    if f.intersection(INTER).area / f.area < 0.999:
        continue
    spaces.append(f)

# assign labels
assigned = [None]*len(spaces)
for lb in LAY['labels']:
    p = Point(lb['at'])
    hit = [i for i, s in enumerate(spaces) if s.contains(p)]
    if len(hit) != 1:
        print('LABEL PROBLEM', lb, 'hits', len(hit))
        continue
    i = hit[0]
    if assigned[i] is not None:
        print('DUPLICATE LABEL in same space', lb, assigned[i])
    assigned[i] = lb

rooms = []
for i, s in enumerate(spaces):
    if assigned[i] is not None:
        rooms.append((assigned[i], s))
unl = [(i, s) for i, s in enumerate(spaces) if assigned[i] is None]

print('=== spaces ===')
tot_used = 0.0
unit_area = defaultdict(float)
for lb, s in rooms:
    b = s.bounds
    lb_l = to_local(lb['at'])
    print('%-10s u%-4s area %7.2f  local(%.2f,%.2f)' % (lb['type'], lb.get('unit', '-'), s.area, lb_l[0], lb_l[1]))
    tot_used += s.area
    if lb.get('unit') is not None and lb['type'] != 'balcony':
        unit_area[lb['unit']] += s.area
print('unlabeled spaces:', len(unl), 'area', round(sum(s.area for i, s in unl), 3))
for i, s in sorted(unl, key=lambda x: -x[1].area)[:12]:
    print('   unused', round(s.area, 3), [round(v, 2) for v in to_local(s.centroid.coords[0])])

cover = tot_used + SOLID.area + sum(s.area for i, s in unl)*0
print('labelled area', round(tot_used, 2), 'solid(walls+cores)', round(SOLID.area, 2),
      'facade', round(OUT.area-INTER.area, 2))
cov = (tot_used + SOLID.area + (OUT.area-INTER.area))/OUT.area
print('coverage approx %.4f' % cov)
print('unused frac %.4f' % (1-cov))

print('=== unit net areas ===')
prog = {p['unit_index']: p for p in DATA['programme']}
for u in sorted(unit_area):
    t = prog[u]['net_area']
    print('unit', u, 'net %.2f' % unit_area[u], 'target', t, 'dev %+.1f%%' % (100*(unit_area[u]/t-1)),
          'rooms', prog[u]['rooms'])

# room counts
cnt = defaultdict(lambda: defaultdict(int))
for lb, s in rooms:
    if lb.get('unit') is not None:
        cnt[lb['unit']][lb['type']] += 1
print('=== composition ===')
for u in sorted(cnt):
    c = cnt[u]
    swiss = c['bedroom'] + c['living'] + c['dining'] + 0.5*c['kitchen']
    print('unit', u, dict(c), 'swiss rooms', swiss, 'expected', prog[u]['rooms'])

# connectivity via doors
def space_at(p):
    for i, s in enumerate(spaces):
        if s.contains(p):
            return i
    return None

def nearest_spaces(p, orient, t):
    d = np.array([0.0, 1.0]) if orient == 'h' else np.array([1.0, 0.0])
    res = []
    for sgn in (1, -1):
        for off in (0.10, 0.16, 0.22, 0.30, 0.40):
            q = Point(np.array(p) + sgn*off*d)
            i = space_at(q)
            if i is not None:
                res.append(i)
                break
    return res

# determine orientation from wall
adj = defaultdict(set)
for dr in LAY['doors']:
    p = tuple(dr['at'])
    best = None
    for ls, t in wallinfo:
        dd = ls.distance(Point(p))
        if dd < 0.09:
            if best is None or dd < best[0]:
                best = (dd, ls, t)
    if best is None:
        print('DOOR NOT ON WALL', dr)
        continue
    ls, t = best[1], best[2]
    # local direction
    a = np.array(to_local(ls.coords[0])); b = np.array(to_local(ls.coords[-1]))
    dv = b-a
    orient = 'h' if abs(dv[0]) > abs(dv[1]) else 'v'
    pl = np.array(to_local(p))
    n = []
    for sgn in (1, -1):
        for off in (0.09, 0.14, 0.20, 0.28, 0.38, 0.5):
            q = pl + sgn*off*(np.array([0, 1.0]) if orient == 'h' else np.array([1.0, 0]))
            from frame import to_world
            qw = to_world(q)
            i = space_at(Point(qw))
            if i is not None:
                n.append(i)
                break
    if len(n) == 2:
        adj[n[0]].add(n[1]); adj[n[1]].add(n[0])
    else:
        print('DOOR connects', len(n), dr)

# open connections: zero-thickness walls
for ls in zeros:
    a = np.array(to_local(ls.coords[0])); b = np.array(to_local(ls.coords[-1]))
    dv = b-a; Ln = np.linalg.norm(dv); dv = dv/Ln
    orient = 'h' if abs(dv[0]) > abs(dv[1]) else 'v'
    nvec = np.array([0, 1.0]) if orient == 'h' else np.array([1.0, 0])
    from frame import to_world
    for f in np.linspace(0.05, 0.95, 25):
        pl = a + f*(b-a)
        n = []
        for sgn in (1, -1):
            q = pl + sgn*0.05*nvec
            i = space_at(Point(to_world(q)))
            if i is not None:
                n.append(i)
        if len(n) == 2:
            adj[n[0]].add(n[1]); adj[n[1]].add(n[0])

idx = {id(s): i for i, s in enumerate(spaces)}
def rid(i):
    return assigned[i]

print('=== adjacency ===')
for i in sorted(adj):
    if rid(i) is None: continue
    a = rid(i)
    outs = []
    for j in adj[i]:
        b = rid(j)
        outs.append(b['type'] + ':' + str(b.get('unit', '-')) if b else 'UNLABELED')
    print(a['type'], a.get('unit', '-'), '->', outs)

json.dump({'ok': True}, open('/home/agent/work/_chk.json', 'w'))
