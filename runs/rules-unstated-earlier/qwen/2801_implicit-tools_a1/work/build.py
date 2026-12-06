import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize, transform as shp_transform
from shapely import affinity
from geom import OUT, OUT_UV, CORES, to_uv, to_xy, DATA

import os
FAC = float(os.environ.get('FAC', 0.45))
TH_CORE = float(os.environ.get('TH_CORE', 0.18))
TH_DEMISE = float(os.environ.get('TH_DEMISE', 0.35))
TH_INT = float(os.environ.get('TH_INT', 0.25))
# core bounds in uv
def cb(t):
    for tt, p in CORES:
        if tt == t:
            pass
st1 = [p for t, p in CORES if t == 'staircase' and p.bounds[0] < 20][0]
st2 = [p for t, p in CORES if t == 'staircase' and p.bounds[0] > 20][0]
shafts = [p for t, p in CORES if t == 'shaft']
S1 = st1.bounds  # (12.079, 9.363, 14.589, 14.493)
S2 = st2.bounds
U_E0, U_E1 = S1[0], S1[2]          # 12.079, 14.589  landing1 u-range
U_E2, U_E3 = S2[0], S2[2]          # 33.926, 36.438
V_L1, V_L2 = S1[1], S2[1]          # 9.363, 9.376 landing top (stair west face)

# tunable demising lines
U_01 = float(os.environ.get('U_01', 13.5))     # unit0|unit1 strip split
U_12 = float(os.environ.get('U_12', 24.3))     # unit1|unit2
U_23 = float(os.environ.get('U_23', 35.45))    # unit2|unit3 strip split

# v bands
V_H0, V_H1 = 4.40, 5.65   # hall strip (1.25 band -> 1.0 m clear with 0.25 walls)
V_W1 = 7.8                # wet | east
V_LAND_BOT = 7.8          # landing bottom / strip top (clear of shaft tops ~7.51)
V_NOOK = 9.36

def R(u0, u1, v0, v1):
    return box(min(u0, u1), min(v0, v1), max(u0, u1), max(v0, v1))

rooms = []   # (unit, type, polygon_uv)
open_pairs = set()
doors_uv = []  # (u, v, width, kind)

def add(unit, typ, poly):
    rooms.append((unit, typ, poly))

def make_unit(idx, Uentry, mirrored, Lfar, s, hall_strip_ext):
    # local t from entry end into unit; u = Uentry - t if mirrored else Uentry + t
    def U(t0, t1, v0, v1):
        if mirrored:
            return R(Uentry - t1, Uentry - t0, v0, v1)
        return R(Uentry + t0, Uentry + t1, v0, v1)
    def Pt(t, v):
        return (Uentry - t if mirrored else Uentry + t, v)
    hall = U(-hall_strip_ext, Lfar, V_H0, V_H1).union(U(0, 1.5, V_H1, V_NOOK))
    living = U(0, 5.0, V_W1, 14.2).difference(U(0, 1.5, V_W1, V_NOOK))
    kitchen = U(5.0, 7.6, V_W1, 14.2)
    dining = U(7.6, Lfar, V_W1, 14.2)
    bedA = U(-s, 3.2, -2.0, V_H0)
    bedB = U(3.2, 6.0, -2.0, V_H0)
    bedC = U(6.0, Lfar, -2.0, V_H0)
    bath = U(1.5, 4.2, V_H1, V_W1)
    wc = U(4.2, 5.7, V_H1, V_W1)
    store = U(5.7, 7.6, V_H1, V_W1)
    bath2 = U(7.6, Lfar, V_H1, V_W1)
    add(idx, 'corridor', hall)
    add(idx, 'living', living)
    add(idx, 'kitchen', kitchen)
    add(idx, 'dining', dining)
    add(idx, 'bedroom', bedA)
    add(idx, 'bedroom', bedB)
    add(idx, 'bedroom', bedC)
    add(idx, 'bathroom', bath)
    add(idx, 'bathroom', wc)
    add(idx, 'storeroom', store)
    add(idx, 'bathroom', bath2)
    if hall_strip_ext > 0:   # units 1,3: store2 in strip above hall
        store2 = U(-s, 0, V_H1, V_LAND_BOT)
        d_store2 = Pt(-0.5, V_H1)
    else:                    # units 0,2: store2 fills strip v4.45-7.5
        store2 = U(-s, 0, V_H0, V_LAND_BOT)
        d_store2 = Pt(0.0, 5.0)
    add(idx, 'storeroom', store2)
    open_pairs.add((idx, 'kitchen', idx, 'dining'))
    # doors
    doors_uv.append((Pt(0, 8.55), 1.0, 'entrance'))
    for t, v, w in [(1.5, 8.6, 0.9), (1.6, V_H0, 0.8), (4.9, V_H0, 0.8),
                    (8.2, V_H0, 0.8), (2.8, V_H1, 0.8), (4.9, V_H1, 0.7),
                    (6.6, V_H1, 0.7), (8.6, V_W1, 0.8), (5.0, 8.6, 0.9)]:
        doors_uv.append((Pt(t, v), w, 'room'))
    doors_uv.append((d_store2, 0.7, 'room'))

