import gen, doors
from common import to_ab, to_xy, CORES
from shapely.geometry import Point, Polygon, LineString

polys = [Polygon(r['poly']) for r in gen.ROOMS]
core_ab = [Polygon([to_ab(p) for p in c.exterior.coords]) for c in CORES]
n = len(gen.ROOMS)

def room_at(pt):
    for i, p in enumerate(polys):
        if p.contains(Point(pt)): return i
    return None
def is_core(pt):
    return any(c.contains(Point(pt)) for c in core_ab)

def wall_normal(at):
    p = to_xy(at)
    for a, b, t in gen.WALLS:
        if t <= 0: continue
        ls = LineString([to_xy(a), to_xy(b)])
        if ls.buffer(t/2+0.03, cap_style=2).contains(Point(p)):
            dx, dy = to_xy(b)[0]-to_xy(a)[0], to_xy(b)[1]-to_xy(a)[1]
            L = (dx*dx+dy*dy)**0.5
            return (-dy/L, dx/L)
    return (1, 0)

graph = {i: set() for i in range(n)}
core_link = set()
for at, w, k in doors.doors:
    nx, ny = wall_normal(at)
    p = to_xy(at)
    sides = []
    for s in (0.3, -0.3):
        q = to_ab((p[0]+nx*s, p[1]+ny*s))
        r = room_at(q)
        if r is not None: sides.append(('room', r))
        elif is_core(q): sides.append(('core', None))
        else: sides.append(('ext', None))
    a, b = sides
    if a[0] == 'room' and b[0] == 'room':
        graph[a[1]].add(b[1]); graph[b[1]].add(a[1])
    elif a[0] == 'core' and b[0] == 'room':
        core_link.add(b[1])
    elif b[0] == 'core' and a[0] == 'room':
        core_link.add(a[1])

for i, j in gen.OPEN:
    graph[i].add(j); graph[j].add(i)

seen = set(core_link); stack = list(core_link)
while stack:
    cur = stack.pop()
    for nb in graph[cur]:
        if nb not in seen: seen.add(nb); stack.append(nb)

missing = [(gen.ROOMS[i]['unit'], gen.ROOMS[i]['type']) for i in range(n) if i not in seen]
print('core-linked rooms', len(core_link))
print('unreachable rooms:', missing)
print('ALL REACHABLE' if not missing else 'FAIL')
