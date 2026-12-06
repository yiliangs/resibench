import json, math, sys
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
import geom
from geom import to_uv, to_xy, poly_uv, cores_uv

FAC = 0.3
ROOMS = []   # (unit, type, u0, v0, u1, v1)
OPEN = set()
SKIP = set()
DOORS = []

def R(u, t, a, b, c, d): ROOMS.append((u, t, a, b, c, d))
def D(p, w, k): DOORS.append((p, w, k))
def _line(a,b,c,d):
    if abs(b-d) < 1e-6: return ('h', round(b,3), round(min(a,c),3), round(max(a,c),3))
    return ('v', round(a,3), round(min(b,d),3), round(max(b,d),3))
def O(a,b,c,d): OPEN.add(_line(a,b,c,d))
def SK(a,b,c,d): SKIP.add(_line(a,b,c,d))
def _hit(S, orient, coord, lo, hi):
    mid = (lo+hi)/2
    for (o,c,l,h) in S:
        if o==orient and abs(c-coord)<1e-6 and l-1e-6 <= mid <= h+1e-6:
            return True
    return False

TD = 0.30; TI = 0.28; TC = 0.22

# ---- public corridor under stair ----
R(None, 'corridor', 17.39, 1.50, 20.56, 3.06)
SK(17.50, 3.06, 20.40, 3.06)   # open to staircase for escape

# ---- unit 0 (west) ----
R(0, 'living',   12.60, 8.70, 19.00, 14.50)
R(0, 'corridor', 9.61, 8.70, 12.60, 14.50)     # hall upper (bedB access)
R(0, 'bedroom',  6.60, 8.70, 9.61, 14.32)      # b left wing
R(0, 'bedroom',  9.61, 3.06, 12.60, 8.70)      # a north-middle
R(0, 'corridor', 12.60, 3.06, 16.00, 5.00)     # hall north (L part1)
R(0, 'corridor', 12.60, 5.00, 14.00, 8.70)     # hall north (L part2)
R(0, 'kitchen',  14.00, 6.60, 16.00, 8.70)
R(0, 'bathroom', 14.00, 5.00, 16.00, 6.60)
R(0, 'corridor', 9.61, 1.50, 17.39, 3.06)      # hall band
R(0, 'corridor', 11.40, -2.91, 13.40, 1.50)    # hall spine
R(0, 'bathroom', 9.61, -2.91, 11.40, -0.90)    # bath b
R(0, 'storeroom',9.61, -0.90, 11.40, 1.50)
R(0, 'bedroom',  13.40, -2.91, 16.20, 1.50)    # c
R(0, 'bedroom',  16.20, -2.91, 19.00, 1.50)    # d
R(0, 'balcony',  13.01, -5.84, 19.00, -2.91)
O(14.00, 8.70, 16.00, 8.70)                    # kitchen open to living
O(12.60, 8.70, 14.00, 8.70)                    # hall north open to living
O(12.60, 5.00, 14.00, 5.00)                    # hall north p1/p2
O(12.60, 3.06, 16.00, 3.06)                    # hall band / hall north
O(11.40, 1.50, 13.40, 1.50)                    # hall band / hall spine

# ---- unit 1 (east) ----
R(1, 'living',   19.00, 8.70, 25.40, 14.50)
R(1, 'corridor', 25.40, 8.70, 28.28, 14.50)    # hall upper
R(1, 'bedroom',  28.28, 8.70, 31.25, 14.37)    # b right wing
R(1, 'bedroom',  25.40, 3.06, 28.28, 8.70)     # a
R(1, 'corridor', 21.95, 3.06, 25.40, 5.00)     # hall north p1
R(1, 'corridor', 24.00, 5.00, 25.40, 8.70)     # hall north p2
R(1, 'kitchen',  21.95, 6.60, 24.00, 8.70)
R(1, 'bathroom', 21.95, 5.00, 24.00, 6.60)
R(1, 'corridor', 20.56, 1.50, 28.28, 3.06)     # hall band
R(1, 'corridor', 24.60, -2.91, 26.60, 1.50)    # hall spine
R(1, 'bathroom', 26.60, -2.91, 28.28, -0.90)   # bath b
R(1, 'storeroom',26.60, -0.90, 28.28, 1.50)
R(1, 'bedroom',  21.80, -2.91, 24.60, 1.50)    # c
R(1, 'bedroom',  19.00, -2.91, 21.80, 1.50)    # d
R(1, 'balcony',  19.00, -5.84, 24.99, -2.91)
O(21.95, 8.70, 24.00, 8.70)
O(24.00, 8.70, 25.40, 8.70)
O(24.00, 5.00, 25.40, 5.00)
O(21.95, 3.06, 25.40, 3.06)
O(24.60, 1.50, 26.60, 1.50)

