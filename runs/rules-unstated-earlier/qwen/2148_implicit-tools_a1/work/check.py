import design
from engine import simulate, ROUT, RCORES
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import math

walls, labels, doors = design.walls, design.labels, design.doors
FAC = 0.3
assigned, polys, units, public, unl = simulate(walls, labels, doors, FAC, verbose=True)

# map label -> polygon index
lab2poly = {}
for lab, hit, area in assigned:
    lab2poly[id(lab)] = hit

# build solids to test door adjacency: a door connects polygons touching its point
def door_polys(pt):
    p = Point(pt)
    res = []
    for i, q in enumerate(polys):
        if q.distance(p) < 0.2:   # within wall half-thickness vicinity
            res.append(i)
    return res

# adjacency via doors
from collections import defaultdict, deque
adj = defaultdict(set)
for d in doors:
    ps = door_polys(d['at'])
    for a in ps:
        for b in ps:
            if a != b:
                adj[a].add(b); adj[b].add(a)

# unit entrance polygons
ent = {}
for d in doors:
    if d['kind'] == 'entrance':
        ps = door_polys(d['at'])
        ent[d['at'][0], d['at'][1]] = ps

# For each unit, check all its room polygons connect to an entrance-adjacent unit polygon
def reachable(start_set):
    seen = set(start_set); dq = deque(start_set)
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); dq.append(y)
    return seen

print('\n--- connectivity ---')
# gather unit polys
unit_polys = defaultdict(set)
for lab, hit, area in assigned:
    u = lab.get('unit')
    if u is not None and hit is not None:
        unit_polys[u].add(hit)
public_polys = set()
for lab, hit, area in assigned:
    if lab.get('unit') is None and hit is not None:
        public_polys.add(hit)

for u in sorted(unit_polys):
    # entrance polys belonging to this unit
    seeds = set()
    for d in doors:
        if d['kind'] != 'entrance': continue
        ps = door_polys(d['at'])
        up = [p for p in ps if p in unit_polys[u]]
        if up: seeds.update(up)
    reach = reachable(seeds)
    missing = unit_polys[u] - reach
    print(f'unit {u}: rooms={len(unit_polys[u])}, entrance_seeds={len(seeds)}, unreachable={len(missing)}')
    if missing:
        for m in missing:
            labs = [l['type'] for l,h,a in assigned if h==m]
            print('   unreachable poly', m, labs, 'area=%.1f'%polys[m].area)

# public connectivity to stairs
print('public polys:', len(public_polys))
# stair core adjacency: public polygon touching a staircase
for t, core in RCORES:
    if t != 'staircase': continue
    touch = [i for i in public_polys if polys[i].distance(core) < 0.2]
    print('staircase touches public polys:', touch)
