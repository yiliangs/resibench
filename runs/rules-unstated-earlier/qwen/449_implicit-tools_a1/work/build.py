import json, math
from common import *
from shapely.geometry import LineString, MultiLineString, box, Point
from shapely.ops import unary_union, polygonize

FAC = 0.3
INT = OUT_UV.buffer(-FAC, join_style=2)
FAC_CENTER = OUT_UV.buffer(-FAC/2, join_style=2)

def clip_path(pts):
    ln = LineString(pts)
    inter = ln.intersection(FAC_CENTER)
    parts = []
    if inter.is_empty: return parts
    geoms = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for g in geoms:
        if g.geom_type == 'LineString' and g.length > 0.05:
            parts.append(list(g.coords))
    return parts

WALLS = []; LABELS = []; DOORS = []
def W(pts, t): WALLS.append((pts, t))
def H(v, u0, u1, t): W([(u0, v), (u1, v)], t)
def V(u, v0, v1, t): W([(u, v0), (u, v1)], t)
def L(u, v, ty, un=None): LABELS.append((u, v, ty, un))
def D(u, v, w, k): DOORS.append((u, v, w, k))

# ---------------- global demising (t=0.2) ----------------
V(15.36, -3, 24, 0.2)
V(26.8, -3, 24, 0.2)
H(15.07, 15.36, 26.8, 0.2)
H(5.55, 15.36, 26.8, 0.2)
H(10.3, 3.5, 15.36, 0.2)
H(10.3, 26.8, 37, 0.2)

# ---------------- core enclosure (t=0.15, offset 0.075 out) ----------------
o = 0.10
V(16.86-o, 8.6-o, 12.04+o, 0.15)
H(8.6-o, 16.86-o, 21.02+o, 0.15)
H(12.04+o, 16.86-o, 21.02+o, 0.15)
H(8.6-o, 22.0-o, 24.56+o, 0.15)
H(12.08+o, 22.0-o, 24.56+o, 0.15)
V(24.56+o, 8.6-o, 12.08+o, 0.15)
D(18.9, 8.6-o, 1.0, 'room')
D(24.56+o, 9.42, 0.9, 'room')
D(24.56+o, 11.25, 0.9, 'room')
L(25.6, 10.3, 'corridor')

# ---------------- unit 4 : NW west, 4.5, 103 ----------------
V(10.5, 10.3, 15.4, 0.2)
V(10.5, 15.4, 18.6, 0.0)
V(10.5, 18.6, 23.0, 0.2)
H(15.4, 3.5, 10.5, 0.2)
H(12.9, 3.5, 10.5, 0.2)
H(18.6, 10.5, 15.36, 0.2)
H(15.4, 10.5, 15.36, 0.2)
V(13.4, 15.4, 18.6, 0.2)
H(11.6, 10.5, 15.36, 0.2)
V(13.4, 11.6, 13.4, 0.2)
H(13.4, 13.4, 15.36, 0.2)
L(7.8, 18.5, 'living', 4); L(7.8, 14.1, 'bedroom', 4); L(7.8, 11.6, 'bedroom', 4)
L(12.9, 20.3, 'bedroom', 4); L(11.9, 17.0, 'kitchen', 4); L(14.4, 17.0, 'bathroom', 4)
L(12.0, 14.4, 'corridor', 4); L(12.9, 10.9, 'storeroom', 4); L(14.4, 12.5, 'bathroom', 4)
D(15.36, 14.2, 1.0, 'entrance')
D(10.5, 14.2, 0.8, 'room'); D(10.5, 12.25, 0.8, 'room')
D(12.9, 11.6, 0.8, 'room'); D(11.9, 15.4, 0.8, 'room'); D(14.4, 15.4, 0.8, 'room')
D(10.5, 20.0, 0.8, 'room'); D(10.5, 17.0, 1.2, 'room'); D(14.4, 13.4, 0.8, 'room')

# ---------------- unit 5 : SW west, 4.5, 102 ----------------
V(10.5, 5.2, 10.3, 0.2)
V(10.5, 2.0, 5.2, 0.0)
V(10.5, -2.5, 2.0, 0.2)
H(5.2, 3.5, 10.5, 0.2)
H(7.7, 3.5, 10.5, 0.2)
H(2.0, 10.5, 15.36, 0.2)
H(5.2, 10.5, 15.36, 0.2)
V(13.4, 2.0, 5.2, 0.2)
H(9.0, 10.5, 15.36, 0.2)
V(13.4, 7.2, 9.0, 0.2)
H(7.2, 13.4, 15.36, 0.2)
L(7.8, 1.8, 'living', 5); L(7.8, 6.4, 'bedroom', 5); L(7.8, 9.0, 'bedroom', 5)
L(12.9, 0.2, 'bedroom', 5); L(11.9, 3.6, 'kitchen', 5); L(14.4, 3.6, 'bathroom', 5)
L(12.0, 6.2, 'corridor', 5); L(12.9, 9.7, 'storeroom', 5); L(14.4, 8.1, 'bathroom', 5)
D(15.36, 6.6, 1.0, 'entrance')
D(10.5, 6.4, 0.8, 'room'); D(10.5, 8.3, 0.8, 'room')
D(12.9, 9.0, 0.8, 'room'); D(11.9, 5.2, 0.8, 'room'); D(14.4, 5.2, 0.8, 'room')
D(10.5, 0.5, 0.8, 'room'); D(10.5, 3.6, 1.2, 'room'); D(14.4, 7.2, 0.8, 'room')

