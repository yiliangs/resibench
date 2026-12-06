import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(14.7)
C, S = math.cos(TH), math.sin(TH)
OU, OV = -2.47, 9.05

def to_orig(U, V):
    u, v = U + OU, V + OV
    return (u*C + v*S, -u*S + v*C)

def to_uv(x, y):
    return (x*C - y*S - OU, x*S + y*C - OV)

outline_uv = Polygon([to_uv(*p) for p in data['outline']])
cores_uv = [Polygon([to_uv(*p) for p in c['polygon']]) for c in data['cores']]

FAC = 0.3
walls, labels, doors = [], [], []
def W(path, t=0.12): walls.append((path, t))
def L(U, V, typ, unit=None): labels.append((U, V, typ, unit))
def D(U, V, w, kind='room'): doors.append((U, V, w, kind))

A0, A1, AL0 = 7.52, 14.61, 13.15
B0, B1, BL1 = 22.15, 29.23, 23.61
Vbot, Vtop = 0.35, 13.61
Uleft, Uright = 0.35, 36.35

# ---- spine wall V=9.46 (top units bottom / stair tops), gap for unit4 living-dining open ----
W([(0.1, 9.46), (30.0, 9.46)], 0.10)
W([(31.8, 9.46), (36.6, 9.46)], 0.10)
W([(30.0, 9.46), (31.8, 9.46)], 0.0)
# ---- stair bottom walls ----
W([(A0-0.05, 7.26), (A1+0.05, 7.26)], 0.10)          # under stair A
W([(17.6, 7.26), (22.2, 7.26)], 0.10)                # under corridor
W([(B0-0.05, 7.25), (36.6, 7.25)], 0.10)             # under stair B + unit5 top
# ---- leg walls ----
W([(AL0-0.05, 5.88), (AL0-0.05, 7.36)], 0.10)        # A leg west
W([(AL0-0.1, 5.88), (A1+0.06, 5.88)], 0.10)          # A leg bottom
W([(B0-0.05, 4.06), (B0-0.05, 7.36)], 0.10)          # B leg west (also unit3 hall right)
W([(B0-0.1, 5.88), (BL1+0.06, 5.88)], 0.10)          # B leg bottom
# ---- demising ----
W([(7.85, 0.1), (7.85, 9.46)], 0.15)
W([(17.675, 0.1), (17.675, 9.46)], 0.15)
W([(26.975, 0.1), (26.975, 7.26)], 0.15)
W([(20.05, 9.46), (20.05, 13.9)], 0.15)
# ---- public corridor U[17.75,22.15] V[7.31,9.41] ----
L(19.9, 8.36, 'corridor')

# ================= UNIT 0 =================
W([(3.54, 0.1), (3.54, 9.46)], 0.12)
W([(4.91, 0.1), (4.91, 7.26)], 0.12)
W([(4.91, 7.26), (7.52, 7.26)], 0.12)
W([(7.47, 7.26), (7.47, 9.46)], 0.10)   # stair A west
W([(0.3, 4.06), (3.54, 4.06)], 0.12)
W([(4.91, 4.22), (7.85, 4.22)], 0.12)
W([(4.91, 5.84), (7.85, 5.84)], 0.12)
L(1.9, 2.2, 'living', 0); L(1.9, 6.5, 'bedroom', 0)
L(6.3, 2.0, 'bedroom', 0); L(6.3, 5.0, 'kitchen', 0); L(6.3, 6.6, 'bathroom', 0)
L(5.5, 8.3, 'corridor', 0)
D(7.47, 8.3, 0.95, 'entrance')
D(3.54, 2.2, 0.85); D(3.54, 6.6, 0.85)
D(4.91, 2.0, 0.85); D(4.91, 5.0, 0.85); D(4.91, 6.8, 0.85)

