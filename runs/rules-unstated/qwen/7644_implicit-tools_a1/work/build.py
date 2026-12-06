import json, math, itertools
import numpy as np
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box
from shapely.ops import unary_union, linemerge, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(-29.24)
C, S = math.cos(TH), math.sin(TH)
R = np.array([[C, S], [-S, C]])          # original -> rotated
RI = R.T                                # rotated -> original
OUT = Polygon(data['outline'])
OUTR = Polygon(np.array(data['outline']) @ R.T)
CORES = [Polygon(c['polygon']) for c in data['cores']]
CORESR = [Polygon(np.array(c['polygon']) @ R.T) for c in data['cores']]
FAC = 0.32

def to_orig(p):
    q = np.array(p) @ RI.T
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

def rect(s0, t0, s1, t1):
    return box(s0, t0, s1, t1)

# ---------------- block parameters (rotated frame) ----------------
BLOCKS = [
    dict(W=20.95, E=39.10, S=23.57, Nw=33.27, Ne=33.05,
         sw=28.64, se=31.07, ts=28.29, tn=32.95,
         pw=24.37, pt=21.91, qw=35.03, qe=38.60, qt=21.63,
         uW=1, uE=0, delta=0.84),
    dict(W=2.80, E=20.95, S=26.46, Nw=36.09, Ne=35.85,
         sw=10.48, se=12.96, ts=31.12, tn=35.77,
         pw=6.23, pt=24.67, qw=16.89, qe=20.74, qt=24.42,
         uW=4, uE=2, delta=0.33),
    dict(W=-15.46, E=2.80, S=29.29, Nw=38.93, Ne=38.68,
         sw=-7.48, se=-5.08, ts=33.93, tn=38.61,
         pw=-11.85, pt=27.47, qw=-1.20, qe=2.59, qt=27.21,
         uW=5, uE=3, delta=0.43),
]

rooms = []   # (poly, type, unit)  unit None = public
doors = []   # (s, t, width, kind)

def add(poly, typ, unit):
    p = poly.intersection(OUTR)
    for c in CORESR:
        p = p.difference(c.buffer(0.10, join_style=2))
    if p.area > 0.05:
        rooms.append((p, typ, unit))

for b in BLOCKS:
    W, E, Sv, Nw, Ne = b['W'], b['E'], b['S'], b['Nw'], b['Ne']
    sw, se, ts = b['sw'], b['se'], b['ts']
    pw, pt = b['pw'], b['pt']
    qw, qe, qt = b['qw'], b['qe'], b['qt']
    HW = sw - 1.80          # hall west wall
    he = se - b['delta']    # hall east wall (south of core)
    swl = sw - 0.10         # core west wall centreline
    ser = se + 0.10         # core east wall centreline
    tsl = ts - 0.10         # core south wall centreline
    uW, uE = b['uW'], b['uE']
    band = tsl + 1.21       # top of west-unit corridor band
    kit_t = Sv + 3.20       # west kitchen / corridor split
    lk = pw + 0.45          # living / kitchen boundary
    # ---- public hall ----
    add(rect(HW, Sv, he, tsl), 'corridor', None)
    # ---- west unit (2.5) ----
    living = rect(W, Sv, lk, tsl).union(rect(W, pt, pw, Sv))
    add(living, 'living', uW)
    add(rect(lk, Sv, HW, kit_t), 'kitchen', uW)
    corr = rect(lk, kit_t, HW, tsl).union(rect(W, tsl, swl, band))
    add(corr, 'corridor', uW)
    add(rect(pw, band, swl, Nw), 'bedroom', uW)
    add(rect(pw - 1.97, band, pw, Nw), 'bathroom', uW)
    add(rect(W, band, pw - 1.97, Nw), 'storeroom', uW)
    # ---- east unit (3.5) ----
    kit_t2 = Sv + 2.43
    hall_t = tsl + 1.60
    hx = ser + 1.60         # unit hall / living boundary
    add(rect(he, Sv, ser + 3.33, kit_t2), 'kitchen', uE)
    add(rect(he, kit_t2, hx, hall_t), 'corridor', uE)
    liv = rect(hx, kit_t2, E, tsl).union(rect(ser + 3.33, Sv, E, kit_t2))
    liv = liv.union(rect(qw, qt, E, Sv))
    add(liv, 'living', uE)
    add(rect(hx, tsl, E - 3.20, hall_t), 'corridor', uE)
    add(rect(E - 3.20, tsl, E, hall_t), 'bathroom', uE)
    add(rect(ser, hall_t, ser + 3.90, Ne), 'bedroom', uE)
    add(rect(ser + 3.90, hall_t, E, Ne), 'bedroom', uE)
    # ---- doors ----
    doors.append(((sw + he) / 2, tsl, 1.10, 'room'))          # hall <-> stair
    doors.append((HW, kit_t + 0.7, 0.95, 'entrance'))         # hall <-> west unit
    doors.append((he, kit_t2 + 1.2, 0.95, 'entrance'))        # hall <-> east unit
    # west unit internal
    doors.append(((lk + HW) / 2, kit_t, 0.85, 'room'))        # corr <-> kitchen
    doors.append((lk, kit_t + 0.7, 0.90, 'room'))             # corr <-> living
    doors.append((pw + 1.9, band, 0.85, 'room'))              # corr <-> bedroom
    doors.append((pw - 1.0, band, 0.80, 'room'))              # corr <-> bath
    doors.append((W + 0.72, band, 0.80, 'room'))              # corr <-> store
    doors.append((lk, Sv + 1.4, 1.20, 'room'))                # kitchen <-> living
    # east unit internal
    doors.append((he + 1.0, kit_t2, 0.85, 'room'))            # hall <-> kitchen
    doors.append((hx, kit_t2 + 1.0, 0.90, 'room'))            # hall <-> living
    doors.append((ser + 1.0, hall_t, 0.85, 'room'))           # hall <-> bed1
    doors.append((hx, tsl + 0.75, 0.90, 'room'))              # hall <-> corridor
    doors.append((E - 3.6, hall_t, 0.85, 'room'))             # corridor <-> bed2
    doors.append((E - 3.20, tsl + 0.75, 0.80, 'room'))        # corridor <-> bath
    doors.append((ser + 3.33, Sv + 1.2, 1.20, 'room'))        # kitchen <-> living

