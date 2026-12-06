import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union
from geom import OUT, CORES_UV, poly_uv

DATA = json.load(open('/home/agent/work/input.json'))
def poly_xy(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
CORES_XY = [(c['type'], poly_xy(c['polygon'])) for c in DATA['cores']]

L = json.load(open('/home/agent/work/layout.json'))
F = L['facade']
INT = OUT.buffer(-F, join_style=2)
FACADE = OUT.difference(INT)
CORE = unary_union([g for t, g in CORES_XY])

def wall_geom(w):
    pts = [tuple(p) for p in w['path']]
    t = w['thickness']
    closed = pts[0] == pts[-1] and len(pts) > 3
    if t == 0:
        return LineString(pts).buffer(0.0005), pts, t
    g = LineString(pts).buffer(t / 2, cap_style=2, join_style=2)
    return g, pts, t

WG = []
for w in L['walls']:
    g, pts, t = wall_geom(w)
    WG.append((g, pts, t))
WALLS = unary_union([g for g, p, t in WG])
CELLS = INT.difference(WALLS).difference(CORE)
cells = list(CELLS.geoms) if hasattr(CELLS, 'geoms') else [CELLS]

def cell_of(pt):
    p = Point(pt)
    for i, c in enumerate(cells):
        if c.contains(p):
            return i
    return None

print('=== limits ===')
print('max wall thickness', max(w['thickness'] for w in L['walls']), 'facade', F)
cov = unary_union([WALLS, CORE, FACADE, unary_union(cells)]).intersection(OUT).area
print('coverage (incl facade band) %.4f' % (cov / OUT.area))
print('coverage (excl facade band) %.4f' % ((cov - FACADE.area) / OUT.area))

print('=== labels / areas ===')
tot = {}
lab_cell = {}
bad = []
for lab in L['labels']:
    pt = lab['at']
    if WALLS.contains(Point(pt)) or FACADE.contains(Point(pt)):
        bad.append(('label in wall/facade', lab))
    i = cell_of(pt)
    if i is None:
        bad.append(('label in no cell', lab)); continue
    if i in lab_cell:
        bad.append(('two labels in one cell', lab, lab_cell[i]))
    lab_cell[i] = lab
    u = lab.get('unit')
    tot[u] = tot.get(u, 0) + cells[i].area
for u in sorted(tot, key=lambda x: (x is None, x)):
    print('unit', u, round(tot[u], 2))
prog = {p['unit_index']: p['net_area'] for p in json.load(open('/home/agent/work/input.json'))['programme']}
for u, a in sorted(tot.items(), key=lambda kv: (kv[0] is None, kv[0])):
    if u is not None:
        print('  unit %d net %.2f target %d  err %+.1f%%' % (u, a, prog[u], 100 * (a - prog[u]) / prog[u]))
unlab = unary_union([c for i, c in enumerate(cells) if i not in lab_cell])
print('unlabelled cell area %.3f' % unlab.area)
for p in (unlab.geoms if hasattr(unlab, 'geoms') else [unlab]):
    if p.area > 0.02:
        print('   void', tuple(round(x, 2) for x in p.bounds), round(p.area, 3))

print('=== cores clear of walls ===')
for t, g in CORES_XY:
    ov = WALLS.intersection(g).area
    if ov > 0.005:
        print('  wall overlaps', t, round(ov, 4), tuple(round(x,2) for x in g.bounds))

print('=== doors ===')
# adjacency graph over cells
parent = list(range(len(cells)))
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]; a = parent[a]
    return a
def union(a, b):
    a, b = find(a), find(b)
    if a != b: parent[a] = b

