import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geom import D, OUTLINE, CORES, s_to, s_back, n_to, n_back

FACADE = 0.30
def S(s, t): return s_back(s, t)
def N(s, t): return n_back(s, t)
def rect(frame, s0, s1, t0, t1):
    f = S if frame == 's' else N
    return Polygon([f(s0, t0), f(s1, t0), f(s1, t1), f(s0, t1)])
def poly(frame, pts):
    f = S if frame == 's' else N
    return Polygon([f(*p) for p in pts])

core_union = unary_union(CORES)
inner = OUTLINE.buffer(-FACADE, join_style=2)
facade_band = OUTLINE.difference(inner)

# ---------------- public corridor ----------------
Cpieces = [
    rect('s', 9.9, 12.4, 11.0, 25.0),          # spine south
    rect('s', 10.6, 14.38, 9.52, 11.7),         # lobby A
    rect('s', 9.9, 10.6, 11.0, 11.7),          # jog connector
    rect('s', 12.0, 14.38, 13.28, 13.91),       # niche A
    rect('s', 11.0, 21.0, 23.5, 27.6),          # lobby B
    rect('n', 8.9, 11.4, -15.6, -6.2),          # spine north
    rect('n', 8.9, 13.4, -11.64, -9.43),        # lobby N
]
# junction quad between south spine top and north spine bottom
Cpieces.append(Polygon([S(9.9, 24.0), S(12.4, 24.0), N(11.4, -15.6), N(8.9, -15.6)]))
CORR = unary_union(Cpieces).difference(core_union)

# ---------------- unit boundaries ----------------
U = {}
U[0] = rect('s', -0.5, 10.6, -0.5, 11.0)
U[4] = poly('s', [(10.6, -0.5), (24.5, -0.5), (24.5, 11.04), (15.92, 11.04), (15.92, 9.52), (10.6, 9.52)])
U[2] = rect('s', 12.4, 21.6, 13.91, 23.5)
U[3] = rect('n', -0.5, 8.9, -15.6, -6.2)
U[5] = rect('s', -0.5, 9.9, 11.0, 27.0).difference(U[3])
U[1] = poly('n', [(-0.5, -6.2), (11.4, -6.2), (11.4, -9.43), (21.2, -9.43), (21.2, 0.6), (-0.5, 0.6)]).difference(U[3])
for u in U:
    U[u] = U[u].difference(CORR).difference(core_union).intersection(OUTLINE)

# ---------------- rooms ----------------
# (unit, type, group, polygon)
rooms = []
def R(u, typ, frame, s0, s1, t0, t1, group=None):
    p = rect(frame, s0, s1, t0, t1).intersection(U[u])
    if p.area > 0.05:
        rooms.append((u, typ, group or (u, typ, s0, s1, t0, t1), p))
def P(u, typ, frame, pts, group=None):
    p = poly(frame, pts).intersection(U[u])
    if p.area > 0.05:
        rooms.append((u, typ, group or (u, typ, tuple(pts)), p))

