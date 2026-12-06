import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from frame import *
import build as B

obj = json.load(open('/home/agent/work/layout.json'))
res = B.evaluate(obj, verbose=False)
spaces = [(l, p) for l, p in res if l is not None]
unlab = [p for l, p in res if l is None]

FAC = obj['facade']
inner = OUT.buffer(-FAC)
thick = [LineString(w['path']).buffer(w['thickness']/2.0, cap_style=2)
         for w in obj['walls'] if w['thickness'] > 0]
zero = [LineString(w['path']) for w in obj['walls'] if w['thickness'] == 0]
SOLID = unary_union(thick + [CORE_U])

print('== basic ==')
print('spaces', len(spaces), 'unlabeled', [(round(p.area,2)) for p in unlab])

# labels clear of walls / facade
print('== label validity ==')
for l in obj['labels']:
    q = Point(l['at'])
    if not inner.contains(q):
        print('  LABEL in facade/outside:', l)
    if SOLID.contains(q):
        print('  LABEL inside solid:', l)
    for z in zero:
        if z.distance(q) < 0.03:
            print('  LABEL on zero wall:', l)

# core clearance: no room may overlap a core
print('== core overlap ==')
for l, p in spaces:
    ov = p.intersection(CORE_U).area
    if ov > 1e-6:
        print('  OVERLAP', l, ov)

# rooms must not stick outside outline
for l, p in spaces:
    if p.difference(OUT).area > 1e-6:
        print('  OUTSIDE OUTLINE', l)

# ---- door adjacency ----
def space_at(q):
    for i, (l, p) in enumerate(spaces):
        if p.contains(q):
            return i
    return None

def wall_at(q):
    best = None
    for w in obj['walls']:
        ls = LineString(w['path'])
        d = ls.distance(q)
        if d < 0.06 and (best is None or d < best[0]):
            best = (d, w, ls)
    return best

print('== doors ==')
edges = set()
door_ok = True
for d in obj['doors']:
    q = Point(d['at'])
    wa = wall_at(q)
    if wa is None:
        print('  DOOR not on a wall:', d)
        door_ok = False
        continue
    _, w, ls = wa
    # local direction
    coords = list(ls.coords)
    best = None
    for i in range(len(coords)-1):
        seg = LineString([coords[i], coords[i+1]])
        dd = seg.distance(q)
        if best is None or dd < best[0]:
            best = (dd, coords[i], coords[i+1])
    (ax, ay), (bx, by) = best[1], best[2]
    L = math.hypot(bx-ax, by-ay)
    ux, uy = (bx-ax)/L, (by-ay)/L
    nx, ny = -uy, ux
    off = w['thickness']/2.0 + 0.05
    p1 = Point(q.x+nx*off, q.y+ny*off)
    p2 = Point(q.x-nx*off, q.y-ny*off)
    i1, i2 = space_at(p1), space_at(p2)
    if i1 is None or i2 is None:
        # maybe door opens onto a core (staircase)
        c1 = CORE_U.contains(p1)
        c2 = CORE_U.contains(p2)
        if (i1 is None and c1) or (i2 is None and c2):
            j = i1 if i2 is None else i2
            print(f"  door {d['kind']} -> CORE  from {spaces[j][0]}")
            edges.add(('core', j))
            edges.add((j, 'core'))
            continue
        print('  DOOR sides not found:', d, i1, i2)
        door_ok = False
        continue
    if i1 == i2:
        print('  DOOR same space both sides:', d, spaces[i1][0])
        door_ok = False
        continue
    edges.add((i1, i2)); edges.add((i2, i1))
    u1 = spaces[i1][0].get('unit'); u2 = spaces[i2][0].get('unit')
    if d['kind'] == 'entrance' and u1 is not None and u2 is not None:
        print('  ENTRANCE between two units!', d)
    if d['kind'] == 'room' and u1 != u2:
        print('  ROOM door between different units!', d, spaces[i1][0], spaces[i2][0])

# zero-thickness walls = open connections
for z in zero:
    n = 40
    hits = set()
    for k in range(n+1):
        q = z.interpolate(k/n, normalized=True)
        coords = list(z.coords)
        # direction
        acc = 0
        for i in range(len(coords)-1):
            seg = LineString([coords[i], coords[i+1]])
            if acc+seg.length >= k/n*z.length or i == len(coords)-2:
                ax, ay = coords[i]; bx, by = coords[i+1]
                break
            acc += seg.length
        L = math.hypot(bx-ax, by-ay)
        nx, ny = -(by-ay)/L, (bx-ax)/L
        for s in (0.03, -0.03):
            j = space_at(Point(q.x+nx*s, q.y+ny*s))
            if j is not None:
                hits.add(j)
    hits = list(hits)
    for a in hits:
        for b in hits:
            if a != b:
                edges.add((a, b))
    if len(hits) > 2:
        print('  zero wall touches >2 spaces:', [spaces[h][0] for h in hits])

# ---- connectivity within units ----
print('== unit connectivity ==')
for u in range(DATA['units']):
    idx = [i for i, (l, p) in enumerate(spaces) if l.get('unit') == u]
    seen = {idx[0]}
    stack = [idx[0]]
    while stack:
        x = stack.pop()
        for (a, b) in edges:
            if a == x and isinstance(b, int) and b in idx and b not in seen:
                seen.add(b); stack.append(b)
    if len(seen) != len(idx):
        print('  unit', u, 'DISCONNECTED rooms:',
              [spaces[i][0]['type'] for i in idx if i not in seen])
    ent = [i for i in idx if ('core', i) in edges or
           any(isinstance(b, int) and spaces[b][0].get('unit') is None and (i, b) in edges for b in [y for (x, y) in edges if x == i])]
    if not ent:
        print('  unit', u, 'NO ENTRANCE')

# ---- public corridor reachable from stair core ----
print('== public circulation ==')
pub = [i for i, (l, p) in enumerate(spaces) if l.get('unit') is None]
for i in pub:
    touches_core = p_touch = spaces[i][1].distance(CORE_U) < 0.02
    print('  public space', i, 'area', round(spaces[i][1].area, 2),
          'touches core:', touches_core)

# ---- demising: different units / unit vs core must not touch ----
print('== demising ==')
for i in range(len(spaces)):
    li, pi = spaces[i]
    ui = li.get('unit')
    if ui is not None and pi.distance(CORE_U) < 0.005:
        inter = pi.boundary.intersection(CORE_U.boundary)
        if inter.length > 0.02:
            print('  UNIT touches CORE without wall:', li, 'len', round(inter.length, 3))
    for j in range(i+1, len(spaces)):
        lj, pj = spaces[j]
        uj = lj.get('unit')
        if ui == uj:
            continue
        inter = pi.boundary.intersection(pj.boundary)
        if inter.length > 0.02:
            print('  NO WALL between', li, lj, 'len', round(inter.length, 3))

# ---- daylight: habitable rooms touching the outline ----
print('== facade contact (rot frame) ==')
for l, p in spaces:
    if l['type'] in ('living', 'bedroom', 'kitchen', 'dining'):
        d = p.distance(OUT.boundary)
        touch = p.buffer(0.31).intersection(OUT.boundary).length
        print(f"  u{l.get('unit')} {l['type']:<9} facade_len={touch:5.2f}")

# ---- min room sizes ----
print('== sizes ==')
for l, p in spaces:
    if l['type'] in ('living', 'bedroom') and p.area < 10:
        print('  SMALL', l, round(p.area, 2))
    if l['type'] == 'bathroom' and p.area < 3.0:
        print('  SMALL BATH', l, round(p.area, 2))
print('done')
