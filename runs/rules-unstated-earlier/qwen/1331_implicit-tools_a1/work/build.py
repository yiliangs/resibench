import json, math, itertools, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

OUT = [[0.0, 8.54], [0.22, 8.76], [6.41, 14.69], [6.59, 14.87], [6.85, 15.12], [7.24, 14.71], [7.25, 14.72], [7.63, 15.08], [9.64, 17.01], [15.17, 22.32], [15.14, 22.35], [15.38, 22.58], [16.13, 21.81], [16.8, 22.45], [18.71, 20.48], [18.04, 19.82], [18.25, 19.6], [23.71, 13.93], [23.68, 13.89], [20.7, 11.0], [20.56, 10.86], [20.37, 10.68], [21.02, 10.02], [18.34, 7.42], [17.68, 8.1], [17.57, 8.0], [17.55, 8.02], [15.88, 6.39], [15.21, 5.74], [15.19, 5.72], [15.82, 5.07], [13.16, 2.49], [12.0, 3.69], [8.16, 0.0], [7.94, 0.22], [7.96, 0.24], [4.76, 3.57], [2.58, 5.85], [1.96, 5.24], [0.16, 7.12], [0.78, 7.72]]
CORES = [
 ("staircase", [[13.02, 12.23], [11.12, 10.38], [11.01, 10.49], [11.02, 10.49], [7.32, 14.36], [9.21, 16.17]]),
 ("shaft", [[14.74, 10.8], [14.86, 10.67], [14.71, 10.53], [14.59, 10.66]]),
 ("shaft", [[6.55, 10.81], [6.72, 10.98], [6.86, 10.83], [6.69, 10.67]]),
 ("shaft", [[13.24, 15.7], [13.1, 15.85], [13.37, 16.12], [13.52, 15.97]]),
 ("shaft", [[14.47, 11.08], [14.63, 10.91], [14.48, 10.77], [14.32, 10.94]]),
]
TH = math.radians(43.922838730187)
C, S = math.cos(TH), math.sin(TH)

def to_rot(p):
    x, y = p
    return (C*x + S*y, -S*x + C*y)

def to_world(p):
    u, v = p
    return (C*u - S*v, S*u + C*v)

OUT_R = [to_rot(p) for p in OUT]
POLY_R = Polygon(OUT_R)
CORES_R = [(t, [to_rot(p) for p in pts]) for t, pts in CORES]
STAIR = Polygon(CORES_R[0][1])
SB = STAIR.bounds

def clip(path):
    ls = LineString(path)
    inter = ls.intersection(POLY_R)
    if inter.is_empty:
        return path
    parts = [g for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]) if g.geom_type == 'LineString']
    g = max(parts, key=lambda g: g.length)
    return [tuple(g.coords[0]), tuple(g.coords[-1])]