# unit 0 (3.5)
R(0, 'living', 's', -0.5, 5.9, -0.5, 4.4)
R(0, 'bedroom', 's', 5.9, 10.6, -0.5, 4.4)
R(0, 'bedroom', 's', -0.5, 4.4, 4.4, 9.4)
R(0, 'storeroom', 's', -0.5, 4.4, 9.4, 11.0)
R(0, 'kitchen', 's', 4.4, 8.9, 5.6, 8.6)
R(0, 'bathroom', 's', 4.4, 8.9, 8.6, 11.0)
R(0, 'corridor', 's', 8.9, 10.6, 4.4, 11.0, group='h0')
R(0, 'corridor', 's', 4.4, 8.9, 4.4, 5.6, group='h0')
# unit 4 (3.5)
R(4, 'living', 's', 10.6, 16.0, -0.5, 5.6)
R(4, 'bedroom', 's', 16.0, 20.6, -0.5, 5.6)
R(4, 'bedroom', 's', 20.6, 24.5, -0.5, 8.0)
R(4, 'corridor', 's', 10.6, 20.6, 5.6, 6.6, group='h4')
R(4, 'corridor', 's', 10.6, 12.2, 6.6, 9.52, group='h4')
R(4, 'kitchen', 's', 12.2, 16.0, 6.6, 9.52)
R(4, 'bathroom', 's', 16.0, 20.6, 6.6, 8.4)
R(4, 'storeroom', 's', 15.92, 20.6, 8.4, 11.04)
R(4, 'bathroom', 's', 20.6, 24.5, 8.0, 10.2)
R(4, 'storeroom', 's', 20.6, 24.5, 10.2, 11.04)
# unit 5 (4.5)
R(5, 'living', 's', -0.5, 5.0, 11.0, 16.6)
R(5, 'bedroom', 's', -0.5, 5.0, 16.6, 19.9)
R(5, 'bedroom', 's', -0.5, 5.0, 19.9, 23.2)
R(5, 'bedroom', 's', -0.5, 5.0, 23.2, 27.0)
R(5, 'corridor', 's', 5.0, 6.2, 11.0, 27.0, group='h5')
R(5, 'corridor', 's', 6.2, 9.9, 11.0, 12.6, group='h5')
R(5, 'kitchen', 's', 6.2, 9.9, 12.6, 16.6)
R(5, 'bathroom', 's', 6.2, 9.9, 16.6, 19.0)
R(5, 'storeroom', 's', 6.2, 9.9, 19.0, 21.4)
R(5, 'bathroom', 's', 6.2, 9.9, 21.4, 23.8)
R(5, 'storeroom', 's', 6.2, 9.9, 23.8, 27.0)
# unit 3 (2.5)
R(3, 'living', 'n', -0.5, 4.3, -15.6, -10.6)
R(3, 'bedroom', 'n', -0.5, 4.3, -10.6, -6.2)
R(3, 'corridor', 'n', 4.3, 5.8, -15.6, -6.2, group='h3')
R(3, 'kitchen', 'n', 5.8, 8.9, -15.6, -11.6)
R(3, 'bathroom', 'n', 5.8, 8.9, -11.6, -9.0)
R(3, 'storeroom', 'n', 5.8, 8.9, -9.0, -6.2)
# unit 2 (2.5)
R(2, 'corridor', 's', 12.4, 13.9, 13.91, 23.5, group='h2')
R(2, 'living', 's', 13.9, 21.6, 13.91, 17.6)
R(2, 'bedroom', 's', 13.9, 21.6, 17.6, 20.4)
R(2, 'kitchen', 's', 13.9, 17.0, 20.4, 23.5)
R(2, 'bathroom', 's', 17.0, 21.6, 20.4, 23.5)
# unit 1 (5.5)
R(1, 'living', 'n', -0.5, 6.0, -4.8, 0.6, group='lv1')
R(1, 'living', 'n', -0.5, 3.6, -7.0, -4.8, group='lv1')
R(1, 'bedroom', 'n', 6.0, 9.2, -4.8, 0.6)
R(1, 'bedroom', 'n', 9.2, 12.4, -4.8, 0.6)
R(1, 'bedroom', 'n', 12.4, 15.6, -4.8, 0.6)
R(1, 'bedroom', 'n', 15.6, 18.8, -4.8, 0.6)
R(1, 'bathroom', 'n', 18.8, 21.2, -5.9, 0.6)
R(1, 'corridor', 'n', 3.6, 18.8, -5.9, -4.8, group='h1')
R(1, 'corridor', 'n', 3.6, 16.0, -7.0, -5.9, group='h1')
R(1, 'kitchen', 'n', 11.4, 16.0, -9.43, -7.0)
R(1, 'bathroom', 'n', 16.0, 21.2, -9.43, -7.0)
R(1, 'storeroom', 'n', 16.0, 21.2, -7.0, -5.9)

