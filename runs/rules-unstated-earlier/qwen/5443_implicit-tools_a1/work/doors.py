import json
from shapely.geometry import Polygon, Point, LineString
from common import to_xy, to_ab, CORES, simulate, unit_net
import gen

ROOMS = gen.ROOMS
polys = [Polygon(r['poly']) for r in ROOMS]
core_ab = [Polygon([to_ab(p) for p in c.exterior.coords]) for c in CORES]

def shared_edge(i, j):
    """return midpoint of longest shared boundary segment between rooms i,j (ab)."""
    pi, pj = polys[i], polys[j]
    b = pi.boundary.intersection(pj.boundary)
    if b.is_empty: return None
    segs = []
    if b.geom_type == 'LineString': segs = [b]
    elif b.geom_type == 'MultiLineString': segs = list(b.geoms)
    elif b.geom_type == 'GeometryCollection':
        segs = [g for g in b.geoms if g.geom_type == 'LineString']
    best = None; bl = 0
    for s in segs:
        if s.length > bl: bl = s.length; best = s
    if best is None or bl < 0.55: return None
    m = best.interpolate(0.5, normalized=True)
    return (m.x, m.y), bl

def touches_core(i):
    p = polys[i]; cen = p.representative_point()
    coords = list(p.exterior.coords)
    best = None; bl = 0
    for k in range(len(coords)-1):
        a = coords[k]; b = coords[k+1]
        L = ((b[0]-a[0])**2 + (b[1]-a[1])**2)**0.5
        if L < 0.55: continue
        dx, dy = b[0]-a[0], b[1]-a[1]
        nx, ny = dy/L, -dx/L
        mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
        if (mx+nx*0.1-cen.x)**2 + (my+ny*0.1-cen.y)**2 < (mx-nx*0.1-cen.x)**2 + (my-ny*0.1-cen.y)**2:
            nx, ny = -nx, -ny
        for f in (0.2, 0.35, 0.5, 0.65, 0.8):
            ex, ey = a[0]+dx*f, a[1]+dy*f
            pt = Point(ex+nx*0.12, ey+ny*0.12)
            if any(c.contains(pt) for c in core_ab):
                if L > bl: bl = L; best = (ex, ey)
                break
    return best

# adjacency
n = len(ROOMS)
adj = {i: [] for i in range(n)}
for i in range(n):
    for j in range(i+1, n):
        se = shared_edge(i, j)
        if se:
            adj[i].append((j, se[0])); adj[j].append((i, se[0]))

openset = {tuple(sorted(p)) for p in gen.OPEN}
public_idx = [i for i, r in enumerate(ROOMS) if r['unit'] is None]

doors = []  # (at_ab, width, kind)
def add_door(at, w, k):
    doors.append((at, w, k))

# entrance + internal doors per unit
for u in range(9):
    idxs = [i for i, r in enumerate(ROOMS) if r['unit'] == u]
    # find entrance room: adjacent to public or core (prefer corridors/halls)
    ent = None; ent_at = None; ent_kind = None
    for i in sorted(idxs, key=lambda k: 0 if ROOMS[k]['type'] == 'corridor' else 1):
        for j, at in adj[i]:
            if ROOMS[j]['unit'] is None:
                ent = i; ent_at = at; ent_kind = 'entrance'; break
        if ent is not None: break
        tc = touches_core(i)
        if tc:
            ent = i; ent_at = tc; ent_kind = 'entrance'; break
    if ent is None:
        print('NO ENTRANCE for unit', u); continue
    add_door(ent_at, 0.95, 'entrance')
    # BFS spanning tree over unit rooms
    visited = {ent}
    stack = [ent]
    order = []
    while stack:
        cur = stack.pop(0)
        for j, at in adj[cur]:
            if ROOMS[j]['unit'] != u: continue
            if j in visited: continue
            visited.add(j); stack.append(j); order.append((cur, j, at))
    for cur, j, at in order:
        if tuple(sorted([cur, j])) in openset: continue
        w = 0.7 if (ROOMS[j]['type'] == 'bathroom' or ROOMS[cur]['type'] == 'bathroom') else 0.8
        add_door(at, w, 'room')
    if len(visited) != len(idxs):
        print('unit', u, 'disconnected rooms:', [ROOMS[k]['type'] for k in idxs if k not in visited])

# public corridor -> stair doors
def public_core_door(pubidx):
    tc = touches_core(pubidx)
    if tc: add_door(tc, 0.95, 'room')
for i in public_idx:
    public_core_door(i)

if __name__ == '__main__':
    walls_ab = [([a, b], t) for a, b, t in gen.WALLS]
    _, comps0, _ = simulate(walls_ab, [], doors)
    LABELS = gen.build_labels(comps0)
    res, comps, bar = simulate(walls_ab, LABELS, doors)
    tgt = {0:32,1:66,2:55,3:51,4:51,5:55,6:32,7:49,8:66}
    print('--- unit nets ---')
    for u in range(9):
        print(u, round(unit_net(res, u), 2), 'tgt', tgt[u])
    print('num doors', len(doors))
    # check doors lie on a wall
    from shapely.geometry import Point as P
    bad = 0
    for at, w, k in doors:
        if not bar.contains(P(to_xy(at))):
            bad += 1; print('door not on wall', at, k)
    print('bad doors', bad)
