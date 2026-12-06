import json, math, os
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import *

F = float(os.environ.get('F', '0.25'))
TINT = float(os.environ.get('TINT', '0.10'))
INT = OUT_UV.buffer(-F, join_style=2)
CORE = unary_union([g for t, g in CORES_UV])

def R(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

# core enclosure ring centrelines (0.012 clear of the cores so rounding never bites)
CL = 0.012
WU0, WU1, WV0, WV1 = 7.715-CL, 12.055+CL, 14.673-CL, 18.034+CL
MU0, MU1, MV0, MV1 = 25.774-CL, 30.137+CL, 14.699-CL, 18.025+CL
EU0, EU1, EV0, EV1 = 43.842-CL, 48.238+CL, 14.653-CL, 17.984+CL
RINGS = [(WU0, WV0, WU1, WV1), (MU0, MV0, MU1, MV1), (EU0, EV0, EU1, EV1)]

GAL_V = float(os.environ.get('GALV', '16.33'))
X01 = float(os.environ.get('X01', '20.53'))
X34 = float(os.environ.get('X34', '38.62'))

# east-end facade shaft: boxed between two thin walls, door west of it
SH_S, SH_N, SH_W = 20.422, 20.717, 53.95

rooms = []
def add(unit, typ, poly):
    rooms.append({'unit': unit, 'type': typ, 'poly': poly})

# ---- unit 2 : west end, 3.5 rooms ----
add(2, 'living',    R(-3, 9, 3.30, 15.60))
add(2, 'kitchen',   [(-3,15.60),(3.30,15.60),(3.30,17.00),(1.60,17.00),(1.60,18.60),(-3,18.60)])
add(2, 'bedroom',   R(3.30, 9, WU0, 14.00))
add(2, 'bathroom',  R(3.30, 14.00, 5.90, 17.00))
add(2, 'storeroom', R(5.90, 14.00, WU0, 17.00))
add(2, 'corridor',  [(1.60,17.00),(WU0,17.00),(WU0,19.30),(5.30,19.30),(5.30,18.60),(1.60,18.60)])
add(2, 'bedroom',   R(-3, 18.60, 3.30, 23))
add(2, 'bathroom',  R(3.30, 18.60, 5.30, 23))
add(2, 'storeroom', R(5.30, 19.30, WU0, 23))

# ---- unit 0 : 2.5 rooms ----
add(0, 'kitchen',   R(WU0, 9, WU1, 12.40))
add(0, 'dining',    R(WU0, 12.40, WU1, WV0))
add(0, 'living',    R(WU1, 9, 16.80, WV0))
add(0, 'bedroom',   R(16.80, 9, X01, WV0))
add(0, 'storeroom', R(WU1, WV0, 13.60, GAL_V))
add(0, 'corridor',  R(13.60, WV0, 17.60, GAL_V))
add(0, 'bathroom',  R(17.60, WV0, X01, GAL_V))

# ---- unit 1 : 1.5 rooms ----
add(1, 'living',    R(X01, 9, MU0, 14.20))
add(1, 'kitchen',   R(X01, 14.20, 22.60, GAL_V))
add(1, 'bathroom',  R(22.60, 14.20, 24.40, GAL_V))
add(1, 'corridor',  R(24.40, 14.20, MU0, GAL_V))
add(1, 'bedroom',   R(MU0, 9, MU1, 13.60))
add(1, 'storeroom', R(MU0, 13.60, MU1, MV0))

# ---- unit 3 : 1.5 rooms ----
add(3, 'living',    R(MU1, 9, 34.60, 14.20))
add(3, 'kitchen',   R(MU1, 14.20, 32.60, GAL_V))
add(3, 'corridor',  R(32.60, 14.20, 34.60, GAL_V))
add(3, 'bedroom',   R(34.60, 9, X34, 14.20))
add(3, 'bathroom',  R(34.60, 14.20, 36.60, GAL_V))
add(3, 'storeroom', R(36.60, 14.20, X34, GAL_V))

# ---- unit 4 : 1.5 rooms ----
add(4, 'living',    R(X34, 9, EU0, 14.20))
add(4, 'kitchen',   R(X34, 14.20, 40.70, GAL_V))
add(4, 'bathroom',  R(40.70, 14.20, 42.50, GAL_V))
add(4, 'corridor',  R(42.50, 14.20, EU0, GAL_V))
add(4, 'bedroom',   R(EU0, 9, EU1, 13.60))
add(4, 'storeroom', R(EU0, 13.60, EU1, EV0))

# ---- unit 5 : east end, 3.5 rooms ----
add(5, 'living',    R(EU1, 9, 52.60, 15.00))
add(5, 'kitchen',   R(EU1, 15.00, 52.60, 17.60))
add(5, 'corridor',  R(EU1, 17.60, 52.60, 19.30))
add(5, 'bathroom',  R(EU1, 19.30, 52.60, 23))
add(5, 'bedroom',   R(52.60, 9, 59, 14.00))
add(5, 'bathroom',  R(52.60, 14.00, 55.00, 16.60))
add(5, 'storeroom', R(55.00, 14.00, 59, 16.60))
add(5, 'bedroom',   [(52.60,16.60),(59,16.60),(59,SH_S),(SH_W,SH_S),(SH_W,20.57),(52.60,20.57)])
add(5, 'storeroom', [(52.60,20.57),(SH_W,20.57),(SH_W,SH_N),(59,SH_N),(59,23),(52.60,23)])

# ---- public gallery ----
GAL = [(WU0,WV1),(WU1,WV1),(WU1,GAL_V),(MU0,GAL_V),(MU0,MV1),
       (MU1,MV1),(MU1,GAL_V),(EU0,GAL_V),(EU0,EV1),(EU1,EV1),
       (EU1,21.0),(WU0,21.0)]
add(None, 'corridor', GAL)

OPEN_LINES = []
def open_edge(p, q):
    OPEN_LINES.append((p, q))
def edge_key(p, q):
    a = (round(p[0], 3), round(p[1], 3)); b = (round(q[0], 3), round(q[1], 3))
    return tuple(sorted([a, b]))
def on_open(p, q):
    mid = ((p[0]+q[0])/2, (p[1]+q[1])/2)
    return any(Point(mid).distance(LineString([a, b])) < 1e-6 for a, b in OPEN_LINES)

open_edge((WU0,12.40),(WU1,12.40))
open_edge((WU1,9),(WU1,WV0))
open_edge((X01,14.20),(22.60,14.20))
open_edge((MU1,14.20),(32.60,14.20))
open_edge((X34,14.20),(40.70,14.20))
open_edge((-3,15.60),(3.30,15.60))
open_edge((EU1,15.00),(52.60,15.00))

def edges(poly):
    pts = list(poly)
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    n = len(pts)
    return [(pts[i], pts[(i + 1) % n]) for i in range(n)]

ER = INT.buffer(-0.02, join_style=2)
ALLPTS = []
for r in rooms:
    ALLPTS += list(r['poly'])
for (u0, v0, u1, v1) in RINGS:
    ALLPTS += [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
ALLPTS += [(SH_W,SH_S),(57.56,SH_S),(SH_W,SH_N),(57.56,SH_N),(52.60,20.57),(SH_W,20.57)]

def split(p, q):
    ls = LineString([p, q]); ds = [0.0, ls.length]
    for v in ALLPTS:
        pt = Point(v)
        if pt.distance(ls) < 1e-6:
            d = ls.project(pt)
            if 1e-6 < d < ls.length - 1e-6:
                ds.append(d)
    ds = sorted(set(round(d, 6) for d in ds))
    return [(ls.interpolate(a), ls.interpolate(b)) for a, b in zip(ds, ds[1:])]

groups = {}
def register(owner, p, q):
    k = edge_key((p.x, p.y), (q.x, q.y))
    groups.setdefault(k, {'p': (p.x, p.y), 'q': (q.x, q.y), 'owners': []})
    if owner not in groups[k]['owners']:
        groups[k]['owners'].append(owner)

for i, r in enumerate(rooms):
    for p, q in edges(r['poly']):
        for a, b in split(p, q):
            register(i, a, b)
for (u0, v0, u1, v1) in RINGS:
    for p, q in edges([(u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0)]):
        for a, b in split(p, q):
            register('ring', a, b)
for vv in (SH_S, SH_N):
    for a, b in split((SH_W,vv),(57.56,vv)):
        register('shaft', a, b)

wall_map = {}
for k, g in groups.items():
    p, q = g['p'], g['q']
    if LineString([p, q]).intersection(INT).length < 0.02:
        continue
    if on_open(p, q):
        t = 0.0
    elif 'shaft' in g['owners']:
        t = 0.10
    else:
        us = set()
        for o in g['owners']:
            us.add(rooms[o]['unit'] if isinstance(o, int) else 'core')
        if 'core' in us or len(g['owners']) == 1:
            t = 0.16
        elif None in us:
            t = 0.15
        elif len(us) > 1:
            t = 0.16
        else:
            t = TINT
    wall_map[k] = (p, q, t)

walls_uv = list(wall_map.values())

def wall_geom(p, q, t):
    if t == 0:
        return LineString([p, q]).buffer(0.0005)
    return LineString([p, q]).buffer(t/2, cap_style=2, join_style=2)

WALLG = unary_union([wall_geom(p,q,t) for p,q,t in walls_uv])
CELLS = INT.difference(WALLG).difference(CORE)

def cell_at(pt):
    for c in (CELLS.geoms if hasattr(CELLS,'geoms') else [CELLS]):
        if c.contains(Point(pt)):
            return c
    return None

def label_point(r):
    g = Polygon(r['poly']).intersection(INT).difference(WALLG).difference(CORE)
    if g.is_empty: return None
    parts = list(g.geoms) if hasattr(g,'geoms') else [g]
    return max(parts, key=lambda x: x.area).representative_point()

if __name__ == '__main__':
    tot = {}
    for r in rooms:
        lp = label_point(r); c = cell_at(lp) if lp else None
        a = c.area if c else 0
        tot[r['unit']] = tot.get(r['unit'], 0) + a
    print('--- unit totals ---')
    for k in sorted(tot, key=lambda x: (x is None, x)):
        print(k, round(tot[k],2))
    used = unary_union([cell_at(label_point(r)) for r in rooms if label_point(r)])
    rest = CELLS.difference(used)
    print('unlabelled area', round(rest.area,3))
    cov = unary_union([used, WALLG, CORE, OUT_UV.difference(INT)]).intersection(OUT_UV).area
    print('coverage', round(cov/OUT_UV.area,4))