# merge groups
groups = {}
gorder = []
for u, typ, g, p in rooms:
    if g not in groups:
        groups[g] = (u, typ, [])
        gorder.append(g)
    groups[g][2].append(p)
SP = []
for g in gorder:
    u, typ, ps = groups[g]
    SP.append(((u, typ), unary_union(ps)))
SP.append(((None, 'corridor'), CORR))
import shapely
SP = [(k, shapely.set_precision(g, 1e-6)) for k, g in SP]
U = {u: shapely.set_precision(g, 1e-6) for u, g in U.items()}

# coverage check of rooms vs unit poly
for u in U:
    ru = unary_union([p for uu, t, g, p in rooms if uu == u])
    gap = U[u].difference(ru).area
    if gap > 0.3: print('UNIT %d uncovered %.2f m2' % (u, gap))

# ---------------- walls ----------------
def edge_segments(geom):
    segs = []
    polys = list(geom.geoms) if geom.geom_type == 'MultiPolygon' else [geom]
    for p in polys:
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            for a, b in zip(c[:-1], c[1:]):
                segs.append((a, b))
    return segs

walls = []
def add_wall(ls, th):
    ls = ls.intersection(OUTLINE)
    if ls.is_empty: return
    parts = [ls] if ls.geom_type == 'LineString' else [g for g in ls.geoms if g.geom_type == 'LineString']
    for p in parts:
        if p.length >= 0.03: walls.append((p, th))

unit_bounds = {u: g.boundary for u, g in U.items()}
corr_bound = CORR.boundary
for k, g in SP:
    for a, b in edge_segments(g):
        ls = LineString([a, b])
        if ls.length < 0.03: continue
        mid = ls.interpolate(0.5, normalized=True)
        if OUTLINE.boundary.distance(mid) < FACADE + 0.02: continue
        if not OUTLINE.contains(mid): continue
        if core_union.boundary.distance(mid) < 0.12 or core_union.contains(mid): continue
        if k[0] is None:
            th = 0.20
        elif unit_bounds[k[0]].distance(mid) < 0.02 or corr_bound.distance(mid) < 0.02:
            th = 0.20
        else:
            th = 0.12
        add_wall(ls, th)

for c in CORES:
    add_wall(LineString(list(c.exterior.coords)), 0.15)

# ---------------- faces ----------------
def wall_band(ls, th):
    return ls.buffer(th / 2, cap_style=2, join_style=2) if th > 0 else None
bands = [b for b in (wall_band(ls, th) for ls, th in walls) if b]
wall_union = unary_union(bands) if bands else Polygon()
free = inner.difference(wall_union).difference(core_union)
faces = [free] if free.geom_type == 'Polygon' else [g for g in free.geoms if g.geom_type == 'Polygon']
faces = [f for f in faces if f.area > 0.02]

assign = {}
for idx, f in enumerate(faces):
    best, ba = None, 0
    for k, g in SP:
        a = f.intersection(g).area
        if a > ba: ba, best = a, k
    assign[idx] = (best, ba / f.area)

unit_area = {}
for idx, f in enumerate(faces):
    k, frac = assign[idx]
    if k and k[0] is not None:
        unit_area[k[0]] = unit_area.get(k[0], 0) + f.area
targets = {0: 98, 1: 134, 2: 71, 3: 72, 4: 96, 5: 126}
print('=== UNIT NET AREAS ===')
tot = 0
for u in sorted(targets):
    a = unit_area.get(u, 0); tot += a
    print('unit %d  net %6.1f  target %3d  diff %+5.1f (%+.0f%%)' % (u, a, targets[u], a - targets[u], 100 * (a - targets[u]) / targets[u]))
