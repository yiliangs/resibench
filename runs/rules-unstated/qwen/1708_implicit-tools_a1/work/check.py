import design as d
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import json

m = d.build()
regions, res, used, free, wu = d.evaluate(m)
# map region index -> label
lab_of = {}
for lab, idx, a in res:
    if idx is not None:
        lab_of.setdefault(idx, lab)

# door on wall check
wall_lines = [(LineString(w['path']), w['thickness']) for w in m['walls']]
for dr in m['doors']:
    p = Point(dr['at'])
    on = any(ls.distance(p) <= t/2 + 0.03 for ls, t in wall_lines)
    if not on:
        print('DOOR OFF WALL', dr)

# adjacency via doors: regions touching door point
adj = {i: set() for i in range(len(regions))}
for dr in m['doors']:
    p = Point(dr['at'])
    near = [i for i, r in enumerate(regions) if r.exterior.distance(p) <= dr['width']/2 + 0.15]
    for i in near:
        for j in near:
            if i != j:
                adj[i].add(j)

# public corridor regions (label corridor no unit)
pub = [i for i, lab in lab_of.items() if lab['type'] == 'corridor' and 'unit' not in lab]
# stair core adjacency: doors to stair connect corridor regions; treat pub as source
# stair hub: doors touching stair boundary connect their regions to a virtual stair node
from geom import CORES
stair_node = 'STAIR'
adj[stair_node] = set()
for dr in m['doors']:
    p = Point(dr['at'])
    if any(p.distance(cp.boundary) <= dr['width']/2 + 0.25 for cp in CORES):
        near = [i for i, r in enumerate(regions) if r.exterior.distance(p) <= dr['width']/2 + 0.15]
        for i in near:
            adj[i].add(stair_node); adj[stair_node].add(i)
seen = set(pub); stack = list(pub)
while stack:
    x = stack.pop()
    for y in adj.get(x, ()):
        if y not in seen:
            seen.add(y); stack.append(y)
print('public regions', pub)
unreach = []
for i, lab in lab_of.items():
    if i not in seen:
        unreach.append((lab['type'], lab.get('unit'), round(regions[i].area,2)))
print('UNREACHABLE rooms:', unreach)

# coverage
from geom import OUT, CORES
facade_band = OUT.difference(OUT.buffer(-d.FACADE))
covered = unary_union([free, wu, unary_union(CORES), facade_band])
print('coverage %', round(covered.area/OUT.area*100, 2))
# room counts
from collections import Counter
cnt = {}
for lab, idx, a in res:
    u = lab.get('unit')
    if u is not None and idx is not None:
        cnt.setdefault(u, Counter())[lab['type']] += 1
print('room counts', {k: dict(v) for k, v in cnt.items()})
print('max wall thickness', max(w['thickness'] for w in m['walls']), 'facade', m['facade'])