# ---------------- derive walls from room boundaries ----------------
def segments(geom):
    if geom.is_empty:
        return []
    if geom.geom_type == 'LineString':
        return [geom]
    out = []
    for g in getattr(geom, 'geoms', []):
        out += segments(g)
    return out

allb = unary_union([r[0].boundary for r in rooms])
segs = []
for ls in segments(allb):
    cs = list(ls.coords)
    for a, b2 in zip(cs[:-1], cs[1:]):
        if math.hypot(b2[0]-a[0], b2[1]-a[1]) > 0.02:
            segs.append((a, b2))

def room_at(p):
    for i, (poly, typ, u) in enumerate(rooms):
        if poly.contains(Point(p)):
            return i
    return None

def core_at(p):
    for c in CORESR:
        if c.buffer(0.02).contains(Point(p)):
            return True
    return False

walls = []   # (a, b, thickness)
print('DEBUG segs', len(segs))
dbg = {'facade': 0, 'same': 0, 'ok': 0}
for a, b2 in segs:
    mid = ((a[0]+b2[0])/2, (a[1]+b2[1])/2)
    d = np.array([b2[0]-a[0], b2[1]-a[1]]); d /= np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    p1 = (mid[0]+n[0]*0.03, mid[1]+n[1]*0.03)
    p2 = (mid[0]-n[0]*0.03, mid[1]-n[1]*0.03)
    if not OUTR.contains(Point(p1)) or not OUTR.contains(Point(p2)):
        dbg['facade'] += 1
        continue   # facade side
    r1, r2 = room_at(p1), room_at(p2)
    if r1 is not None and r2 is not None:
        if r1 == r2:
            dbg['same'] += 1
            continue
        th = 0.10 if rooms[r1][2] == rooms[r2][2] and rooms[r1][2] is not None else 0.20
    elif core_at(p1) or core_at(p2):
        th = 0.20
    else:
        th = 0.20
    walls.append((a, b2, th))
print('DEBUG', dbg, 'walls', len(walls))

# merge collinear walls of same thickness
def key(seg):
    a, b2, th = seg
    d = np.array([b2[0]-a[0], b2[1]-a[1]]); d /= np.linalg.norm(d)
    if d[0] < 0 or (abs(d[0]) < 1e-9 and d[1] < 0):
        d = -d
    ang = round(math.atan2(d[1], d[0]), 4)
    c = round(a[0]*d[1] - a[1]*d[0], 3)
    return (th, ang, c)

groups = {}
for w in walls:
    groups.setdefault(key(w), []).append(w)
merged = []
for (th, ang, c), ws in groups.items():
    d = np.array([math.cos(ang), math.sin(ang)])
    iv = []
    for a, b2, _ in ws:
        ta = float(np.dot(a, d)); tb = float(np.dot(b2, d))
        if ta <= tb:
            iv.append((ta, tb, a, b2))
        else:
            iv.append((tb, ta, b2, a))
    iv.sort(key=lambda x: x[0])
    cur = iv[0]
    for nxt in iv[1:]:
        if nxt[0] <= cur[1] + 0.05:
            if nxt[1] > cur[1]:
                cur = (cur[0], nxt[1], cur[2], nxt[3])
        else:
            merged.append((cur[2], cur[3], th))
            cur = nxt
    merged.append((cur[2], cur[3], th))