L0 = U_E0 - OUT_UV.bounds[0]
L1 = U_12 - U_E1
L2 = U_E2 - U_12
L3 = OUT_UV.bounds[2] - U_E3
make_unit(0, U_E0, True,  L0 + 2, U_01 - U_E0, 0)
make_unit(1, U_E1, False, L1,     U_E1 - U_01, U_E1 - U_01)
make_unit(2, U_E2, True,  L2,     U_23 - U_E2, 0)
make_unit(3, U_E3, False, L3,     U_E3 - U_23, U_E3 - U_23)

# public landings
land1 = R(U_E0, U_E1, V_LAND_BOT, V_L1 + 0.05)
land2 = R(U_E2, U_E3, V_LAND_BOT, V_L2 + 0.05)
add(None, 'corridor', land1)
add(None, 'corridor', land2)
doors_uv.append((( (U_E0+U_E1)/2, V_L1 - TH_CORE/2), 1.2, 'room'))
doors_uv.append((( (U_E2+U_E3)/2, V_L2 - TH_CORE/2), 1.2, 'room'))

# clip rooms to outline, subtract cores
cores_union = unary_union([p for _, p in CORES])
clean = []
for unit, typ, p in rooms:
    p = p.intersection(OUT_UV).difference(cores_union)
    if hasattr(p, 'geoms'):
        gs = [g for g in p.geoms if g.area > 1e-4]
        p = unary_union(gs) if gs else p
    clean.append((unit, typ, p))
rooms = clean
for unit, typ, p in rooms:
    if hasattr(p, 'geoms'):
        print('MULTI', unit, typ, [round(g.area, 2) for g in p.geoms])

# ---- derive walls ----
def other_side(mid, normal, eps=0.02):
    for sgn in (1, -1):
        q = Point(mid[0] + normal[0]*eps*sgn, mid[1] + normal[1]*eps*sgn)
        yield sgn, q

def room_at(q):
    for i, (unit, typ, p) in enumerate(rooms):
        if p.covers(q):
            return i
    return None

def core_at(q):
    for j, (_, p) in enumerate(CORES):
        if p.covers(q):
            return j
    return None

segs = {}  # (rounded coords, thickness) -> kind
def key_seg(a, b, th):
    a = (round(a[0], 4), round(a[1], 4)); b = (round(b[0], 4), round(b[1], 4))
    if a > b: a, b = b, a
    return (a, b, th)

def emit(a, b, th):
    segs[key_seg(a, b, th)] = th

def boundary_segments(poly):
    polys = list(poly.geoms) if hasattr(poly, 'geoms') else [poly]
    out = []
    for pp in polys:
        rings = [pp.exterior] + list(pp.interiors)
        for ring in rings:
            cs = list(ring.coords)
            for i in range(len(cs)-1):
                out.append((cs[i], cs[i+1]))
    return out