# ================= UNIT 1 =================
W([(11.16, 0.1), (11.16, 4.06)], 0.12)
W([(14.28, 0.1), (14.28, 4.06)], 0.12)
W([(7.85, 4.06), (14.67, 4.06)], 0.12)
W([(14.67, 4.06), (17.675, 4.06)], 0.0)   # open living-dining
W([(10.14, 4.06), (10.14, 7.26)], 0.12) # kitchen | hall
W([(14.67, 4.06), (14.67, 9.46)], 0.12) # dining left (right of leg/stair)
W([(14.67, 7.06), (17.675, 7.06)], 0.12) # dining | bath
L(9.4, 2.2, 'bedroom', 1); L(12.7, 2.2, 'bedroom', 1); L(16.0, 2.2, 'living', 1)
L(8.9, 5.7, 'kitchen', 1); L(11.6, 6.3, 'corridor', 1)
L(16.1, 5.5, 'dining', 1); L(16.1, 8.3, 'bathroom', 1)
D(11.2, 7.26, 0.95, 'entrance')
D(10.6, 4.06, 0.85); D(11.7, 4.06, 0.85)
D(10.14, 5.6, 0.85)
D(14.67, 5.0, 0.85)   # dining -> hall extension
D(16.1, 7.06, 0.85)   # bath -> dining

# ================= UNIT 3 =================
W([(21.0, 0.1), (21.0, 4.06)], 0.12)
W([(17.7, 4.06), (24.36, 4.06)], 0.12)
W([(24.36, 4.06), (26.975, 4.06)], 0.0)   # open living-dining
W([(20.04, 4.06), (20.04, 7.26)], 0.12) # kitchen | hall
W([(23.67, 4.06), (23.67, 7.26)], 0.12) # sliver left
W([(24.36, 4.06), (24.36, 7.26)], 0.12) # sliver right / dining left
L(19.3, 2.2, 'bedroom', 3); L(24.0, 2.2, 'living', 3)
L(18.9, 5.7, 'kitchen', 3); L(21.1, 6.3, 'corridor', 3); L(22.9, 5.0, 'bathroom', 3)
L(25.6, 5.7, 'dining', 3)
D(21.0, 7.26, 0.95, 'entrance')
D(20.52, 4.06, 0.8); D(20.04, 5.6, 0.85); D(22.10, 5.0, 0.85)
D(21.55, 4.06, 0.85)

# ================= UNIT 5 =================
W([(30.56, 0.1), (30.56, 4.06)], 0.12)
W([(27.0, 4.06), (35.05, 4.06)], 0.12)
W([(35.05, 4.06), (36.6, 4.06)], 0.0)  # open living-dining
W([(28.56, 4.06), (28.56, 5.89)], 0.12) # bath | storeroom
W([(30.56, 4.06), (30.56, 5.89)], 0.12) # storeroom | kitchen
W([(32.62, 4.06), (32.62, 5.89)], 0.12) # kitchen | hall leg
W([(33.96, 4.06), (33.96, 7.26)], 0.12) # hall leg | sliver
W([(35.05, 4.06), (35.05, 7.26)], 0.12) # sliver | dining
W([(27.0, 5.89), (32.62, 5.89)], 0.12)  # hall bottom
L(28.8, 2.2, 'bedroom', 5); L(33.5, 2.2, 'living', 5)
L(27.8, 5.0, 'bathroom', 5); L(29.6, 5.0, 'storeroom', 5); L(31.5, 5.0, 'kitchen', 5)
L(30.0, 6.6, 'corridor', 5); L(35.7, 5.7, 'dining', 5)
D(28.5, 7.25, 0.95, 'entrance')
D(30.56, 2.2, 0.85)          # bed -> living
D(27.5, 5.89, 0.85)          # bath -> hall
D(29.6, 4.06, 0.85)          # storeroom -> bed
D(31.8, 5.89, 0.85)          # kitchen -> hall
D(33.3, 4.06, 0.85)          # living -> hall leg

