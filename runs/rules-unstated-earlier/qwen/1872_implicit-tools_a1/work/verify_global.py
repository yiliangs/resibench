"""Verify layout.json exactly as written, in global coordinates."""
import json, math, itertools
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
CORES = []
for c in D['cores']:
    pg = c['polygon']
    CORES.append((c['type'], Polygon(pg['exterior'], pg.get('holes', [])) if isinstance(pg, dict) else Polygon(pg)))
PROG = D['programme']
FAC = L['facade']
MIN_AREA = {'living': 16.0, 'bedroom': 9.0, 'kitchen': 3.0, 'bathroom': 3.0,
            'corridor': 1.5, 'storeroom': 1.0, 'dining': 6.0, 'balcony': 3.0}

def band(path, th):
    ls = LineString(path)
    if th <= 0:
        return ls.buffer(2e-4, cap_style=2)
    return ls.buffer(th / 2.0, cap_style=2, join_style=2)

def split(g):
    return [x for x in (g.geoms if g.geom_type == 'MultiPolygon' else [g]) if x.area > 1e-9]

inner = OUT.buffer(-FAC, join_style=2)
coreU = unary_union([g for t, g in CORES])
bands = [band(w['path'], w['thickness']) for w in L['walls']]
wallU = unary_union([b for b, w in zip(bands, L['walls']) if w['thickness'] > 0])
zeroU = unary_union([b for b, w in zip(bands, L['walls']) if w['thickness'] <= 0])

closed = inner.difference(coreU).difference(wallU)
rooms = []
for g in split(closed):
    rooms += split(g.difference(zeroU))

problems = []
assigned = {}
for i, r in enumerate(rooms):
    hits = [j for j, lb in enumerate(L['labels']) if r.contains(Point(lb['at']))]
    if len(hits) == 1:
        assigned[i] = hits[0]
    else:
        problems.append(('unlabeled' if not hits else 'multilabel', round(r.area, 4),
                         tuple(round(c, 2) for c in r.representative_point().coords[0])))
for j, lb in enumerate(L['labels']):
    if j not in assigned.values():
        problems.append(('label-in-no-room', j, lb))

# doors
def room_at(pt):
    for i, r in enumerate(rooms):
        if r.contains(pt):
            return i
    return None

def wall_dir_at(pt):
    best, bd = None, 1e9
    for w, b in zip(L['walls'], bands):
        if w['thickness'] <= 0:
            continue
        d = b.distance(pt)
        if d < 0.08 and d < bd:
            # direction of nearest segment
            p = w['path']
            for a, c in zip(p[:-1], p[1:]):
                seg = LineString([a, c])
                if seg.distance(pt) < 0.12:
                    dx, dy = c[0] - a[0], c[1] - a[1]
                    n = math.hypot(dx, dy)
                    best, bd = (dx / n, dy / n), d
                    break
    return best

edges = []
for dr in L['doors']:
    pt = Point(dr['at'])
    th = max([w['thickness'] for w, b in zip(L['walls'], bands)
              if w['thickness'] > 0 and b.distance(pt) < 0.08] or [0.1])
    d = wall_dir_at(pt)
    if d is None:
        problems.append(('door-not-on-wall', dr)); continue
    nx, ny = -d[1], d[0]
    off = th / 2 + 0.05
    p1 = Point(dr['at'][0] + nx * off, dr['at'][1] + ny * off)
    p2 = Point(dr['at'][0] - nx * off, dr['at'][1] - ny * off)
    a, b = room_at(p1), room_at(p2)
    ca = [k for k, (t, g) in enumerate(CORES) if g.contains(p1)]
    cb = [k for k, (t, g) in enumerate(CORES) if g.contains(p2)]
    if a is None and not ca: problems.append(('door-side-void', dr['at'], 'a'))
    if b is None and not cb: problems.append(('door-side-void', dr['at'], 'b'))
    if a is not None and a == b: problems.append(('door-self-loop', dr['at']))
    # opening must fit inside the wall run
    w = dr['width']
    e1 = Point(dr['at'][0] + d[0] * w / 2, dr['at'][1] + d[1] * w / 2)
    e2 = Point(dr['at'][0] - d[0] * w / 2, dr['at'][1] - d[1] * w / 2)
    if not wallU.covers(e1) or not wallU.covers(e2):
        problems.append(('door-opening-overruns-wall', dr['at']))
    edges.append((a, b, ca, cb, dr['kind'], dr['at']))