for i, (unit, typ, p) in enumerate(rooms):
    for a, b in boundary_segments(p):
        if Point(a).distance(Point(b)) < 1e-6:
            continue
        mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        dx, dy = b[0]-a[0], b[1]-a[1]
        ln = math.hypot(dx, dy); nx, ny = -dy/ln, dx/ln
        sides = {}
        for sgn, q in other_side(mid, (nx, ny)):
            ri = room_at(q)
            if ri is not None:
                sides[sgn] = ('room', ri)
            elif core_at(q) is not None:
                sides[sgn] = ('core', core_at(q))
            elif OUT_UV.covers(q):
                sides[sgn] = ('gap', None)
            else:
                sides[sgn] = ('out', None)
        s1, s2 = sides[1], sides[-1]
        # ignore segments interior to same room (union artifacts)
        if s1[0] == 'room' and s2[0] == 'room' and s1[1] == s2[1]:
            continue
        if s1[0] == 'out' or s2[0] == 'out':
            continue  # facade edge
        if s1[0] == 'core' or s2[0] == 'core':
            # core wall: offset 0.05 toward room side
            rsgn = 1 if s1[0] == 'room' else -1
            off = TH_CORE/2
            a2 = (a[0]+nx*off*rsgn, a[1]+ny*off*rsgn)
            b2 = (b[0]+nx*off*rsgn, b[1]+ny*off*rsgn)
            emit(a2, b2, TH_CORE)
            continue
        if s1[0] == 'gap' or s2[0] == 'gap':
            continue
        # room | room
        i1, i2 = s1[1], s2[1]
        u1, t1, _ = rooms[i1]; u2, t2, _ = rooms[i2]
        if (u1, t1, u2, t2) in open_pairs or (u2, t2, u1, t1) in open_pairs:
            th = 0.0
        elif u1 != u2:
            th = TH_DEMISE
        else:
            th = TH_INT
        emit(a, b, th)

# merge collinear segments of same thickness
from collections import defaultdict
groups = defaultdict(list)
for (a, b, th) in segs:
    groups[th].append((a, b))

def merge_collinear(segs_list):
    lines = defaultdict(list)
    for a, b in segs_list:
        dx, dy = b[0]-a[0], b[1]-a[1]
        ln = math.hypot(dx, dy)
        d = (round(dx/ln, 6), round(dy/ln, 6))
        if d[0] < 0 or (d[0] == 0 and d[1] < 0):
            d = (-d[0], -d[1])
        c = round(-d[1]*a[0] + d[0]*a[1], 4)
        lines[(d, c)].append((a, b))
    out = []
    for (d, c), ss in lines.items():
        ivs = []
        for a, b in ss:
            ta = d[0]*a[0] + d[1]*a[1]
            tb = d[0]*b[0] + d[1]*b[1]
            if ta <= tb:
                ivs.append((ta, tb, a, b))
            else:
                ivs.append((tb, ta, b, a))
        ivs.sort(key=lambda x: x[0])
        clo, chi, clp, chp = ivs[0]
        for lo, hi, lp, hp in ivs[1:]:
            if lo <= chi + 1e-3:
                if hi > chi:
                    chi, chp = hi, hp
            else:
                out.append((clp, chp))
                clo, chi, clp, chp = lo, hi, lp, hp
        out.append((clp, chp))
    return out

walls_uv = []
for th, ss in groups.items():
    for a, b in merge_collinear(ss):
        walls_uv.append((a, b, th))

# trim facade-touching endpoints inward by 0.15 along direction
def trim_facade(a, b):
    res = [a, b]
    for idx in (0, 1):
        p = res[idx]
        if OUT_UV.boundary.distance(Point(p)) < 0.02:
            other = res[1-idx]
            dx, dy = p[0]-other[0], p[1]-other[1]
            ln = math.hypot(dx, dy)
            if ln > 0.3:
                res[idx] = (p[0]-dx/ln*FAC/2, p[1]-dy/ln*FAC/2)
    return tuple(res)