# ---------------- unit 0 : NE east, 3.5, 73 ----------------
V(28.3, 10.3, 16.0, 0.12)
H(13.2, 28.3, 31.2, 0.12)
V(31.2, 10.3, 23.0, 0.12)
H(16.0, 26.8, 31.2, 0.0)
H(17.0, 31.2, 37, 0.12)
L(28.9, 18.8, 'living', 0); L(29.9, 14.6, 'kitchen', 0); L(29.2, 11.6, 'bathroom', 0)
L(27.5, 12.3, 'corridor', 0); L(33.2, 19.2, 'bedroom', 0); L(33.2, 14.0, 'bedroom', 0)
D(26.8, 12.3, 1.0, 'entrance')
D(28.3, 11.6, 0.8, 'room'); D(28.3, 14.6, 0.8, 'room')
D(31.2, 19.0, 0.8, 'room'); D(31.2, 16.5, 0.8, 'room')
D(29.9, 16.0, 1.2, 'room'); D(27.5, 16.0, 1.2, 'room')

# ---------------- unit 2 : SE east, 3.5, 74 ----------------
V(28.3, 4.6, 10.3, 0.12)
H(7.4, 28.3, 31.2, 0.12)
V(31.2, -2.5, 10.3, 0.12)
H(4.6, 26.8, 31.2, 0.0)
H(3.6, 31.2, 37, 0.12)
L(28.9, 1.8, 'living', 2); L(29.9, 6.0, 'kitchen', 2); L(29.2, 9.0, 'bathroom', 2)
L(27.5, 8.0, 'corridor', 2); L(33.2, 1.4, 'bedroom', 2); L(33.2, 6.2, 'bedroom', 2)
D(26.8, 8.0, 1.0, 'entrance')
D(28.3, 9.0, 0.8, 'room'); D(28.3, 6.0, 0.8, 'room')
D(31.2, 1.6, 0.8, 'room'); D(31.2, 4.1, 0.8, 'room')
D(29.9, 4.6, 1.2, 'room'); D(27.5, 4.6, 1.2, 'room')

# ---------------- unit 1 : north, 2.5, 56 ----------------
V(19.8, 15.07, 20.5, 0.16)
H(16.6, 19.8, 26.8, 0.16)
V(22.0, 16.6, 21.5, 0.16)
V(24.0, 16.6, 22.5, 0.16)
H(19.2, 22.0, 24.0, 0.16)
L(17.5, 17.6, 'living', 1); L(23.5, 15.9, 'corridor', 1)
L(20.9, 18.4, 'kitchen', 1); L(23.1, 18.0, 'bathroom', 1)
L(23.1, 20.2, 'storeroom', 1); L(25.3, 19.4, 'bedroom', 1)
D(24.5, 15.07, 1.0, 'entrance')
D(19.8, 15.9, 0.8, 'room'); D(20.9, 16.6, 0.8, 'room'); D(23.1, 16.6, 0.8, 'room')
D(25.3, 16.6, 0.8, 'room'); D(22.0, 19.7, 0.8, 'room')

# ---------------- unit 3 : south, 2.5, 56 ----------------
V(19.8, 0.2, 5.55, 0.16)
H(4.1, 19.8, 26.8, 0.16)
V(22.0, -0.8, 4.1, 0.16)
V(24.0, -2.0, 4.1, 0.16)
H(1.5, 22.0, 24.0, 0.16)
L(17.5, 3.1, 'living', 3); L(23.5, 4.9, 'corridor', 3)
L(20.9, 2.3, 'kitchen', 3); L(23.1, 2.7, 'bathroom', 3)
L(23.1, 0.5, 'storeroom', 3); L(25.3, 1.3, 'bedroom', 3)
D(24.5, 5.55, 1.0, 'entrance')
D(19.8, 4.9, 0.8, 'room'); D(20.9, 4.1, 0.8, 'room'); D(23.1, 4.1, 0.8, 'room')
D(25.3, 4.1, 0.8, 'room'); D(22.0, 1.0, 0.8, 'room')