# ---------------- patch small core notches so no sliver rooms remain ----------------
from shapely.geometry import box as _box
notch_walls = []
for c in CORESR:
    s0, t0, s1, t1 = c.bounds
    gap = _box(s0, t0, s1, t1).difference(c)
    for g in getattr(gap, 'geoms', [gap]):
        if g.area < 0.004 or g.area > 0.6:
            continue
        a0, b0, a1, b1 = g.bounds
        if (b1 - b0) <= (a1 - a0):
            th = min(0.4, max(0.22, (b1 - b0) + 0.12))
            notch_walls.append(((a0 - 0.16, (b0 + b1) / 2), (a1 + 0.16, (b0 + b1) / 2), th))
        else:
            th = min(0.4, max(0.22, (a1 - a0) + 0.12))
            notch_walls.append((((a0 + a1) / 2, b0 - 0.16), ((a0 + a1) / 2, b1 + 0.16), th))
merged += []   # core rings below handle notch slivers

# ring walls hugging each core exactly (no slivers at core jogs)
core_rings = []
for c in CORESR:
    off = c.buffer(0.10, join_style=2, mitre_limit=3.0)
    for ring in [off.exterior] + list(off.interiors):
        core_rings.append((list(ring.coords), 0.20))

# ---------------- emit JSON ----------------
out_walls = []
for a, b2, th in merged:
    if math.hypot(b2[0]-a[0], b2[1]-a[1]) < 0.05:
        continue
    out_walls.append({"path": [to_orig(a), to_orig(b2)], "thickness": th})
for pts, th in core_rings:
    out_walls.append({"path": [to_orig(p) for p in pts], "thickness": th})

labels = []
for poly, typ, u in rooms:
    p = poly.representative_point()
    lab = {"at": to_orig((p.x, p.y)), "type": typ}
    if u is not None:
        lab["unit"] = u
    labels.append(lab)

out_doors = [{"at": to_orig((s, t)), "width": w, "kind": k} for (s, t, w, k) in doors]

layout = {"facade": FAC, "walls": out_walls, "labels": labels, "doors": out_doors}
json.dump(layout, open('/home/agent/work/layout.json', 'w'))
print('rooms', len(rooms), 'walls', len(out_walls), 'doors', len(out_doors))

# ---------------- independent check in ORIGINAL coords ----------------
def check(layout):
    fac = layout['facade']
    band = OUT.difference(OUT.buffer(-fac))
    wb = []
    for w in layout['walls']:
        if w['thickness'] > 0:
            wb.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2))
    wu = unary_union(wb) if wb else Polygon()
    free = OUT.difference(band).difference(wu)
    for c in CORES:
        free = free.difference(c)
    regs = [g for g in getattr(free, 'geoms', [free]) if g.area > 0.01]
    # assign labels
    assign = {}
    for lab in layout['labels']:
        pt = Point(lab['at'])
        for i, r in enumerate(regs):
            if r.contains(pt):
                assign[i] = lab
                break
    areas = {}
    unlab = 0.0
    for i, r in enumerate(regs):
        if i in assign:
            lab = assign[i]
            u = lab.get('unit')
            if lab['type'] != 'balcony':
                areas.setdefault(u, []).append((lab['type'], round(r.area, 2)))
        else:
            unlab += r.area
    print('regions', len(regs), 'unlabeled area', round(unlab, 2))
    for u in sorted(areas, key=lambda x: (x is None, x)):
        tot = sum(a for _, a in areas[u])
        print('unit', u, 'net', round(tot, 2), areas[u])
    cov = OUT.area - unlab
    print('coverage %', round(100*cov/OUT.area, 2))
    return regs, assign

regs, assign = check(layout)

# plot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(22, 16))
ax.plot(*OUT.exterior.xy, 'k-', lw=2)
for c in CORES:
    ax.fill(*c.exterior.xy, '0.6')
for w in layout['walls']:
    p = np.array(w['path'])
    ax.plot(p[:, 0], p[:, 1], 'b-', lw=max(0.5, w['thickness']*8))
for i, r in enumerate(regs):
    if i in assign:
        lab = assign[i]
        u = lab.get('unit')
        col = plt.cm.tab10((u if u is not None else 9) % 10)
        ax.fill(*r.exterior.xy, color=col, alpha=0.25)
        cen = r.representative_point()
        ax.text(cen.x, cen.y, f"{lab['type'][:4]}\n{u if u is not None else 'pub'}\n{r.area:.1f}",
                ha='center', va='center', fontsize=6)
    else:
        ax.fill(*r.exterior.xy, color='red', alpha=0.5)
for d in layout['doors']:
    ax.plot(d['at'][0], d['at'][1], 'g^', ms=4)
ax.set_aspect('equal')
fig.savefig('/home/agent/work/plan.png', dpi=130)
print('saved plan.png')