def build(P):
    F = P['F']; t = P['t']; d = P['d']
    CU0 = P['CU0']; CU1 = P['CU1']; CV = P['CV']; SU = P['SU']
    B1 = P['B1']; B2 = P['B2']; K0 = P['K0']
    walls = []
    def W(path, th, cl=False):
        walls.append((clip(path) if cl else path, th))
    sp = CORES_R[0][1]
    wmax = max(u for u, v in sp if u < 16)
    emax = max(u for u, v in sp if u > 16)
    smax = max(v for u, v in sp if v < SB[1] + 0.05)
    nmin = min(v for u, v in sp if v > 2)
    sw = wmax + 0.03 - d/2; se = emax - 0.03 + d/2
    sn = nmin - 0.03 + 0.05; ss = smax + 0.03 - d/2
    U0E = sw - d/2
    U1W = se + d/2
    U1S = P['U1S']
    # stair + corridor
    W([(sw, ss), (sw, sn)], d)
    W([(se, ss), (se, sn)], d)
    W([(sw, sn), (se, sn)], 0.1)
    W([(12.2, ss), (CU1, ss)], d)
    W([(CU0, CV), (CU0, ss)], d)
    W([(CU1, CV), (CU1, ss)], d)
    W([(4.0, CV), (CU0, CV)], t, cl=True)
    W([(CU0, CV), (CU1, CV)], d)
    W([(CU1, CV), (28.0, CV)], t, cl=True)
    W([(SU, CV), (SU, -8.5)], d, cl=True)
    # unit 0
    W([(11.0, CV), (11.0, 7.0)], t, cl=True)
    W([(12.2, ss), (12.2, 7.0)], t, cl=True)
    W([(5.0, B1), (11.0, B1)], t, cl=True)
    W([(5.0, B2), (11.0, B2)], t, cl=True)
    W([(8.5, CV), (8.5, B2)], t)
    W([(12.2, K0), (sw, K0)], t)
    # unit 1
    W([(se, 2.5), (28.0, 2.5)], t, cl=True)
    W([(U1S, -0.23), (U1S, 7.0)], t, cl=True)
    W([(19.4, -0.23), (19.4, 2.5)], t)
    W([(19.4, -0.23), (U1S, -0.23)], t)
    W([(P['U1B'], CV), (P['U1B'], 2.5)], t)
    W([(19.4, CV), (19.4, -8.5)], t, cl=True)
    W([(16.7, -4.0), (16.7, CV)], t)
    W([(SU, -4.0), (19.4, -4.0)], t)
    # shaft boxes
    for t_, pts in CORES_R[1:]:
        b = Polygon(pts).bounds; e = 0.02
        W([(b[0]-e, b[1]-e), (b[2]+e, b[1]-e), (b[2]+e, b[3]+e), (b[0]-e, b[3]+e), (b[0]-e, b[1]-e)], 0.1)
    return walls

LABELS = [
 dict(at=(8.5, 4.2), type='bedroom', unit=0),
 dict(at=(8.5, 1.2), type='bedroom', unit=0),
 dict(at=(9.7, -1.0), type='bathroom', unit=0),
 dict(at=(7.3, -1.0), type='storeroom', unit=0),
 dict(at=(13.8, 3.8), type='kitchen', unit=0),
 dict(at=(13.8, 0.6), type='storeroom', unit=0),
 dict(at=(11.6, 3.0), type='corridor', unit=0),
 dict(at=(10.0, -4.0), type='living', unit=0),
 dict(at=(16.0, -1.2), type='corridor'),
 dict(at=(19.5, 4.0), type='bedroom', unit=1),
 dict(at=(24.0, 4.0), type='bedroom', unit=1),
 dict(at=(24.5, 0.5), type='bedroom', unit=1),
 dict(at=(20.5, 1.0), type='bathroom', unit=1),
 dict(at=(20.0, -1.1), type='corridor', unit=1),
 dict(at=(23.0, -4.0), type='living', unit=1),
 dict(at=(17.0, -5.0), type='kitchen', unit=1),
 dict(at=(18.2, -3.0), type='bathroom', unit=1),
 dict(at=(16.0, -3.0), type='storeroom', unit=1),
]

def evaluate(P, verbose=True):
    F = P['F']
    walls = build(P)
    bands = [LineString(p).buffer(th/2.0, cap_style=2, join_style=2) for p, th in walls if th > 0]
    facade = POLY_R.difference(POLY_R.buffer(-F))
    solid = unary_union(bands + [facade] + [Polygon(p) for _, p in CORES_R])
    free = POLY_R.difference(solid)
    comps = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 1e-6]
    res = []; used = set(); tot = {}
    for lab in LABELS:
        pt = Point(lab['at'])
        hit = [i for i, g in enumerate(comps) if g.contains(pt)]
        if not hit:
            res.append((lab, None, 0.0)); continue
        i = hit[0]; used.add(i); a = comps[i].area
        res.append((lab, i, a))
        if lab.get('unit') is not None:
            tot[lab['unit']] = tot.get(lab['unit'], 0) + a
    unlab = [(i, g.area) for i, g in enumerate(comps) if i not in used]
    if verbose:
        for lab, i, a in res:
            print(f"  {lab['type']:10s} u{lab.get('unit','-')}  {a:7.2f}  {'OK' if i is not None else '**LABEL IN WALL**'}")
        print('  net:', {k: round(v, 2) for k, v in tot.items()})
        print('  unlabeled sum', round(sum(a for _, a in unlab), 3))
        for i, a in sorted(unlab, key=lambda x: -x[1])[:8]:
            print('    comp', i, round(a, 3), tuple(round(v, 2) for v in comps[i].bounds))
    return res, comps, unlab, tot