parent = list(range(len(rooms)))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(x, y):
    a, b = find(x), find(y)
    if a != b: parent[a] = b
for a, b, ca, cb, k, at in edges:
    if a is not None and b is not None: union(a, b)
for w, bb in zip(L['walls'], bands):
    if w['thickness'] > 0: continue
    ls = LineString(w['path'])
    n = max(2, int(ls.length / 0.2))
    p = w['path']
    dx, dy = p[-1][0] - p[0][0], p[-1][1] - p[0][1]
    nn = math.hypot(dx, dy)
    nx, ny = -dy / nn * 0.012, dx / nn * 0.012
    for k in range(n + 1):
        q = ls.interpolate(k / n, normalized=True)
        a, b = room_at(Point(q.x + nx, q.y + ny)), room_at(Point(q.x - nx, q.y - ny))
        if a is not None and b is not None: union(a, b)

ent = {}
for a, b, ca, cb, k, at in edges:
    if k != 'entrance': continue
    r = a if a is not None else b
    cs = cb if a is not None else ca
    un = L['labels'][assigned[r]].get('unit') if r in assigned else None
    ent.setdefault(un, []).append((r, cs, at))

nets, counts = {}, {}
for i, r in enumerate(rooms):
    if i not in assigned: continue
    lb = L['labels'][assigned[i]]
    un, ty = lb.get('unit'), lb['type']
    if un is None: continue
    nets[un] = nets.get(un, 0) + r.area
    counts.setdefault(un, []).append(ty)
    if r.area < MIN_AREA[ty]:
        problems.append(('small-room', un, ty, round(r.area, 2)))
    if ty in ('living', 'bedroom'):
        fl = r.boundary.intersection(inner.boundary.buffer(0.03)).length
        if fl < 0.9:
            problems.append(('no-window', un, ty, round(fl, 2)))

for un in range(D['units']):
    if un not in ent:
        problems.append(('no-entrance', un)); continue
    root = find(ent[un][0][0])
    for i, r in enumerate(rooms):
        if i in assigned and L['labels'][assigned[i]].get('unit') == un and find(i) != root:
            problems.append(('unreachable', un, L['labels'][assigned[i]]['type']))
    if not any(cs for _, cs, _ in ent[un]):
        problems.append(('entrance-not-to-core', un))
    c = counts.get(un, [])
    n = c.count('living') + c.count('bedroom') + 0.5 * c.count('kitchen')
    if abs(n - PROG[un]['rooms']) > 1e-9:
        problems.append(('room-count', un, n, PROG[un]['rooms']))

print('rooms %d labels %d doors %d' % (len(rooms), len(L['labels']), len(L['doors'])))
for k in sorted(nets):
    t = PROG[k]['net_area']
    print('unit %d net %6.2f target %d (%+.1f%%)  rooms %.1f' %
          (k, nets[k], t, 100 * (nets[k] / t - 1),
           counts[k].count('living') + counts[k].count('bedroom') + 0.5 * counts[k].count('kitchen')))
print('sum %.2f / %d' % (sum(nets.values()), sum(p['net_area'] for p in PROG)))
lab = sum(r.area for i, r in enumerate(rooms) if i in assigned)
print('labeled %.2f  closed-free %.2f  inner %.2f  walls %.2f' % (lab, closed.area, inner.area, wallU.area))
for idx, (t, g) in enumerate(CORES):
    c = closed.intersection(g)
    if c.length > 0.03 or c.area > 0.002:
        print('CORE %d (%s) EXPOSED len %.3f area %.4f' % (idx, t, c.length, c.area))
    ov = wallU.intersection(g).area
print('problems:', len(problems))
for p in problems: print('  ', p)
