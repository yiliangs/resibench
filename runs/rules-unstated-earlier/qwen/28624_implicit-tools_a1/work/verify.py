import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from core import *
from plan import walls, FACADE, L, DOORS

TARGET = {0: 94.0, 1: 116.0}
ROOMS = {0: 4.5, 1: 5.5}

interior, parts = build(walls, FACADE)
facade_band = OUT_R.difference(interior).buffer(1e-7)

# assign labels
rooms = []
for p in parts:
    lab = None
    for Lb in L:
        if p.contains(Point(Lb['at_rot'])):
            lab = Lb; break
    rooms.append({'poly': p, 'lab': lab, 'area': p.area})

print('=== rooms ===')
net = {0: 0.0, 1: 0.0}
counts = {0: {}, 1: {}}
problems = []
for r in sorted(rooms, key=lambda r: -r['area']):
    lb = r['lab']
    if lb is None:
        problems.append(f"UNUSED region area={r['area']:.3f} bounds={r['poly'].bounds}")
        continue
    u = lb.get('unit')
    t = lb['type']
    print(f"u{u} {t:10s} {r['area']:7.2f}")
    if u is not None:
        counts[u][t] = counts[u].get(t, 0) + 1
        if t != 'balcony':
            net[u] += r['area']
    # facade contact
    fc = r['poly'].boundary.intersection(facade_band).length
    r['facade'] = fc
    if t in ('living', 'bedroom') and fc < 1.0:
        problems.append(f"u{u} {t} facade contact only {fc:.2f} m")
    if t == 'bedroom' and r['area'] < 10.0:
        problems.append(f"u{u} bedroom small {r['area']:.2f}")
    if t == 'living' and r['area'] < 16.0:
        problems.append(f"u{u} living small {r['area']:.2f}")
    if t == 'kitchen' and r['area'] < 5.0:
        problems.append(f"u{u} kitchen small {r['area']:.2f}")
    if t == 'bathroom' and r['area'] < 1.5:
        problems.append(f"u{u} bathroom small {r['area']:.2f}")

print('=== net areas ===')
for u in (0, 1):
    d = net[u] - TARGET[u]
    print(f"unit {u}: net={net[u]:.2f} target={TARGET[u]} diff={d:+.2f} ({100*d/TARGET[u]:+.1f}%)")
    if abs(d) > 0.05 * TARGET[u]:
        problems.append(f"unit {u} net area off by {d:.2f}")
    nrooms = counts[u].get('living', 0) + counts[u].get('bedroom', 0)
    expect = ROOMS[u] - 0.5
    print(f"   counts={counts[u]}  living+bed={nrooms} expect={expect}")
    if nrooms != expect:
        problems.append(f"unit {u} room count {nrooms} != {expect}")
    if counts[u].get('kitchen', 0) != 1:
        problems.append(f"unit {u} kitchen count != 1")
    if counts[u].get('living', 0) != 1:
        problems.append(f"unit {u} living count != 1")

# demising: different units must not touch; units must not touch cores
print('=== demising ===')
for i in range(len(rooms)):
    for j in range(i + 1, len(rooms)):
        a, b = rooms[i], rooms[j]
        if a['lab'] is None or b['lab'] is None:
            continue
        ua, ub = a['lab'].get('unit'), b['lab'].get('unit')
        if ua is None or ub is None or ua == ub:
            continue
        d = a['poly'].distance(b['poly'])
        if d < 0.09:
            problems.append(f"demising fail u{ua}/{ub} dist={d:.3f}")
for r in rooms:
    if r['lab'] is None or r['lab'].get('unit') is None:
        continue
    for c, cd in zip(CORES_R, D['cores']):
        d = r['poly'].distance(c)
        if d < 0.05:
            problems.append(f"u{r['lab']['unit']} {r['lab']['type']} touches {cd['type']} dist={d:.3f}")