P0 = dict(F=0.45, t=0.12, d=0.2, CU0=13.98, CU1=17.97, CV=-2.0, SU=14.95, B1=2.4, B2=0.0, K0=1.5, U1S=22.2, U1B=23.4)

# doors: (u,v) on wall centreline, width, kind, axis ('u' = wall runs along u), the two spaces
DOORS = [
 ((16.5, -0.293), 0.9, 'room', 'u'),      # stair <-> public corridor
 ((14.05, -1.1), 0.95, 'entrance', 'v'),  # unit0 entrance
 ((18.07, -1.1), 0.95, 'entrance', 'v'),  # unit1 entrance
 ((11.6, -1.9), 0.9, 'room', 'u'),        # u0 living <-> hall
 ((7.4, -1.9), 0.8, 'room', 'u'),         # u0 storeroomW <-> living
 ((11.0, -0.95), 0.8, 'room', 'v'),       # u0 bathroom <-> hall
 ((11.0, 1.2), 0.8, 'room', 'v'),         # u0 bedroom2 <-> hall
 ((11.0, 3.5), 0.8, 'room', 'v'),         # u0 bedroom1 <-> hall
 ((12.2, 4.2), 0.8, 'room', 'v'),         # u0 kitchen <-> hall
 ((12.2, 0.6), 0.8, 'room', 'v'),         # u0 storeroomE <-> hall
 ((21.0, -1.9), 0.9, 'room', 'u'),        # u1 living <-> hall
 ((18.7, 2.5), 0.8, 'room', 'u'),         # u1 bedroom1 <-> hall
 ((22.8, 2.5), 0.8, 'room', 'u'),         # u1 bedroom2 <-> hall
 ((23.4, -1.0), 0.8, 'room', 'v'),        # u1 bedroom3 <-> hall
 ((20.8, -0.23), 0.8, 'room', 'u'),       # u1 bathroom1 <-> hall
 ((18.8, -1.9), 0.8, 'room', 'u'),        # u1 bathroom2 <-> hall
 ((19.4, -4.9), 0.8, 'room', 'v'),        # u1 kitchen <-> living
 ((15.9, -4.0), 0.7, 'room', 'u'),        # u1 storeroom2 <-> kitchen
]

def check_doors(P, res, comps):
    ok = True
    name = {}
    for lab, i, a in res:
        if i is not None:
            name[i] = f"{lab['type']}{lab.get('unit','')}"
    for (u, v), w, kind, ax in DOORS:
        off = 0.25
        p1 = Point(u-off, v) if ax == 'v' else Point(u, v-off)
        p2 = Point(u+off, v) if ax == 'v' else Point(u, v+off)
        # ends of the opening must also be clear of perpendicular walls
        e1 = Point(u-w/2+0.02, v) if ax == 'u' else Point(u, v-w/2+0.02)
        e2 = Point(u+w/2-0.02, v) if ax == 'u' else Point(u, v+w/2-0.02)
        i1 = [i for i, g in enumerate(comps) if g.contains(p1)]
        i2 = [i for i, g in enumerate(comps) if g.contains(p2)]
        n1 = name.get(i1[0], '??') if i1 else 'WALL'
        n2 = name.get(i2[0], '??') if i2 else 'WALL'
        good = bool(i1) and bool(i2) and i1[0] != i2[0]
        if not good:
            ok = False
        print(f"  door {kind:8s} ({u},{v}) {n1} <-> {n2} {'ok' if good else '**BAD**'}")
    return ok

if __name__ == '__main__':
    P = dict(P0)
    for kv in sys.argv[1:]:
        k, v = kv.split('='); P[k] = float(v)
    evaluate(P)
