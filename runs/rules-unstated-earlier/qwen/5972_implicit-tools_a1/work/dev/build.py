"""Build the floor layout in the rotated (u,v) frame, verify, emit XY json."""
import json, math
from geom import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import unary_union, split
from shell import FREE, INNER, CORE_U

FAC = 0.30
TD = 0.20   # demising / core / landing walls
TP = 0.10   # internal partitions

# ---------------------------------------------------------------- parameters
aA  = 14.90          # landing A west edge
b1  = 17.71          # unit0 / unit5 boundary
b2  = 37.434          # unit2 / unit1 boundary
vCn = 50.47          # landing C north edge / unit4 south edge

vA0, vA1 = 7.313, 10.292
vB0, vB1 = 26.985, 29.950
vC0, vC1 = 46.675, 49.622

W = []      # (path_uv, thickness)
L = []      # (point_uv, type, unit)
D = []      # (point_uv, width, kind)

def wall(pts, t=TP):
    W.append((pts, t))

def lab(u, v, typ, unit=None):
    L.append(((u, v), typ, unit))

def door(u, v, w=0.8, kind='room'):
    D.append(((u, v), w, kind))

# ---------------------------------------------------------------- core walls
# stair 1
wall([(10.90, vA0), (23.40, vA0)], TD)
wall([(10.90, vA1), (25.10, vA1)], TD)
wall([(18.403, vA0), (18.403, vA1)], TD)
wall([(23.294, 7.20), (23.294, 10.41)], TD)
wall([(23.20, 8.79), (25.10, 8.79)], 0.12)
wall([(aA, vA0), (aA, vA1)], TD)
# stair 2
wall([(9.90, vB0), (22.46, vB0)], TD)
wall([(9.90, vB1), (24.00, vB1)], TD)
wall([(17.315, vB0), (17.315, vB1)], TD)
wall([(22.28, 26.87), (22.28, 30.06)], 0.36)
# stair 3
wall([(8.70, vC0), (21.10, vC0)], TD)
wall([(16.13, vC1), (22.85, vC1)], TD)
wall([(16.13, vC0), (16.13, vC1)], TD)
wall([(21.10, 46.56), (21.10, 49.73)], 0.32)
wall([(22.70, 47.90), (22.70, 49.70)], 0.12)
wall([(7.70, vCn), (19.95, vCn)], TD)
# demising between units
wall([(10.70, b1), (22.30, b1)], TD)
wall([(9.60, b2), (21.10, b2)], TD)

# ---------------------------------------------------------------- unit 3 (107, 4.5)
wall([(13.00, 6.10), (15.04, 6.10)])
wall([(16.24, 6.10), (19.60, 6.10)])
wall([(13.00, 6.10), (13.00, 7.303)])
wall([(15.04, 2.60), (15.04, 6.10)])
wall([(16.24, 2.60), (16.24, 6.10)])
wall([(18.00, 2.60), (18.00, 6.10)])
wall([(19.60, 2.60), (19.60, vA0)])
wall([(11.00, 2.60), (19.60, 2.60)])
wall([(19.60, 2.60), (23.30, 2.60)], 0.0)      # living | kitchen open
wall([(16.40, -1.10), (16.40, 2.60)])
lab(13.10, 8.80, 'bedroom', 3)                 # band room
lab(12.60, 4.40, 'bedroom', 3)
lab(14.20, -0.10, 'bedroom', 3)
lab(17.10, 4.40, 'bathroom', 3)
lab(18.80, 4.40, 'bathroom', 3)
lab(21.40, 5.00, 'kitchen', 3)
lab(20.50, 0.60, 'living', 3)
lab(17.00, 6.70, 'corridor', 3)
door(16.70, vA0, 1.00, 'entrance')
door(14.00, vA0, 0.80)
door(14.00, 6.10, 0.80)
door(17.05, 6.10, 0.80)
door(18.80, 6.10, 0.80)
door(19.60, 6.70, 0.80)
door(15.60, 2.60, 0.80)