# ---- doors ----
D((17.39, 2.30), 1.0, 'entrance')   # unit0 -> hall band
D((20.56, 2.30), 1.0, 'entrance')   # unit1 -> hall band
# unit0
D((9.61, 12.00), 0.85, 'room')      # bedB <-> hall upper
D((12.60, 12.00), 0.85, 'room')     # hall upper <-> living
D((12.60, 4.00), 0.85, 'room')      # bedA <-> hall north
D((14.00, 5.80), 0.85, 'room')      # bathA <-> hall north
D((11.40, -1.80), 0.85, 'room')     # bathB <-> hall spine
D((11.40, 0.50), 0.85, 'room')      # store <-> hall spine
D((13.40, 0.00), 0.85, 'room')      # bedC <-> hall spine
D((16.70, 1.50), 0.85, 'room')      # bedD <-> hall band
D((15.00, -2.91), 0.85, 'room')     # balcony <-> bedC
# unit1
D((28.28, 12.00), 0.85, 'room')     # bedB1 <-> hall upper
D((25.40, 12.00), 0.85, 'room')     # hall upper <-> living
D((25.40, 4.00), 0.85, 'room')      # bedA1 <-> hall north
D((24.00, 5.80), 0.85, 'room')      # bathA1 <-> hall north
D((26.60, -1.80), 0.85, 'room')     # bathB1 <-> hall spine
D((26.60, 0.50), 0.85, 'room')      # store1 <-> hall spine
D((24.60, 0.00), 0.85, 'room')      # bedC1 <-> hall spine
D((21.00, 1.50), 0.85, 'room')      # bedD1 <-> hall band
D((22.50, -2.91), 0.85, 'room')     # balcony <-> bedC1

# ================= auto walls =================
core_u = unary_union([g for _, g in cores_uv])
def room_rect(r): return box(r[2], r[3], r[4], r[5])
def edges_of(r):
    u, t, a, b, c, d = r
    return [((a,b),(c,b)), ((c,b),(c,d)), ((c,d),(a,d)), ((a,d),(a,b))]
def neighbor_across(mid, outward):
    p = Point(mid[0]+outward[0]*0.15, mid[1]+outward[1]*0.15)
    if not poly_uv.contains(p): return 'exterior'
    if core_u.contains(p): return 'core'
    for r in ROOMS:
        if room_rect(r).contains(p): return r
    return 'gap'

def gen_walls():
    raw = []
    for r in ROOMS:
        u, typ = r[0], r[1]
        cx, cy = (r[2]+r[4])/2, (r[3]+r[5])/2
        for (p1, p2) in edges_of(r):
            orient, coord, lo, hi = _line(p1[0],p1[1],p2[0],p2[1])
            breaks = {lo, hi}
            for q in ROOMS:
                if orient == 'h':
                    if q[3] - 1e-6 <= coord <= q[5] + 1e-6:
                        for val in (q[2], q[4]):
                            if lo < val < hi: breaks.add(round(val,3))
                else:
                    if q[2] - 1e-6 <= coord <= q[4] + 1e-6:
                        for val in (q[3], q[5]):
                            if lo < val < hi: breaks.add(round(val,3))
            # split at core boundary intersections
            els = LineString([p1, p2])
            inter = els.intersection(core_u.boundary)
            geoms = []
            if inter.is_empty: pass
            elif hasattr(inter, 'geoms'): geoms = list(inter.geoms)
            else: geoms = [inter]
            for g in geoms:
                for cc in getattr(g, 'coords', []):
                    val = cc[0] if orient == 'h' else cc[1]
                    if lo < val < hi: breaks.add(round(val,3))
            bs = sorted(breaks)
            for a, b in zip(bs[:-1], bs[1:]):
                if b - a < 0.02: continue
                mid = (a+b)/2
                if orient == 'h':
                    m = (mid, coord); ow = (0, 1 if cy < coord else -1)
                    seg = ((a, coord), (b, coord))
                else:
                    m = (coord, mid); ow = (1 if cx < coord else -1, 0)
                    seg = ((coord, a), (coord, b))
                if _hit(SKIP, orient, coord, a, b): continue
                nb = neighbor_across(m, ow)
                if nb == 'exterior': continue
                if _hit(OPEN, orient, coord, a, b): t = 0.0
                elif nb == 'core': t = TC
                elif nb == 'gap': t = TD
                else:
                    v = nb[0]
                    t = TD if (u is None or v is None or u != v) else TI
                raw.append((seg[0], seg[1], t))
    groups = defaultdict(list)
    for p1, p2, t in raw:
        orient, coord, lo, hi = _line(p1[0],p1[1],p2[0],p2[1])
        groups[(orient, coord, t)].append((lo, hi))
    walls = []
    for (orient, coord, t), iv in groups.items():
        iv.sort(); merged = []
        for lo, hi in iv:
            if merged and lo <= merged[-1][1] + 1e-6:
                merged[-1][1] = max(merged[-1][1], hi)
            else: merged.append([lo, hi])
        for lo, hi in merged:
            if hi - lo < 0.02: continue
            if orient == 'h': walls.append(([(lo, coord), (hi, coord)], t))
            else: walls.append(([(coord, lo), (coord, hi)], t))
    return walls

