import math
from collections import defaultdict
from shapely.geometry import Point
from shapely.ops import unary_union
import design as D
from design import ROOMS, WALLS, DOORS, wall_poly, build, core_u, poly_uv

polys, facade = build(cut_doors=True)
lab = {}
for unit, typ, u0, v0, u1, v1 in ROOMS:
    c = Point((u0+u1)/2, (v0+v1)/2)
    hits = [i for i,p in enumerate(polys) if p.contains(c)]
    if len(hits)==1 and hits[0] not in lab:
        lab[hits[0]] = (unit, typ)
spaces = [(i, lab[i][0], lab[i][1], polys[i]) for i in lab]

# adjacency via touching (door or open edge)
n = len(spaces)
adj = defaultdict(set)
for a in range(n):
    for b in range(a+1, n):
        d = spaces[a][3].distance(spaces[b][3])
        if d < 0.05:
            adj[a].add(b); adj[b].add(a)

def comp(start, same_unit=True):
    seen = {start}; stack=[start]
    su = spaces[start][1]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if same_unit and spaces[y][1] != su: continue
            if y not in seen:
                seen.add(y); stack.append(y)
    return seen

print('=== connectivity per unit ===')
for u in (0,1):
    idxs = [k for k,s in enumerate(spaces) if s[1]==u]
    comps = []
    rem = set(idxs)
    while rem:
        s = next(iter(rem)); c = comp(s); comps.append(c); rem -= c
    print(f'unit{u}: {len(comps)} component(s)')
    for c in comps:
        print('   ', [f'{spaces[k][2]}' for k in c])

print('=== contacts (no wall) ===')
pub = [s[3] for s in spaces if s[1] is None]
pubu = unary_union(pub) if pub else None
for u in (0,1):
    up = unary_union([s[3] for s in spaces if s[1]==u])
    dc = up.distance(core_u)
    print(f'unit{u} -> cores dist {dc:.3f}')
    if pubu: print(f'unit{u} -> public corridor dist {up.distance(pubu):.3f}')
u0 = unary_union([s[3] for s in spaces if s[1]==0])
u1 = unary_union([s[3] for s in spaces if s[1]==1])
print('unit0 -> unit1 dist %.3f' % u0.distance(u1))
# public corridor to staircase
stair = [g for t,g in D.cores_uv if t=='staircase'][0]
if pubu: print('public corridor -> staircase dist %.3f' % pubu.distance(stair))