print('total net %.1f / 597' % tot)
labelled = sum(f.area for i, f in enumerate(faces) if assign[i][0] is not None)
covered = labelled + core_union.intersection(OUTLINE).area + wall_union.intersection(OUTLINE).area + facade_band.area
print('coverage %.2f%%  unused %.1f' % (100 * covered / OUTLINE.area, OUTLINE.area - covered))
print('=== ROOMS (unit,type,area,frac) ===')
rr = []
for idx, f in enumerate(faces):
    k, frac = assign[idx]
    rr.append((k[0] if k else None, k[1] if k else '?', round(f.area, 2), round(frac, 2)))
for r in sorted(rr, key=lambda x: (x[0] if x[0] is not None else -1, x[1])): print(r)

# ---------------- render ----------------
fig, ax = plt.subplots(figsize=(12, 14))
xx, yy = OUTLINE.exterior.xy
ax.fill(xx, yy, color='0.95'); ax.plot(xx, yy, 'k-', lw=2)
for g in (facade_band.geoms if facade_band.geom_type == 'MultiPolygon' else [facade_band]):
    gx, gy = g.exterior.xy; ax.fill(gx, gy, color='0.45')
for ls, th in walls:
    b = wall_band(ls, th)
    if b is None: continue
    for g in (b.geoms if b.geom_type == 'MultiPolygon' else [b]):
        gx, gy = g.exterior.xy; ax.fill(gx, gy, color='0.25')
for c in CORES:
    gx, gy = c.exterior.xy; ax.fill(gx, gy, color='0.6'); ax.plot(gx, gy, 'k-', lw=1)
    for h in c.interiors:
        hx, hy = h.xy; ax.fill(hx, hy, color='white')
colors = {0: '#f4a261', 1: '#e76f51', 2: '#2a9d8f', 3: '#8ab17d', 4: '#e9c46a', 5: '#6d9dc5'}
for idx, f in enumerate(faces):
    k, frac = assign[idx]
    col = 'white' if k is None else ('#bbbbbb' if k[0] is None else colors[k[0]])
    for g in (f.geoms if f.geom_type == 'MultiPolygon' else [f]):
        gx, gy = g.exterior.xy; ax.fill(gx, gy, color=col, alpha=0.6)
    rp = f.representative_point()
    if k: ax.text(rp.x, rp.y, '%s\n%.1f' % (k[1][:4], f.area), ha='center', va='center', fontsize=6)
ax.set_aspect('equal'); ax.set_xlim(-2, 40); ax.set_ylim(-2, 46)
fig.savefig('/home/agent/work/plan.png', dpi=120)
print('rendered')

def r2(p):
    x, y = (p.x, p.y) if hasattr(p, 'x') else (p[0], p[1])
    return [round(float(x), 2), round(float(y), 2)]
out = {'facade': FACADE, 'walls': [], 'labels': [], 'doors': []}
for ls, th in walls:
    out['walls'].append({'path': [r2(p) for p in ls.coords], 'thickness': round(th, 2)})
for idx, f in enumerate(faces):
    k, frac = assign[idx]
    if k is None: continue
    lab = {'at': r2(f.representative_point()), 'type': k[1]}
    if k[0] is not None: lab['unit'] = k[0]
    out['labels'].append(lab)
DOORS_PENDING=True