walls_uv = [(trim_facade(a, b), th) for (a, b, th) in walls_uv]

# ---- compute faces in uv, assign labels & areas ----
from shapely.ops import split as shp_split
interior_uv = OUT_UV.buffer(-FAC, join_style=2)
facade_band_uv = OUT_UV.difference(interior_uv)
wbufs, zlines = [], []
for (a, b), th in walls_uv:
    ln = LineString([a, b])
    if th > 0:
        wbufs.append(ln.buffer(th/2, cap_style=2, join_style=2))
    else:
        zlines.append(ln)
solid_uv = unary_union(wbufs + [p for _, p in CORES] + [facade_band_uv])
free_uv = OUT_UV.difference(solid_uv)
faces = list(free_uv.geoms) if hasattr(free_uv, 'geoms') else [free_uv]
final_faces = []
for poly in faces:
    stack = [poly]
    for zl in zlines:
        nxt = []
        for pp in stack:
            if pp.intersects(zl):
                try:
                    parts = shp_split(pp, zl)
                    nxt.extend([g for g in parts.geoms if g.area > 1e-6])
                except Exception:
                    nxt.append(pp)
            else:
                nxt.append(pp)
        stack = nxt
    final_faces.extend(stack)

# match each room to face of max overlap
face_label = [None]*len(final_faces)
unit_area = {}
for unit, typ, p in rooms:
    best, ba = None, 0
    for j, f in enumerate(final_faces):
        a = p.intersection(f).area
        if a > ba:
            ba, best = a, j
    if best is None or ba < 0.5*p.area:
        print('WARN room match weak', unit, typ, ba, p.area)
    if face_label[best] is not None:
        print('WARN face double-labeled', unit, typ)
    face_label[best] = (unit, typ)
    if unit is not None:
        unit_area[unit] = unit_area.get(unit, 0) + final_faces[best].area
for j, f in enumerate(final_faces):
    if face_label[j] is None and f.area > 0.05:
        print('WARN unlabeled face', round(f.area, 3), tuple(round(v,2) for v in f.bounds))
for u in sorted(unit_area):
    tgt = DATA['programme'][u]['net_area']
    print('unit %d net %.2f diff %+.2f (%+.1f%%)' % (u, unit_area[u], unit_area[u]-tgt, 100*(unit_area[u]-tgt)/tgt))

# verify doors lie on a wall centerline (uv)
for (u, v), w, kind in doors_uv:
    p = Point(u, v)
    if not any(LineString([a, b]).distance(p) < 0.02 for (a, b), th in walls_uv):
        print('WARN door off wall uv', round(u,3), round(v,3), kind)

# ---- transform to xy, round ----
def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

walls_out = []
for (a, b), th in walls_uv:
    ax, ay = to_xy(a); bx, by = to_xy(b)
    walls_out.append({"path": [r2((ax, ay)), r2((bx, by))], "thickness": th})

labels_out = []
for j, f in enumerate(final_faces):
    if face_label[j] is None:
        continue
    unit, typ = face_label[j]
    inner = f.buffer(-0.12)
    q = (inner if not inner.is_empty else f).representative_point()
    x, y = to_xy((q.x, q.y))
    lab = {"at": r2((x, y)), "type": typ}
    if unit is not None:
        lab["unit"] = unit
    labels_out.append(lab)

doors_out = []
for (u, v), w, kind in doors_uv:
    x, y = to_xy((u, v))
    doors_out.append({"at": r2((x, y)), "width": w, "kind": kind})

result = {"facade": FAC, "walls": walls_out, "labels": labels_out, "doors": doors_out}
json.dump(result, open('/home/agent/work/layout.json', 'w'), indent=1)
print('rooms', len(rooms), 'walls', len(walls_out), 'doors', len(doors_out))
