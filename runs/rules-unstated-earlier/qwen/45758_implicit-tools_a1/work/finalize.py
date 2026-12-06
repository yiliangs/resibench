import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from local import to_global, data
from design import walls, labels, doors

SH = np.array([3.04, -6.93])
def G(p):
    return to_global(np.array(p, dtype=float) - SH)
def r2(p):
    return [round(float(v), 2) for v in p]

F = 0.30
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
facade_band = outline.difference(outline.buffer(-F))
core_solid = unary_union(cores)

gwalls = [dict(path=[r2(G(p)) for p in w['path']], thickness=w['thickness']) for w in walls]
glabels = [dict(at=r2(G(l['at'])), type=l['type'], **({'unit': l['unit']} if 'unit' in l else {})) for l in labels]
gdoors = [dict(at=r2(G(d['at'])), width=d['width'], kind=d['kind']) for d in doors]

# build free rooms in global coords
bands = [facade_band, core_solid]
zero = []
for w in gwalls:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2))
    else:
        zero.append(LineString(w['path']))
solid = unary_union(bands)
free = outline.difference(solid)
parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
for ln in zero:
    nxt = []
    for p in parts:
        if p.intersects(ln):
            try:
                nxt.extend([g for g in split(p, ln).geoms if g.area > 1e-6])
            except Exception:
                nxt.append(p)
        else:
            nxt.append(p)
    parts = nxt
rooms = [p for p in parts if p.area >= 0.05]

def room_at(pt):
    for i, r in enumerate(rooms):
        if r.contains(Point(pt)):
            return i
    return None

# label validation + areas
print('=== GLOBAL validation ===')
unit_tot = {}
lab_room = {}
ok = True
for l in glabels:
    i = room_at(l['at'])
    if i is None:
        print('LABEL IN WALL/VOID:', l); ok = False; continue
    lab_room[i] = l
    u = l.get('unit')
    a = rooms[i].area
    print(f"unit={u} {l['type']:10s} {a:6.2f}")
    if u is not None and l['type'] != 'balcony':
        unit_tot[u] = unit_tot.get(u, 0) + a
print('net totals:', {k: round(v, 2) for k, v in sorted(unit_tot.items())}, 'targets 57/83/82')

# door-on-wall check + connectivity graph
import collections
adj = collections.defaultdict(set)
def wall_dir(pt):
    best = None
    for w in gwalls:
        if w['thickness'] <= 0:
            continue
        ls = LineString(w['path'])
        d = ls.distance(Point(pt))
        if d <= w['thickness']/2 + 0.02:
            # direction from nearest segment
            coords = w['path']
            for a, b in zip(coords[:-1], coords[1:]):
                seg = LineString([a, b])
                if seg.distance(Point(pt)) <= w['thickness']/2 + 0.02:
                    v = np.array(b) - np.array(a); v = v/np.linalg.norm(v)
                    return v, w['thickness']
    return None, None

for d in gdoors:
    v, t = wall_dir(d['at'])
    if v is None:
        print('DOOR NOT ON WALL:', d); ok = False; continue
    n = np.array([-v[1], v[0]])
    off = t/2 + 0.06
    p1 = np.array(d['at']) + n*off
    p2 = np.array(d['at']) - n*off
    a, b = room_at(p1), room_at(p2)
    if a is not None and b is not None:
        adj[a].add(b); adj[b].add(a)

# open-plan adjacencies across zero-thickness walls
for w in gwalls:
    if w['thickness'] != 0:
        continue
    coords = w['path']
    for a, b in zip(coords[:-1], coords[1:]):
        a = np.array(a); b = np.array(b)
        v = b - a; L = np.linalg.norm(v); v = v/L
        n = np.array([-v[1], v[0]])
        for s in np.linspace(0.1, L-0.1, max(2, int(L/0.3))):
            c = a + v*s
            ra, rb = room_at(c + n*0.05), room_at(c - n*0.05)
            if ra is not None and rb is not None and ra != rb:
                adj[ra].add(rb); adj[rb].add(ra)

# BFS from public corridor
start = None
for i, l in lab_room.items():
    if l['type'] == 'corridor' and 'unit' not in l and rooms[i].area > 15:
        start = i; break
seen = {start}; stack = [start]
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y); stack.append(y)
print('public corridor room idx', start, 'area', round(rooms[start].area, 2))
unreach = []
for i, l in lab_room.items():
    if i not in seen:
        unreach.append((l, round(rooms[i].area, 2)))
print('unreachable labeled rooms:', unreach)
if unreach: ok = False

# entrance check: each unit has an entrance door linking corridor to a unit room
for u in range(3):
    found = False
    for d in gdoors:
        if d['kind'] != 'entrance':
            continue
        v, t = wall_dir(d['at'])
        if v is None: continue
        n = np.array([-v[1], v[0]]); off = t/2 + 0.06
        a, b = room_at(np.array(d['at'])+n*off), room_at(np.array(d['at'])-n*off)
        us = set()
        for x in (a, b):
            if x in lab_room and 'unit' in lab_room[x]:
                us.add(lab_room[x]['unit'])
        if u in us and (a == start or b == start):
            found = True
    print(f'unit {u} entrance from public corridor: {found}')
    if not found: ok = False

# daylight: habitable rooms must touch the facade band
print('=== facade contact (habitable rooms) ===')
for i, l in lab_room.items():
    if l['type'] in ('living', 'bedroom', 'kitchen', 'dining'):
        shared = rooms[i].boundary.intersection(facade_band).length
        habitable = l['type'] in ('living', 'bedroom')
        flag = 'OK' if shared > 0.8 else ('NO WINDOW' if habitable else 'internal/open')
        if habitable and shared <= 0.8: ok = False
        print(f"unit={l.get('unit')} {l['type']:8s} facade_edge={shared:5.2f} {flag}")

print('VALID' if ok else 'PROBLEMS FOUND')

out = dict(facade=F, walls=gwalls, labels=glabels, doors=gdoors)
with open('/home/agent/work/layout.json', 'w') as f:
    json.dump(out, f, separators=(',', ':'))
print('wrote layout.json')
