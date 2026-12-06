import full, build as B
from shapely.geometry import Point, LineString
import math

F, X12 = 0.27, 16.9
W, L, D = full.full(F, X12, 24.6)
spaces, rep, ua, ov, interior, wu, ovd = B.build(W, L, D, F)

# index spaces and cores as nodes
nodes = []  # (kind, unit, geom, label)
for sp in spaces:
    lab = next((l for l in L if sp.contains(Point(l['at']))), None)
    nodes.append(('space', lab.get('unit') if lab else None, sp, lab))
for i, (t, c) in enumerate(B.cores_f):
    nodes.append(('core', None, c, {'type': t}))

def node_at(pt):
    for idx, (k, u, g, lab) in enumerate(nodes):
        if g.contains(Point(pt)):
            return idx
    return None

# wall lookup for door orientation
def wall_dir(p):
    best = None
    for wl in W:
        if wl['thickness'] <= 0:
            continue
        ls = LineString(wl['path'])
        d = ls.distance(Point(p))
        if d <= wl['thickness']/2 + 0.02:
            # direction near p
            pts = wl['path']
            for a, b in zip(pts, pts[1:]):
                seg = LineString([a, b])
                if seg.distance(Point(p)) < wl['thickness']/2 + 0.05:
                    dx, dy = b[0]-a[0], b[1]-a[1]
                    n = math.hypot(dx, dy)
                    return (dx/n, dy/n), wl['thickness']
    return None, None

import collections
adj = collections.defaultdict(set)
door_issues = []
for d in D:
    p = d['at']
    dirv, t = wall_dir(p)
    if dirv is None:
        door_issues.append(('NO WALL', p, d['kind']))
        continue
    nx, ny = -dirv[1], dirv[0]
    off = t/2 + 0.08
    a = node_at((p[0]+nx*off, p[1]+ny*off))
    b = node_at((p[0]-nx*off, p[1]-ny*off))
    if a is None or b is None:
        door_issues.append(('SIDE MISSING', p, d['kind'], a, b))
        continue
    adj[a].add(b); adj[b].add(a)

# reachability from each entrance
def reachable(start):
    seen = {start}; stack = [start]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    return seen

print('=== door issues ===')
for x in door_issues:
    print(x)
print('=== unit connectivity ===')
for u in range(4):
    # entrance node = unit space touching an entrance door
    ent = [d for d in D if d['kind'] == 'entrance']
    unit_nodes = [i for i, (k, un, g, lab) in enumerate(nodes) if k == 'space' and un == u]
    # find entrance that connects to this unit
    ok = False
    for d in ent:
        p = d['at']; dirv, t = wall_dir(p)
        if not dirv: continue
        nx, ny = -dirv[1], dirv[0]; off = t/2+0.08
        a = node_at((p[0]+nx*off, p[1]+ny*off)); b = node_at((p[0]-nx*off, p[1]-ny*off))
        sides = {a, b}
        if sides & set(unit_nodes):
            reach = reachable(a) | reachable(b)
            missing = [i for i in unit_nodes if i not in reach]
            # public access: reached node that is core staircase or public corridor
            pub = [i for i in reach if (nodes[i][0]=='core' and nodes[i][3]['type']=='staircase') or (nodes[i][0]=='space' and nodes[i][1] is None and nodes[i][3] and nodes[i][3]['type']=='corridor')]
            print(f'unit {u}: rooms={len(unit_nodes)} missing={[nodes[i][3] for i in missing]} public_access={len(pub)>0}')
            ok = True
            break
    if not ok:
        print(f'unit {u}: NO ENTRANCE FOUND')
print('areas', {k: round(v, 2) for k, v in sorted(ua.items())})
print('overlap', round(ov, 4))