# ================= engine =================
def build():
    bands = []; zero = []; clipped = []
    for pts, t in WALLS:
        for cp in clip_path(pts):
            clipped.append((cp, t))
            if t > 0:
                bands.append(LineString(cp).buffer(t/2, cap_style=2, join_style=2))
            else:
                zero.append(LineString(cp))
    solid = unary_union(bands + CORES_UV)
    base = INT.difference(solid)
    if zero:
        base = base.difference(unary_union([z.buffer(0.001, cap_style=2) for z in zero]))
    polys = list(base.geoms) if hasattr(base, 'geoms') else [base]
    return polys, clipped

def spaces():
    polys, clipped = build()
    rooms = []   # (poly, type, unit)
    unl = []
    for p in polys:
        hit = None
        for (u, v, ty, un) in LABELS:
            if p.contains(Point(u, v)):
                hit = (ty, un); break
        if hit is None:
            if p.area > 0.05: unl.append(p)
        else:
            rooms.append((p, hit[0], hit[1]))
    return rooms, unl, clipped

def report():
    rooms, unl, clipped = spaces()
    print('--- rooms ---')
    nets = {}
    for p, ty, un in sorted(rooms, key=lambda r: (r[2] is None, r[2] if r[2] is not None else -1, r[1])):
        fac = p.distance(INT.boundary) < 0.02
        print('unit %-4s %-10s %6.2f  facade=%s  bbox=%s' % (un, ty, p.area, fac,
              tuple(round(b,1) for b in p.bounds)))
        if un is not None: nets[un] = nets.get(un, 0) + p.area
    print('--- nets vs target ---')
    for pr in INP['programme']:
        u = pr['unit_index']
        print('unit %d  net %6.2f  target %3d  diff %+5.2f' % (u, nets.get(u, 0), pr['net_area'], nets.get(u, 0)-pr['net_area']))
    print('unlabeled %.2f in %d' % (sum(p.area for p in unl), len(unl)))
    for p in unl: print('   unl %.2f at (%.2f,%.2f)' % (p.area, p.centroid.x, p.centroid.y))
    # door checks + connectivity
    def find_room(pt):
        for p, ty, un in rooms:
            if p.contains(pt) or p.distance(pt) < 0.03: return (ty, un)
        return None
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    keys = [(ty, un) for p, ty, un in rooms]
    print('--- doors ---')
    for (u, v, w, k) in DOORS:
        pt = Point(u, v)
        seg = None
        for cp, t in clipped:
            ln = LineString(cp)
            if ln.distance(pt) < 0.02:
                seg = (ln, t); break
        if seg is None:
            print('  NOT ON WALL', u, v, k); continue
        ln, t = seg
        # direction along wall near pt
        d = ln.interpolate(ln.project(pt))
        eps = 0.05
        a = ln.interpolate(max(0, ln.project(pt)-eps)); b = ln.interpolate(min(ln.length, ln.project(pt)+eps))
        dx, dy = b.x-a.x, b.y-a.y
        n = math.hypot(dx, dy)
        nx, ny = -dy/n, dx/n
        off = t/2 + 0.06
        r1 = find_room(Point(u+nx*off, v+ny*off))
        r2 = find_room(Point(u-nx*off, v-ny*off))
        if r1 is None or r2 is None:
            print('  DOOR MISSING SIDE', u, v, k, r1, r2)
        else:
            union(r1, r2)
    # zero-thickness open adjacency
    for cp, t in clipped:
        if t == 0:
            ln = LineString(cp)
            for f in [0.25, 0.5, 0.75]:
                q = ln.interpolate(f, normalized=True)
                a = ln.interpolate(max(0, ln.project(q)-0.05)); b = ln.interpolate(min(ln.length, ln.project(q)+0.05))
                dx, dy = b.x-a.x, b.y-a.y; n = math.hypot(dx, dy); nx, ny = -dy/n, dx/n
                r1 = find_room(Point(q.x+nx*0.05, q.y+ny*0.05)); r2 = find_room(Point(q.x-nx*0.05, q.y-ny*0.05))
                if r1 and r2: union(r1, r2)
    pub = ('corridor', None)
    print('--- connectivity ---')
    for kk in keys:
        if find(kk) != find(pub):
            print('  NOT CONNECTED', kk)
    # room count check
    print('--- programme ---')
    for pr in INP['programme']:
        u = pr['unit_index']
        beds = sum(1 for p, ty, un in rooms if un == u and ty == 'bedroom')
        liv = sum(1 for p, ty, un in rooms if un == u and ty == 'living')
        kit = sum(1 for p, ty, un in rooms if un == u and ty == 'kitchen')
        bath = sum(1 for p, ty, un in rooms if un == u and ty == 'bathroom')
        expect_beds = int(pr['rooms'] - 1.5)
        ok = (beds == expect_beds and liv == 1 and kit == 1 and bath >= 1)
        print('unit %d beds %d/%d liv %d kit %d bath %d  %s' % (u, beds, expect_beds, liv, kit, bath, 'OK' if ok else 'BAD'))
    return nets

if __name__ == '__main__':
    report()
