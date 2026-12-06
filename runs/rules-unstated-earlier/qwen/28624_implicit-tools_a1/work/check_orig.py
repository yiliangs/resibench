import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
J = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
FACADE = J['facade']
TARGET = {0: 94.0, 1: 116.0}
ROOMS = {0: 4.5, 1: 5.5}

interior = OUT.buffer(-FACADE, join_style=2)
facade_band = OUT.difference(interior).buffer(1e-7)
bands = []
for w in J['walls']:
    t = w['thickness'] if w['thickness'] > 0 else 1e-4
    bands.append(LineString(w['path']).buffer(t / 2, cap_style=2, join_style=2))
free = interior.difference(unary_union(bands + CORES))
parts = [g for g in getattr(free, 'geoms', [free]) if g.geom_type == 'Polygon' and g.area > 0.02]

rooms = []
for p in parts:
    lb = None
    for Lb in J['labels']:
        if p.contains(Point(Lb['at'])):
            lb = Lb; break
    rooms.append({'poly': p, 'lab': lb, 'area': p.area})

problems = []
net = {0: 0.0, 1: 0.0}; counts = {0: {}, 1: {}}
print('=== rooms (original coords) ===')
for r in sorted(rooms, key=lambda r: -r['area']):
    lb = r['lab']
    if lb is None:
        problems.append(f"UNUSED area={r['area']:.3f} bounds={tuple(round(x,2) for x in r['poly'].bounds)}")
        continue
    u = lb.get('unit'); t = lb['type']
    fc = r['poly'].boundary.intersection(facade_band).length
    r['facade'] = fc
    print(f"u{u} {t:10s} {r['area']:7.2f}  facade={fc:.2f}")
    if u is not None:
        counts[u][t] = counts[u].get(t, 0) + 1
        if t != 'balcony': net[u] += r['area']
    if t in ('living', 'bedroom') and fc < 1.0:
        problems.append(f"u{u} {t} facade {fc:.2f}")
    if t == 'bedroom' and r['area'] < 10: problems.append(f"u{u} bedroom {r['area']:.2f}")
    if t == 'living' and r['area'] < 16: problems.append(f"u{u} living {r['area']:.2f}")

for u in (0, 1):
    d = net[u] - TARGET[u]
    print(f"unit {u}: net={net[u]:.2f} target={TARGET[u]} ({100*d/TARGET[u]:+.2f}%) counts={counts[u]}")
    if abs(d) > 0.05 * TARGET[u]: problems.append(f"unit {u} area {d:+.2f}")
    if counts[u].get('living', 0) + counts[u].get('bedroom', 0) != ROOMS[u] - 0.5:
        problems.append(f"unit {u} room count")
    if counts[u].get('kitchen', 0) != 1: problems.append(f"unit {u} kitchen")

# labels clear of walls
for Lb in J['labels']:
    pt = Point(Lb['at'])
    if not interior.contains(pt):
        problems.append(f"label {Lb['at']} outside interior")
    for w in J['walls']:
        if w['thickness'] > 0 and LineString(w['path']).distance(pt) < w['thickness'] / 2:
            problems.append(f"label {Lb['at']} inside wall")

# demising
for i in range(len(rooms)):
    for j in range(i + 1, len(rooms)):
        a, b = rooms[i], rooms[j]
        if not a['lab'] or not b['lab']: continue
        ua, ub = a['lab'].get('unit'), b['lab'].get('unit')
        if ua is None or ub is None or ua == ub: continue
        if a['poly'].distance(b['poly']) < 0.09:
            problems.append(f"demising u{ua}/{ub}")
for r in rooms:
    if not r['lab'] or r['lab'].get('unit') is None: continue
    for c, cd in zip(CORES, D['cores']):
        if r['poly'].distance(c) < 0.05:
            problems.append(f"u{r['lab']['unit']} {r['lab']['type']} touches {cd['type']}")

def wall_at(p):
    best = None
    for w in J['walls']:
        ls = LineString(w['path']); d = ls.distance(Point(p))
        tol = (w['thickness'] / 2 if w['thickness'] > 0 else 0) + 0.02
        if d <= tol:
            cs = list(ls.coords); bd = 1e9; seg = None
            for k in range(len(cs) - 1):
                s = LineString([cs[k], cs[k + 1]]); dd = s.distance(Point(p))
                if dd < bd: bd = dd; seg = (cs[k], cs[k + 1])
            dr = np.array(seg[1]) - np.array(seg[0]); dr /= np.linalg.norm(dr)
            if best is None or d < best[0]: best = (d, w, dr)
    return best

def room_at(p):
    for i, r in enumerate(rooms):
        if r['poly'].contains(Point(p)): return i
    return None

adj = {i: set() for i in range(len(rooms))}
for w in J['walls']:
    if w['thickness'] <= 0:
        ls = LineString(w['path']); dr = np.array(ls.coords[-1]) - np.array(ls.coords[0]); dr /= np.linalg.norm(dr)
        n = np.array([-dr[1], dr[0]])
        for tt in np.linspace(0.15, ls.length - 0.15, 12):
            p = np.array(ls.coords[0]) + dr * tt
            a = room_at(p + n * 0.02); b = room_at(p - n * 0.02)
            if a is not None and b is not None and a != b: adj[a].add(b); adj[b].add(a)

print('=== doors ===')
for dr_ in J['doors']:
    p = dr_['at']; wid = dr_['width']; kind = dr_['kind']
    wi = wall_at(p)
    if wi is None: problems.append(f"door {p} not on wall"); continue
    _, w, dr = wi; n = np.array([-dr[1], dr[0]])
    off = (w['thickness'] / 2 if w['thickness'] > 0 else 0) + 0.06
    a = room_at(np.array(p) + n * off); b = room_at(np.array(p) - n * off)
    if a is None or b is None: problems.append(f"door {p} side missing"); continue
    adj[a].add(b); adj[b].add(a)
    for s in np.linspace(-wid / 2 + 0.03, wid / 2 - 0.03, 9):
        q = np.array(p) + dr * s
        if room_at(q + n * off) != a or room_at(q - n * off) != b:
            problems.append(f"door {p} clipped"); break
    if kind == 'entrance' and wid < 0.9: problems.append(f"entrance {p} narrow")
    la = rooms[a]['lab']; lb = rooms[b]['lab']
    if kind == 'entrance':
        ua = la.get('unit') if la else None; ub = lb.get('unit') if lb else None
        if not ((ua is None) != (ub is None)): problems.append(f"entrance {p} not pub<->unit")
    print(f"door {p} {wid} {kind}: {la['type'] if la else '?'}/{la.get('unit') if la else '-'} <-> {lb['type'] if lb else '?'}/{lb.get('unit') if lb else '-'}")

pub = [i for i, r in enumerate(rooms) if r['lab'] and r['lab']['type'] == 'corridor' and r['lab'].get('unit') is None]
seen = set(pub); stack = list(pub)
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
for i, r in enumerate(rooms):
    if r['lab'] and i not in seen: problems.append(f"unreachable u{r['lab'].get('unit')} {r['lab']['type']}")
for i in pub:
    for c, cd in zip(CORES, D['cores']):
        if cd['type'] == 'staircase' and rooms[i]['poly'].distance(c) < 0.02:
            print('corridor touches staircase OK; corridor bounds', tuple(round(x,2) for x in rooms[i]['poly'].bounds))

print('=== PROBLEMS ===')
print('NONE' if not problems else '\n'.join(' - ' + p for p in problems))