# ---------------------------------------------------------------- unit 0 (81, 3.5)
wall([(14.76, vA1), (14.76, b1)])
wall([(17.00, vA1), (17.00, b1)])
wall([(9.50, 13.50), (14.76, 13.50)])
wall([(14.76, 14.60), (17.00, 14.60)])
wall([(17.00, 12.60), (22.30, 12.60)])
lab(12.60, 15.60, 'bedroom', 0)
lab(12.60, 11.90, 'bedroom', 0)
lab(15.90, 16.20, 'bathroom', 0)
lab(15.90, 12.00, 'corridor', 0)
lab(19.60, 15.20, 'living', 0)
lab(19.60, 11.40, 'kitchen', 0)
door(16.00, vA1, 1.00, 'entrance')
door(14.76, 14.05, 0.80)
door(14.76, 12.00, 0.80)
door(15.90, 14.60, 0.80)
door(17.00, 13.60, 0.80)
door(17.00, 11.50, 0.80)

# ---------------------------------------------------------------- unit 5 (101, 4.5)
wall([(15.60, b1), (15.60, vB0)])
wall([(16.90, b1), (16.90, vB0)])
wall([(11.00, 20.80), (15.60, 20.80)])
wall([(10.00, 23.90), (15.60, 23.90)])
wall([(16.90, 21.80), (19.30, 21.80)])
wall([(19.30, 21.80), (22.30, 21.80)], 0.0)
wall([(19.30, b1), (19.30, 21.80)])
wall([(16.90, 19.40), (19.30, 19.40)])
lab(13.00, 19.30, 'bedroom', 5)
lab(13.00, 22.30, 'bedroom', 5)
lab(13.00, 25.40, 'bedroom', 5)
lab(16.25, 22.50, 'corridor', 5)
lab(19.50, 24.50, 'living', 5)
lab(20.70, 19.80, 'kitchen', 5)
lab(18.00, 20.70, 'bathroom', 5)
lab(18.00, 18.60, 'storeroom', 5)
door(16.25, vB0, 1.00, 'entrance')
door(15.60, 19.30, 0.80)
door(15.60, 22.30, 0.80)
door(15.60, 25.40, 0.80)
door(16.90, 24.00, 0.90)
door(16.90, 20.70, 0.80)
door(16.90, 18.60, 0.80)

# ---------------------------------------------------------------- unit 2 (81, 3.5)
wall([(13.90, vB1), (13.90, b2)])
wall([(16.10, vB1), (16.10, b2)])
wall([(8.90, 33.40), (13.90, 33.40)])
wall([(13.90, 34.60), (16.10, 34.60)])
wall([(16.10, 32.60), (21.10, 32.60)])
lab(11.80, 35.60, 'bedroom', 2)
lab(11.80, 31.60, 'bedroom', 2)
lab(15.00, 36.00, 'bathroom', 2)
lab(15.00, 32.00, 'corridor', 2)
lab(18.50, 35.20, 'living', 2)
lab(18.50, 31.30, 'kitchen', 2)
door(15.00, vB1, 1.00, 'entrance')
door(13.90, 34.00, 0.80)
door(13.90, 31.70, 0.80)
door(15.00, 34.60, 0.80)
door(16.10, 33.60, 0.90)
door(16.10, 31.30, 0.80)

# ---------------------------------------------------------------- unit 1 (100, 4.5)
wall([(14.90, b2), (14.90, vC0)])
wall([(16.20, b2), (16.20, vC0)])
wall([(9.80, 40.60), (14.90, 40.60)])
wall([(8.80, 43.60), (14.90, 43.60)])
wall([(16.20, 42.00), (18.60, 42.00)])
wall([(18.60, 42.00), (21.10, 42.00)], 0.0)
wall([(18.60, b2), (18.60, 42.00)])
wall([(16.20, 39.80), (18.60, 39.80)])
lab(12.40, 39.00, 'bedroom', 1)
lab(12.40, 42.10, 'bedroom', 1)
lab(12.40, 45.10, 'bedroom', 1)
lab(15.55, 43.00, 'corridor', 1)
lab(18.50, 44.50, 'living', 1)
lab(19.80, 39.80, 'kitchen', 1)
lab(17.40, 40.90, 'bathroom', 1)
lab(17.40, 38.60, 'storeroom', 1)
door(15.50, vC0, 0.95, 'entrance')
door(14.90, 39.00, 0.80)
door(14.90, 42.10, 0.80)
door(14.90, 45.10, 0.80)
door(16.20, 44.30, 0.90)
door(16.20, 41.00, 0.80)
door(16.20, 38.80, 0.80)