# ---------------- doors ----------------
DOOR_SPEC = [
 ('s',10.6,10.2,1.0,'entrance'), ('s',5.2,4.4,.85,'room'), ('s',9.7,4.4,.85,'room'), ('s',4.4,5.0,.85,'room'),
 ('s',6.5,5.6,.85,'room'), ('s',8.9,9.8,.85,'room'), ('s',2.0,9.4,.8,'room'),
 ('s',12.0,9.52,1.0,'entrance'), ('s',13.0,5.6,.85,'room'), ('s',18.3,5.6,.85,'room'), ('s',20.6,6.1,.85,'room'),
 ('s',12.2,8.0,.85,'room'), ('s',18.0,6.6,.85,'room'), ('s',18.0,8.4,.8,'room'), ('s',22.5,8.0,.85,'room'), ('s',22.5,10.2,.8,'room'),
 ('s',9.9,12.0,1.0,'entrance'), ('s',5.0,13.5,.85,'room'), ('s',5.0,18.2,.85,'room'), ('s',5.0,21.5,.85,'room'), ('s',5.0,25.0,.85,'room'),
 ('s',6.2,14.5,.85,'room'), ('s',6.2,17.8,.85,'room'), ('s',6.2,20.2,.8,'room'), ('s',6.2,22.6,.85,'room'), ('s',6.2,24.9,.8,'room'),
 ('n',8.9,-14.0,1.0,'entrance'), ('n',4.3,-12.9,.85,'room'), ('n',4.3,-8.4,.85,'room'), ('n',5.8,-13.4,.85,'room'),
 ('n',5.8,-10.3,.85,'room'), ('n',5.8,-7.6,.8,'room'),
 ('s',12.4,15.0,1.0,'entrance'), ('s',13.9,15.8,.85,'room'), ('s',13.9,19.0,.85,'room'), ('s',13.9,22.0,.85,'room'), ('s',17.0,22.0,.8,'room'),
 ('n',10.1,-6.2,1.0,'entrance'), ('n',4.8,-4.8,.85,'room'), ('n',7.6,-4.8,.85,'room'), ('n',10.8,-4.8,.85,'room'),
 ('n',14.0,-4.8,.85,'room'), ('n',17.2,-4.8,.85,'room'), ('n',18.8,-5.3,.85,'room'),
 ('n',13.7,-7.0,.85,'room'), ('n',18.5,-7.0,.85,'room'), ('n',16.0,-6.4,.8,'room'),
 ('s',14.38,10.3,1.0,'room'), ('s',12.42,12.5,0.9,'room'), ('n',16.5,-13.84,1.0,'room'), ('n',11.39,-12.4,0.9,'room'),
]

def face_at(pt):
    for i, f in enumerate(faces):
        if f.contains(pt): return i
    return None

doors = []
problems = []
for fr, ss, tt, w, kind in DOOR_SPEC:
    pt = Point(S(ss, tt) if fr == 's' else N(ss, tt))
    cand = [(ls, th) for ls, th in walls if th > 0 and ls.distance(pt) < 0.06]
    if not cand:
        problems.append(('no wall', fr, ss, tt)); continue
    ls, th = min(cand, key=lambda x: x[0].distance(pt))
    proj = ls.interpolate(ls.project(pt))
    if ls.distance(pt) > 0.06: problems.append(('off wall', fr, ss, tt))
    # opening fit
    d0 = ls.project(pt)
    if d0 < w/2 - 0.02 or ls.length - d0 < w/2 - 0.02:
        problems.append(('opening overruns wall', fr, ss, tt, round(d0,2), round(ls.length,2)))
    # sides
    seg = ls.coords
    # direction at proj
    dd = ls.project(pt)
    p1 = ls.interpolate(max(0, dd-0.05)); p2 = ls.interpolate(min(ls.length, dd+0.05))
    vx, vy = p2.x-p1.x, p2.y-p1.y
    L = math.hypot(vx, vy) or 1
    nx, ny = -vy/L, vx/L
    off = th/2 + 0.25
    fa = face_at(Point(proj.x+nx*off, proj.y+ny*off))
    fb = face_at(Point(proj.x-nx*off, proj.y-ny*off))
    ka = assign[fa][0] if fa is not None else None
    kb = assign[fb][0] if fb is not None else None
    if fa is None or fb is None or fa == fb:
        problems.append(('sides', fr, ss, tt, ka, kb))
    if kind == 'entrance':
        units_side = {ka[0] if ka else None, kb[0] if kb else None}
        if None not in units_side or len([x for x in units_side if x is not None]) != 1:
            problems.append(('entrance sides', fr, ss, tt, ka, kb))
    doors.append({'at': r2(proj), 'width': w, 'kind': kind, '_sides': (ka, kb)})

print('=== DOOR PROBLEMS ===')
for pr in problems: print(pr)
print('doors:', len(doors))

