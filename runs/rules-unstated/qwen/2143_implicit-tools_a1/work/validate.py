import json, math
import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from engine import OUT, CORES, room_polys, data, w
import layout as L

FAC = 0.28
comps, fb, wu, cu = room_polys(L.WL, L.DL, FAC)
comps = sorted(comps, key=lambda g: -g.area)

def comp_at(p):
    for i, g in enumerate(comps):
        if g.covers(Point(p)): return i
    return None

def core_at(p):
    for i, c in enumerate(CORES):
        if c.covers(Point(p)): return i
    return None

# label -> comp
lab_comp = {}
for l in L.LL:
    lab_comp[(l['type'], l.get('unit'), tuple(l['at']))] = comp_at(l['at'])

print('=== label placement ===')
bad = 0
for l in L.LL:
    p = Point(l['at'])
    if wu.covers(p) or fb.covers(p) or cu.covers(p):
        print('LABEL IN WALL/CORE:', l); bad += 1
    if comp_at(l['at']) is None:
        print('LABEL NOT IN ANY ROOM:', l); bad += 1
print('bad labels:', bad)

print('=== doors ===')
edges = []
for d in L.DL:
    p = Point(d['at'])
    best = None; bd = 1e9
    for wl in L.WL:
        if wl['thickness'] <= 0: continue
        ls = LineString(wl['path'])
        dist = ls.distance(p)
        if dist < wl['thickness']/2 + 0.03 and dist < bd:
            best = wl; bd = dist
    if best is None:
        print('DOOR NOT IN WALL:', d); continue
    ls = LineString(best['path'])
    t = ls.project(p)
    a = np.array(ls.interpolate(max(0, t-0.01)).coords[0])
    b = np.array(ls.interpolate(min(ls.length, t+0.01)).coords[0])
    dirv = b - a; dirv /= np.linalg.norm(dirv)
    n = np.array([-dirv[1], dirv[0]])
    off = best['thickness']/2 + 0.06
    pa = np.array(d['at']) + n*off
    pb = np.array(d['at']) - n*off
    ca, cb = comp_at(pa), comp_at(pb)
    ka = 'core' if core_at(pa) is not None else ca
    kb = 'core' if core_at(pb) is not None else cb
    edges.append((d, ka, kb))
    if ca is None and core_at(pa) is None: print('door side A not in room:', d, pa)
    if cb is None and core_at(pb) is None: print('door side B not in room:', d, pb)

# build graph over comps
from collections import defaultdict, deque
adj = defaultdict(set)
for d, ka, kb in edges:
    if isinstance(ka, int) and isinstance(kb, int):
        adj[ka].add(kb); adj[kb].add(ka)

print('=== unit connectivity ===')
for unit in range(4):
    rooms = [i for i, g in enumerate(comps) if any(l.get('unit') == unit and comp_at(l['at']) == i for l in L.LL)]
    ent = [ (d,ka,kb) for d,ka,kb in edges if d['kind']=='entrance' ]
    # entrance for this unit: the comp on one side must be a unit room
    start = None; public_ok = False
    for d, ka, kb in ent:
        if isinstance(ka,int) and ka in rooms:
            start = ka
            other = kb
        elif isinstance(kb,int) and kb in rooms:
            start = kb
            other = ka
        else:
            continue
        # other side public?
        if other == 'core':
            public_ok = True
        elif isinstance(other,int):
            if any(l.get('unit') is None and comp_at(l['at'])==other for l in L.LL):
                public_ok = True
        break
    if start is None:
        print('unit', unit, 'NO ENTRANCE'); continue
    seen = {start}; q = deque([start])
    while q:
        x = q.popleft()
        for y in adj[x]:
            if y not in seen and y in rooms:
                seen.add(y); q.append(y)
    missing = [i for i in rooms if i not in seen]
    print('unit', unit, 'rooms', len(rooms), 'reachable', len(seen), 'entrance->public', public_ok,
          'MISSING', [(round(comps[i].area,2), [l['type'] for l in L.LL if comp_at(l['at'])==i]) for i in missing])

print('=== cores clear of rooms/walls overlap ===')
# walls may touch cores but rooms must not overlap cores
for i,g in enumerate(comps):
    ov = g.intersection(cu).area
    if ov > 0.01: print('room overlaps core', i, round(ov,3))
print('max wall thickness', max(x['thickness'] for x in L.WL))
print('facade', FAC)
ua = {}
for l in L.LL:
    i = comp_at(l['at'])
    if l.get('unit') is not None and l['type']!='balcony' and i is not None:
        ua[l['unit']] = ua.get(l['unit'],0)+comps[i].area
print('net areas', {k:round(v,2) for k,v in sorted(ua.items())})
unl = sum(g.area for i,g in enumerate(comps) if not any(comp_at(l['at'])==i for l in L.LL))
print('coverage %.4f' % (1-unl/OUT.area))