# ================= UNIT 2 (top left) =================
W([(5.5, 9.46), (5.5, 13.9)], 0.12)
W([(5.5, 10.77), (20.05, 10.77)], 0.12)
W([(9.72, 10.77), (9.72, 13.9)], 0.12)
W([(13.54, 10.77), (13.54, 13.9)], 0.12)
W([(17.34, 10.77), (17.34, 13.9)], 0.12)
W([(18.14, 10.77), (18.14, 13.9)], 0.12)
L(2.9, 11.5, 'living', 2); L(12.0, 10.1, 'corridor', 2)
L(7.6, 12.2, 'bedroom', 2); L(11.6, 12.2, 'bedroom', 2)
L(15.4, 12.2, 'kitchen', 2); L(19.0, 12.2, 'bathroom', 2)
D(8.5, 9.46, 0.95, 'entrance')
D(5.5, 10.1, 0.85)
D(7.8, 10.77, 0.85); D(11.6, 10.77, 0.85); D(15.9, 10.77, 0.85); D(19.0, 10.77, 0.85)

# ================= UNIT 4 (top right) =================
W([(30.0, 9.46), (30.0, 13.9)], 0.12)
W([(20.05, 10.77), (30.0, 10.77)], 0.12)
W([(23.83, 10.77), (23.83, 13.9)], 0.12)
W([(27.65, 10.77), (27.65, 13.9)], 0.12)
W([(29.27, 7.26), (29.27, 9.46)], 0.12)  # stair B east / dining left
W([(31.86, 7.26), (31.86, 9.46)], 0.12)  # dining | sliver
W([(33.54, 7.26), (33.54, 9.46)], 0.12)  # sliver | bath (strip)
L(33.2, 11.5, 'living', 4); L(25.5, 10.1, 'corridor', 4)
L(21.9, 12.2, 'bedroom', 4); L(25.7, 12.2, 'bedroom', 4); L(28.8, 12.2, 'kitchen', 4)
L(30.5, 8.3, 'dining', 4); L(35.0, 8.3, 'bathroom', 4)
D(26.0, 9.46, 0.95, 'entrance')
D(30.0, 10.1, 0.85)
D(21.9, 10.77, 0.85); D(24.3, 10.77, 0.8); D(28.5, 10.77, 0.85)
D(35.0, 9.46, 0.85)   # bath -> living

# ---------- emit ----------
def r2(p):
    q = to_orig(*p)
    return [round(q[0], 2), round(q[1], 2)]

out = {'facade': FAC, 'walls': [], 'labels': [], 'doors': []}
for path, t in walls:
    out['walls'].append({'path': [r2(p) for p in path], 'thickness': t})
for U, V, typ, unit in labels:
    d = {'at': r2((U, V)), 'type': typ}
    if unit is not None: d['unit'] = unit
    out['labels'].append(d)
for U, V, w, kind in doors:
    out['doors'].append({'at': r2((U, V)), 'width': w, 'kind': kind})
json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---------- simulate ----------
from shapely.ops import polygonize, split
fac_band = outline_uv.difference(outline_uv.buffer(-FAC))
wb = [LineString(p).buffer(t/2, cap_style=2, join_style=2) for p, t in walls if t > 0]
solid = unary_union([fac_band] + wb + cores_uv)
free = outline_uv.difference(solid)
def ext(path, e=0.08):
    p = list(path)
    for i, j in ((0, 1), (-1, -2)):
        dx, dy = p[i][0]-p[j][0], p[i][1]-p[j][1]
        n = math.hypot(dx, dy)
        p[i] = (p[i][0]+dx/n*e, p[i][1]+dy/n*e)
    return p
zero_lines = unary_union([LineString(ext(p)) for p, t in walls if t == 0])
parts = []
for g in (free.geoms if hasattr(free, 'geoms') else [free]):
    for p in polygonize(unary_union([g.boundary, zero_lines])):
        if g.contains(p.representative_point()):
            parts.append(p)