# connectivity graph over faces
import collections
adj = collections.defaultdict(set)
for d in doors:
    pass
# rebuild sides index
for (fr, ss, tt, w, kind), d in zip(DOOR_SPEC, doors):
    pass
# recompute sides quickly using stored
side_pairs = []
for dr in doors:
    side_pairs.append(dr['_sides'])
for (ka, kb) in side_pairs:
    ia = next((i for i,f in enumerate(faces) if assign[i][0]==ka), None)
# use face ids instead: recompute
adj = collections.defaultdict(set)
for (fr, ss, tt, w, kind), dr in zip(DOOR_SPEC, doors):
    pt = Point(dr['at'][0], dr['at'][1])
    cand = [(ls, th) for ls, th in walls if th > 0 and ls.distance(pt) < 0.06]
    ls, th = min(cand, key=lambda x: x[0].distance(pt))
    dd = ls.project(pt)
    p1 = ls.interpolate(max(0, dd-0.05)); p2 = ls.interpolate(min(ls.length, dd+0.05))
    vx, vy = p2.x-p1.x, p2.y-p1.y; L = math.hypot(vx,vy) or 1
    nx, ny = -vy/L, vx/L; off = th/2+0.25
    fa = face_at(Point(pt.x+nx*off, pt.y+ny*off)); fb = face_at(Point(pt.x-nx*off, pt.y-ny*off))
    if fa is not None and fb is not None:
        adj[fa].add(fb); adj[fb].add(fa)
# unit connectivity: all faces of unit reachable from its entrance face
ent_face = {}
for (fr, ss, tt, w, kind), dr in zip(DOOR_SPEC, doors):
    if kind != 'entrance': continue
    pt = Point(dr['at'][0], dr['at'][1])
    cand = [(ls, th) for ls, th in walls if th > 0 and ls.distance(pt) < 0.06]
    ls, th = min(cand, key=lambda x: x[0].distance(pt))
    dd = ls.project(pt); p1 = ls.interpolate(max(0,dd-0.05)); p2 = ls.interpolate(min(ls.length,dd+0.05))
    vx, vy = p2.x-p1.x, p2.y-p1.y; L = math.hypot(vx,vy) or 1
    nx, ny = -vy/L, vx/L; off = th/2+0.25
    fa = face_at(Point(pt.x+nx*off, pt.y+ny*off)); fb = face_at(Point(pt.x-nx*off, pt.y-ny*off))
    for f in (fa, fb):
        if f is not None and assign[f][0] and assign[f][0][0] is not None:
            ent_face[assign[f][0][0]] = f
print('=== CONNECTIVITY ===')
for u in sorted(targets):
    start = ent_face.get(u)
    seen = set(); stack=[start]
    while stack:
        x = stack.pop()
        if x in seen or x is None: continue
        seen.add(x); stack.extend(adj[x]-seen)
    uf = [i for i,f in enumerate(faces) if assign[i][0] and assign[i][0][0]==u]
    missing = [i for i in uf if i not in seen]
    print('unit', u, 'rooms', len(uf), 'unreachable', [(assign[i][0][1], round(faces[i].area,1)) for i in missing])
# public corridor reach to stairs
pub = [i for i,f in enumerate(faces) if assign[i][0]==(None,'corridor')]
print('public faces', len(pub), 'areas', [round(faces[i].area,1) for i in pub])

# ---------------- final export ----------------
out['doors'] = [{'at': d['at'], 'width': d['width'], 'kind': d['kind']} for d in doors]
# dedupe walls by rounded path
seenw = set(); wl = []
for wdict in out['walls']:
    key = (tuple(tuple(p) for p in wdict['path']), wdict['thickness'])
    if key in seenw: continue
    seenw.add(key); wl.append(wdict)
out['walls'] = wl
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('exported layout.json  walls', len(wl), 'labels', len(out['labels']), 'doors', len(out['doors']))