# ---------------------------------------------------------------- unit 4 (88, 3.5)
wall([(12.00, vCn), (12.00, 58.10)])
wall([(14.20, vCn), (14.20, 55.00)])
wall([(13.98, 55.00), (13.98, 59.20)])
wall([(7.70, 54.00), (12.00, 54.00)])
wall([(12.00, 55.00), (14.20, 55.00)])
wall([(14.20, 53.80), (16.20, 53.80)])
wall([(16.20, 53.80), (19.95, 53.80)], 0.0)
wall([(16.20, vCn), (16.20, 53.80)])
lab(9.90, 52.20, 'bedroom', 4)
lab(10.40, 56.00, 'bedroom', 4)
lab(13.10, 56.50, 'bathroom', 4)
lab(13.10, 52.50, 'corridor', 4)
lab(17.00, 56.50, 'living', 4)
lab(18.00, 52.00, 'kitchen', 4)
lab(15.20, 52.00, 'storeroom', 4)
door(13.10, vCn, 1.00, 'entrance')
door(12.00, 52.20, 0.80)
door(12.00, 54.50, 0.80)
door(13.10, 55.00, 0.80)
door(14.20, 54.40, 0.90)
door(14.20, 52.00, 0.80)

# ---------------------------------------------------------------- public landings
lab(16.70, 8.80, 'corridor')
lab(13.50, 28.50, 'corridor')
lab(12.00, 48.20, 'corridor')

# ---------------------------------------------------------------- build / measure
def wall_poly_uv(pts, t):
    if t == 0:
        return LineString(pts).buffer(0.0005, cap_style=2)
    return LineString(pts).buffer(t / 2.0, cap_style=2, join_style=2)

def spaces_uv():
    wp = [wall_poly_uv(p, t) for p, t in W]
    # zero-thickness separators must still split spaces
    solid = unary_union([g for g, (p, t) in zip(wp, W) if t > 0])
    zero = [LineString(p) for p, t in W if t == 0]
    reg = INNER.difference(CORE_U).difference(solid)
    parts = list(reg.geoms if reg.geom_type == 'MultiPolygon' else [reg])
    for ln in zero:
        nxt = []
        for g in parts:
            if g.intersects(ln):
                nxt.extend(split(g, ln).geoms)
            else:
                nxt.append(g)
        parts = nxt
    return parts

def report():
    sp = spaces_uv()
    print('spaces:', len(sp))
    used = set()
    units = {}
    problems = []
    for pt, typ, un in L:
        hits = [i for i, g in enumerate(sp) if g.covers(Point(pt))]
        if len(hits) != 1:
            problems.append('label %s %s hits %d' % (typ, un, len(hits)))
            continue
        i = hits[0]
        if i in used:
            problems.append('duplicate label in space %d' % i)
        used.add(i)
        if un is not None:
            units.setdefault(un, []).append((typ, sp[i].area))
    for i, g in enumerate(sp):
        if i not in used and g.area > 0.05:
            problems.append('unlabelled space %.3f m2 at %s' % (g.area, g.representative_point().coords[0]))
    tgt = {p['unit_index']: (p['net_area'], p['rooms']) for p in DATA['programme']}
    tot = 0
    for un in sorted(units):
        rs = units[un]
        a = sum(x[1] for x in rs)
        tot += a
        nb = sum(1 for t, _ in rs if t == 'bedroom')
        nl = sum(1 for t, _ in rs if t == 'living')
        nk = sum(1 for t, _ in rs if t == 'kitchen')
        need = tgt[un][1] - 1.5
        ok = (nb == need and nl == 1 and nk == 1)
        print('unit %d net %7.2f target %3d  diff %+6.2f (%+5.1f%%)  rooms %s %s' %
              (un, a, tgt[un][0], a - tgt[un][0], 100 * (a - tgt[un][0]) / tgt[un][0],
               'OK' if ok else 'BAD(b%d l%d k%d need b%d)' % (nb, nl, nk, need),
               ' '.join('%s=%.1f' % (t, ar) for t, ar in sorted(rs))))
    print('total unit net %.2f (target 558)' % tot)
    for p in problems:
        print('  !!', p)
    return sp, units, problems

if __name__ == '__main__':
    report()