rooms = [g for g in parts if g.area > 0.02]
covered = unary_union([fac_band] + wb + cores_uv + rooms).intersection(outline_uv).area
print('coverage', round(covered/outline_uv.area*100, 2), '%  nrooms', len(rooms))
units_area = {}
for U, V, typ, unit in labels:
    p = Point(U, V)
    hit = [r for r in rooms if r.contains(p)]
    if not hit:
        print('LABEL MISS', typ, unit, U, V); continue
    if unit is not None:
        units_area.setdefault(unit, []).append((typ, round(hit[0].area, 2)))
targets = {0:63, 1:63, 2:70, 3:52, 4:70, 5:53}
for u in sorted(units_area):
    tot = sum(a for _, a in units_area[u])
    ok = abs(tot-targets[u]) <= 0.1*targets[u]
    print('unit', u, 'net', round(tot,2), 'target', targets[u], 'OK' if ok else '*** OUT ***', units_area[u])
unl = [r for r in rooms if not any(Point(U,V).within(r) for U,V,_,_ in labels)]
print('unlabeled', [(round(r.area,2), [round(b,2) for b in r.bounds]) for r in unl])

# ---------- door connectivity ----------
def room_at(U, V):
    p = Point(U, V)
    for r in rooms:
        if r.contains(p): return r
    return None
def label_of(r):
    for U, V, typ, unit in labels:
        if r is not None and r.contains(Point(U, V)): return (typ, unit)
    return None
import collections
adj = collections.defaultdict(set)
for U, V, w, kind in doors:
    # find wall direction near door
    best = None
    for path, t in walls:
        ls = LineString(path)
        if ls.distance(Point(U, V)) < 0.02:
            best = (path, t); break
    if best is None:
        print('DOOR NOT ON WALL', U, V, kind); continue
    path, t = best
    # direction of segment containing door
    d = None
    for a, b in zip(path[:-1], path[1:]):
        seg = LineString([a, b])
        if seg.distance(Point(U, V)) < 0.02:
            d = (b[0]-a[0], b[1]-a[1]); break
    n = math.hypot(*d); d = (d[0]/n, d[1]/n)
    perp = (-d[1], d[0])
    off = t/2 + 0.06
    r1 = room_at(U+perp[0]*off, V+perp[1]*off)
    r2 = room_at(U-perp[0]*off, V-perp[1]*off)
    l1, l2 = label_of(r1), label_of(r2)
    if r1 is None or r2 is None:
        # maybe core on one side
        c1 = any(c.contains(Point(U+perp[0]*off, V+perp[1]*off)) for c in cores_uv)
        c2 = any(c.contains(Point(U-perp[0]*off, V-perp[1]*off)) for c in cores_uv)
        if kind == 'entrance' and ((c1 and r2 is not None) or (c2 and r1 is not None)):
            lu = l2 if c1 else l1
            print('entrance OK -> core', lu)
            continue
        print('DOOR SIDE MISSING', U, V, kind, l1, l2, 'core', c1, c2)
        continue
    if kind == 'entrance':
        pub = (l1 is not None and l1[0]=='corridor' and l1[1] is None) or (l2 is not None and l2[0]=='corridor' and l2[1] is None)
        print('entrance', l1, l2, 'OK' if pub else '*** NOT PUBLIC ***')
    if l1 and l2 and l1[1] != l2[1] and kind != 'entrance':
        print('ROOM DOOR CROSSES UNITS', U, V, l1, l2)
    adj[l1].add(l2); adj[l2].add(l1)
for u in range(6):
    start = [l for l in adj if l and l[1]==u and l[0]=='corridor']
    seen = set()
    stack = list(start)
    while stack:
        x = stack.pop()
        if x in seen or x is None: continue
        seen.add(x)
        stack += list(adj[x] - seen)
    want = {(typ, uu) for _, _, typ, uu in labels if uu == u}
    missing = want - seen
    print('unit', u, 'connected', 'OK' if not missing else f'*** MISSING {missing} ***')