# door graph
def wall_at(p):
    best = None
    for w in walls:
        ls = LineString(w.path)
        d = ls.distance(Point(p))
        tol = (w.t / 2 if w.t > 0 else 0.0) + 0.02
        if d <= tol:
            # local direction
            coords = list(ls.coords)
            bd = 1e9; seg = None
            for k in range(len(coords) - 1):
                s = LineString([coords[k], coords[k + 1]])
                dd = s.distance(Point(p))
                if dd < bd:
                    bd = dd; seg = (coords[k], coords[k + 1])
            dr = np.array(seg[1]) - np.array(seg[0]); dr /= np.linalg.norm(dr)
            if best is None or d < best[0]:
                best = (d, w, dr)
    return best

def room_at(p):
    for idx, r in enumerate(rooms):
        if r['poly'].contains(Point(p)):
            return idx
    return None

adj = {i: set() for i in range(len(rooms))}
# open-plan (zero thickness) adjacency
for w in walls:
    if w.t <= 0:
        ls = LineString(w.path)
        dr = np.array(ls.coords[-1]) - np.array(ls.coords[0]); dr /= np.linalg.norm(dr)
        n = np.array([-dr[1], dr[0]])
        for tt in np.linspace(0.15, ls.length - 0.15, 12):
            p = np.array(ls.coords[0]) + dr * tt
            a = room_at(p + n * 0.02); b = room_at(p - n * 0.02)
            if a is not None and b is not None and a != b:
                adj[a].add(b); adj[b].add(a)

print('=== doors ===')
for (p, wid, kind) in DOORS:
    winfo = wall_at(p)
    if winfo is None:
        problems.append(f"door at {p} not on a wall")
        continue
    _, w, dr = winfo
    n = np.array([-dr[1], dr[0]])
    off = (w.t / 2 if w.t > 0 else 0.0) + 0.06
    a = room_at(np.array(p) + n * off); b = room_at(np.array(p) - n * off)
    if a is None or b is None:
        problems.append(f"door at {p} side missing ({a},{b})")
        continue
    adj[a].add(b); adj[b].add(a)
    # full-width clearance: every point across the opening must join the same two rooms
    for s in np.linspace(-wid / 2 + 0.03, wid / 2 - 0.03, 9):
        q = np.array(p) + dr * s
        aa = room_at(q + n * off); bb = room_at(q - n * off)
        if aa != a or bb != b:
            problems.append(f"door {p} clipped at offset {s:.2f} ({aa},{bb}) vs ({a},{b})")
            break
    if kind == 'entrance' and wid < 0.9:
        problems.append(f"entrance door narrow {wid}")
    if kind == 'room' and wid < 0.75:
        problems.append(f"room door narrow {wid}")
    la = rooms[a]['lab']; lb = rooms[b]['lab']
    na = f"u{la.get('unit')}/{la['type']}" if la else '?'
    nb = f"u{lb.get('unit')}/{lb['type']}" if lb else '?'
    print(f"door {p} w={wid} {kind}: {na} <-> {nb}")
    if kind == 'entrance':
        ua = la.get('unit') if la else None
        ub = lb.get('unit') if lb else None
        if not ((ua is None) != (ub is None)):
            problems.append(f"entrance door {p} does not join public corridor to a unit")

# connectivity from public corridor
pub = [i for i, r in enumerate(rooms) if r['lab'] and r['lab']['type'] == 'corridor' and r['lab'].get('unit') is None]
seen = set(pub); stack = list(pub)
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y); stack.append(y)
for i, r in enumerate(rooms):
    if r['lab'] and i not in seen:
        problems.append(f"unreachable room u{r['lab'].get('unit')} {r['lab']['type']}")

# corridor touches staircase
for i in pub:
    for c, cd in zip(CORES_R, D['cores']):
        if cd['type'] == 'staircase' and rooms[i]['poly'].distance(c) < 0.02:
            print('public corridor touches staircase OK')

print('=== facade contact (habitable) ===')
for r in rooms:
    if r['lab'] and r['lab']['type'] in ('living', 'bedroom', 'kitchen'):
        print(f"u{r['lab'].get('unit')} {r['lab']['type']:9s} facade={r['facade']:.2f} m")

print('=== PROBLEMS ===')
if not problems:
    print('NONE')
for p in problems:
    print(' -', p)