WALLS = gen_walls()
# closed ring around core cluster; south opening only at stair face for escape
WALLS += [
    ([(16.00, 3.06), (16.00, 8.70)], TC),
    ([(21.95, 3.06), (21.95, 8.70)], TC),
    ([(16.00, 8.70), (21.95, 8.70)], TC),
    ([(16.00, 3.06), (17.50, 3.06)], TC),
    ([(20.40, 3.06), (21.95, 3.06)], TC),
]
def wall_poly(path, t):
    ls = LineString(path)
    return ls.buffer(0.001 if t==0 else t/2, cap_style=2, join_style=2)

def build(cut_doors=False):
    slab = unary_union([wall_poly(p, t) for p, t in WALLS])
    if cut_doors:
        for (p, w, k) in DOORS:
            cut = None
            for (path, t) in WALLS:
                if t == 0: continue
                ls = LineString(path)
                if ls.distance(Point(p)) <= t/2 + 0.02:
                    if abs(path[0][1]-path[-1][1]) < 1e-6:  # horizontal wall
                        cut = box(p[0]-w/2, p[1]-t/2-0.02, p[0]+w/2, p[1]+t/2+0.02)
                    else:
                        cut = box(p[0]-t/2-0.02, p[1]-w/2, p[0]+t/2+0.02, p[1]+w/2)
                    break
            if cut is None:
                cut = box(p[0]-w/2, p[1]-w/2, p[0]+w/2, p[1]+w/2)
            slab = slab.difference(cut)
    facade = poly_uv.difference(poly_uv.buffer(-FAC, join_style=2))
    free = poly_uv.difference(facade).difference(slab).difference(core_u)
    polys = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    return polys, facade

def main():
    polys, facade = build()
    # map each room center to a polygon; dedup labels per polygon
    poly_label = {}
    problems = []
    for unit, typ, u0, v0, u1, v1 in ROOMS:
        c = Point((u0+u1)/2, (v0+v1)/2)
        hits = [i for i, p in enumerate(polys) if p.contains(c)]
        if len(hits) != 1:
            problems.append((unit, typ, [round(x,2) for x in c.coords[0]], len(hits)))
            continue
        i = hits[0]
        if i not in poly_label:
            poly_label[i] = (unit, typ)
    for pr in problems: print('LABEL PROBLEM', pr)
    areas = defaultdict(list)
    for i, (unit, typ) in poly_label.items():
        areas[unit].append((typ, polys[i].area))
    for unit in sorted(areas, key=lambda x: (x is None, x)):
        net = sum(a for t, a in areas[unit] if t != 'balcony')
        print('unit', unit, 'NET %.1f' % net)
        for t, a in sorted(areas[unit]): print('   %-10s %.2f' % (t, a))
    claimed = unary_union([polys[i] for i in poly_label])
    covered = unary_union([claimed, facade, core_u] + [wall_poly(p, t) for p, t in WALLS])
    print('coverage %.4f  unused %.2f' % (covered.area/poly_uv.area, poly_uv.area-covered.area))
    unused = poly_uv.difference(covered)
    for g in (unused.geoms if isinstance(unused, MultiPolygon) else [unused]):
        if g.area > 0.1:
            print('  unused %.2f at %s' % (g.area, [round(x,2) for x in g.centroid.coords[0]]))
    out = {'facade': FAC, 'walls': [], 'labels': [], 'doors': []}
    for p, t in WALLS:
        out['walls'].append({'path': [[round(x,2) for x in to_xy(q)] for q in p], 'thickness': t})
    for i, (unit, typ) in poly_label.items():
        c = to_xy(polys[i].representative_point().coords[0])
        lab = {'at': [round(c[0],2), round(c[1],2)], 'type': typ}
        if unit is not None: lab['unit'] = unit
        out['labels'].append(lab)
    for p, w, k in DOORS:
        q = to_xy(p)
        out['doors'].append({'at': [round(q[0],2), round(q[1],2)], 'width': w, 'kind': k})
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    print('wrote layout.json; labels', len(poly_label), 'walls', len(WALLS))

if __name__ == '__main__':
    main()