# open (zero thickness) walls connect their two sides
def sides(pts, t, at=None, width=None):
    # sample along the wall path near 'at'
    ls = LineString(pts)
    if at is None:
        samples = [ls.interpolate(d) for d in [i * ls.length / 40 for i in range(1, 40)]]
        w = 0.0
    else:
        # tangent at nearest point
        d = ls.project(Point(at))
        p0 = ls.interpolate(max(0, d - 0.05)); p1 = ls.interpolate(min(ls.length, d + 0.05))
        tx, ty = p1.x - p0.x, p1.y - p0.y
        n = math.hypot(tx, ty) or 1
        tx, ty = tx / n, ty / n
        nx, ny = -ty, tx
        c = ls.interpolate(d)
        samples = [Point(c.x + tx * s, c.y + ty * s) for s in
                   [(-width / 2 + (k + 0.5) * width / 6) for k in range(6)]]
        off = max(t / 2 + 0.03, 0.04)
        res = []
        for s in samples:
            a = cell_of((s.x + nx * off, s.y + ny * off))
            b = cell_of((s.x - nx * off, s.y - ny * off))
            res.append((a, b))
        return res
    res = []
    for s in samples:
        # normal from local tangent
        d = ls.project(s)
        p0 = ls.interpolate(max(0, d - 0.05)); p1 = ls.interpolate(min(ls.length, d + 0.05))
        tx, ty = p1.x - p0.x, p1.y - p0.y
        n = math.hypot(tx, ty) or 1
        nx, ny = -ty / n, tx / n
        off = max(t / 2 + 0.03, 0.04)
        a = cell_of((s.x + nx * off, s.y + ny * off))
        b = cell_of((s.x - nx * off, s.y - ny * off))
        res.append((a, b))
    return res

for g, pts, t in WG:
    if t == 0:
        for a, b in sides(pts, t):
            if a is not None and b is not None and a != b:
                union(a, b)

door_edges = []
for dr in L['doors']:
    at = dr['at']; w = dr['width']
    # find wall containing the point
    hit = None
    for g, pts, t in WG:
        if t > 0 and g.buffer(0.02).contains(Point(at)):
            hit = (g, pts, t); break
    if hit is None:
        print('  DOOR NOT ON WALL', dr); continue
    g, pts, t = hit
    pairs = sides(pts, t, at, w)
    cs = set()
    core_hit = False
    for a, b in pairs:
        for x in (a, b):
            if x is not None: cs.add(x)
        # core side?
    ls = LineString(pts); d = ls.project(Point(at))
    p0 = ls.interpolate(max(0, d - 0.05)); p1 = ls.interpolate(min(ls.length, d + 0.05))
    tx, ty = p1.x - p0.x, p1.y - p0.y
    n = math.hypot(tx, ty) or 1
    nx, ny = -ty / n, tx / n
    off = t / 2 + 0.03
    for sgn in (1, -1):
        q = Point(at[0] + nx * off * sgn, at[1] + ny * off * sgn)
        if CORE.contains(q): core_hit = True
    cs = sorted(cs)
    if len(cs) >= 2:
        for k in range(1, len(cs)):
            union(cs[0], cs[k])
        door_edges.append((dr, cs))
    elif len(cs) == 1 and core_hit:
        door_edges.append((dr, cs + ['core']))
    else:
        print('  DOOR connects nothing', dr, cs, core_hit)

# every unit must reach the public corridor through an entrance door
gal = [i for i, lab in lab_cell.items() if lab['type'] == 'corridor' and 'unit' not in lab]
print('gallery cells', gal)
ent = {}
for dr, cs in door_edges:
    if dr['kind'] == 'entrance':
        us = set()
        for i in cs:
            if i in lab_cell and lab_cell[i].get('unit') is not None:
                us.add(lab_cell[i]['unit'])
        for u in us: ent.setdefault(u, 0); ent[u] += 1
print('entrance doors per unit', ent)

print('=== room reachability (doors + open plan) ===')
prob = []
for i, lab in lab_cell.items():
    if 'unit' not in lab: continue
    if find(i) not in [find(g) for g in gal]:
        prob.append((lab, round(cells[i].area, 2)))
print('rooms not connected to gallery:', prob)

print('=== problems ===')
for b in bad: print(' ', b)
print('done')
