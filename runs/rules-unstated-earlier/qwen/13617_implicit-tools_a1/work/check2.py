import math
from shapely.geometry import Point, LineString
import gen
from geom import DATA

net, polys, assigned, obs = gen.check()
cores = gen.cores
nodes = [('space', i) for i in range(len(polys))] + [('core', i) for i in range(len(cores))]

def find_node(pt):
    P = Point(pt)
    for i, poly in enumerate(polys):
        if poly.contains(P):
            return ('space', i)
    for i, c in enumerate(cores):
        if c.contains(P):
            return ('core', i)
    return None

adj = {n: set() for n in nodes}
door_info = []
for (pt, w, kind) in gen.doors:
    # find wall
    best = None
    for path, t in gen.walls:
        ls = LineString(path)
        d = ls.distance(Point(pt))
        if d <= t/2 + 0.06:
            # tangent via nearest segment
            proj = ls.interpolate(ls.project(Point(pt)))
            eps = 0.05
            a = ls.interpolate(max(0, ls.project(Point(pt))-eps))
            b = ls.interpolate(min(ls.length, ls.project(Point(pt))+eps))
            tx, ty = b.x-a.x, b.y-a.y
            L = math.hypot(tx, ty) or 1
            nx, ny = -ty/L, tx/L
            off = t/2 + 0.2
            n1 = find_node((pt[0]+nx*off, pt[1]+ny*off))
            n2 = find_node((pt[0]-nx*off, pt[1]-ny*off))
            best = (n1, n2, t)
            break
    if best is None:
        print('DOOR NOT ON WALL', pt, kind)
        continue
    n1, n2, t = best
    if n1 is None or n2 is None:
        print('DOOR SIDE MISSING', pt, kind, n1, n2)
        continue
    if n1 == n2:
        print('DOOR SAME SPACE', pt, kind, n1)
        continue
    adj[n1].add(n2); adj[n2].add(n1)
    door_info.append((pt, kind, n1, n2))

# label lookup
def space_label(n):
    if n[0] == 'core':
        return ('core', None)
    return assigned[n[1]]

# connectivity per unit
from collections import deque
def comp(start):
    seen = {start}; q = deque([start])
    while q:
        x = q.popleft()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); q.append(y)
    return seen

print('\nCONNECTIVITY:')
targets = {p['unit_index']: p['net_area'] for p in DATA['programme']}
for u in sorted(targets):
    usp = [('space', i) for i, a in enumerate(assigned) if a and a[1] == u]
    # entrance doors touching this unit
    ent = [di for di in door_info if di[1] == 'entrance' and
           (space_label(di[2]) == ('corridor', u) or space_label(di[3]) == ('corridor', u)
            or (space_label(di[2])[1] == u) or (space_label(di[3])[1] == u))]
    if not ent:
        print(f'  unit{u}: NO ENTRANCE DOOR')
        continue
    start = ent[0][2] if space_label(ent[0][2])[1] == u else ent[0][3]
    c = comp(start)
    missing = [space_label(s) for s in usp if s not in c]
    stair = [di for di in ent if di[2][0] == 'core' or di[3][0] == 'core']
    print(f'  unit{u}: rooms={len(usp)} unreachable={missing} entrance_to_stair={bool(stair)}')

# public corridor / unused
print('\ncores reachable from each stair:')
for i, c in enumerate(cores):
    cc = comp(('core', i))
    units = sorted({space_label(n)[1] for n in cc if space_label(n)[1] is not None})
    print(f'  core{i}: units {units}')
