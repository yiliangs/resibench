import json, math
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
dx, dy = 29.04-23.76, 32.26-39.76
L = math.hypot(dx, dy)
u = (dx/L, dy/L); n = (-u[1], u[0])
def fwd(p): return (u[0]*p[0]+u[1]*p[1], n[0]*p[0]+n[1]*p[1])
def inv(p): return (u[0]*p[0]+n[0]*p[1], u[1]*p[0]+n[1]*p[1])
def R(x): return round(x, 2)

outline = Polygon([fwd(p) for p in data['outline']])
cores = []
for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        g = Polygon([fwd(p) for p in poly['exterior']],
                    [[fwd(p) for p in h] for h in poly.get('holes', [])])
    else:
        g = Polygon([fwd(p) for p in poly])
    cores.append((c['type'], g))
core_union = unary_union([g for _, g in cores])

FAC = 0.3
inner = outline.buffer(-FAC, join_style=2)

# ---------------- layout in rotated frame ----------------
walls = []   # (path, thickness)
labels = []  # (s, t, type, unit)
doors = []   # (s, t, width, kind)

def W(path, th): walls.append((path, th))
def Lab(s, t, ty, un=None): labels.append((s, t, ty, un))
def D(s, t, w, k): doors.append((s, t, w, k))

# unit boundary s-coordinates
B = [-37.85, -28.70, -21.30, -12.10, -4.40, 4.80, 12.20, 21.83]
# spine corridor west edge per unit (stair landing bulges)
CX = [-30.20, -28.70, -21.30, -12.10, -4.40, 4.80, 12.20, 13.90]

# spine west wall (jogged), full length
spine_path = [[B[0], CX[0]]]
for i in range(1, 8):
    spine_path.append([B[i], CX[i-1]])
    spine_path.append([B[i], CX[i]])
W(spine_path, 0.2)

# unit demising walls (full depth, up to facade centreline t=45.5)
for i in range(1, 7):
    W([[B[i], 27.0], [B[i], 45.5]], 0.2)

# core-facing walls (unit side of stair / elevator landings)
W([[-28.70, 35.50], [-28.70, 39.10]], 0.2)          # stair1 west
W([[-28.70, 39.10], [-26.10, 39.10]], 0.2)          # elevator1 south
W([[-24.30, 39.10], [-24.30, 42.6]], 0.2)           # stair1 east
W([[-8.85, 35.50], [-8.85, 39.10]], 0.2)            # stair2 west
W([[-8.85, 39.10], [-6.20, 39.10]], 0.2)            # elevator2 south
W([[-4.30, 39.10], [-4.30, 42.6]], 0.2)             # stair2 east
W([[11.30, 38.40], [11.30, 42.00]], 0.2)            # stair3 west
W([[11.30, 42.00], [13.95, 42.00]], 0.2)            # elevator3 south
W([[15.70, 42.00], [15.70, 45.5]], 0.2)             # stair3 east

# shaft casings
W([[-30.65, 36.10], [-29.85, 36.10], [-29.85, 36.40], [-30.65, 36.40], [-30.65, 36.10]], 0.1)
W([[-26.50, 35.15], [-24.15, 35.15], [-24.15, 35.45], [-26.50, 35.45], [-26.50, 35.15]], 0.1)
W([[-6.45, 35.15], [-4.00, 35.15], [-4.00, 35.50], [-6.45, 35.50], [-6.45, 35.15]], 0.1)
W([[9.30, 38.95], [10.20, 38.95], [10.20, 39.30], [9.30, 39.30], [9.30, 38.95]], 0.1)
W([[13.55, 38.05], [15.85, 38.05], [15.85, 38.35], [13.55, 38.35], [13.55, 38.05]], 0.1)

# ---------------- room partitions ----------------
# internal hall north wall t per unit
HN = {0: 34.6, 1: 34.3, 2: 34.6, 3: 34.3, 4: 34.6, 5: 34.3}
# south room north wall t
SN = {0: 31.0, 1: 31.3, 2: 31.0, 3: 31.3, 4: 31.0, 5: 31.3}
# north strip: [bath s-width, bedroom widths..., kitchen width] ; living = rest
NW = {0: ([1.7, 4.3, 4.3], 3.0),
      2: ([1.7, 4.2, 4.2], 3.0),
      4: ([1.7, 4.2, 4.2], 3.0)}
SW = {1: ([1.7, 4.3], 2.6),
      3: ([1.7, 4.3], 2.6),
      5: ([1.7, 4.3], 2.6)}

for i in range(6):
    w, e = B[i], B[i+1]
    cx = CX[i+1] if i < 6 else CX[7]
    cxw = CX[i]  # spine west at west end (for unit0 jog)
    hn, sn = HN[i], SN[i]
    big = i in (0, 2, 4)
    # hall north wall (unit side), from west demising to spine
    W([[w, hn], [cx, hn]], 0.1)
    # south rooms north wall
    W([[w, sn], [cx, sn]], 0.1)
    # north strip south wall = hall north wall already; strip separators
    if big:
        bw, kw = NW[i]
        x = w
        for wd in bw:
            x += wd
            W([[x, hn], [x, 39.10]], 0.1)
        xk = e - kw
        W([[xk, hn], [xk, 39.10]], 0.1)
        # zero-thickness living/kitchen separator
        W([[xk, hn], [xk, 39.10]], 0.0) if False else None
        # labels north
        Lab(w+0.85, 36.9, 'bathroom', i)
        Lab(w+bw[0]+bw[1]/2, 36.9, 'bedroom', i)
        Lab(w+bw[0]+bw[1]+bw[2]/2, 36.9, 'bedroom', i)
        Lab((w+sum(bw)+xk)/2, 36.9, 'living', i)
        Lab((xk+e)/2, 36.9, 'kitchen', i)
        # south: bedroom west, living east
        xb = w + 4.0
        W([[xb, 27.0], [xb, sn]], 0.1)
        Lab(w+2.0, 29.2, 'bedroom', i)
        Lab((xb+cx)/2, 29.2, 'living', i)
        # hall label
        Lab(e-1.2, (hn+sn)/2, 'corridor', i)
        # doors
        D(e-0.9, hn, 0.9, 'room')          # living N -> hall
        D(w+2.8, hn, 0.8, 'room')          # bedroom1 -> hall
        D(w+bw[0]+bw[1]+2.0, hn, 0.8, 'room')  # bedroom2 -> hall
        D(w+0.85, hn, 0.8, 'room')         # bath -> hall
        D(w+2.0, sn, 0.8, 'room')          # bedroom S -> hall
        D((xb+cx)/2 - 1.0, sn, 1.2, 'room')    # living S -> hall
        D(e-0.9, (hn+sn)/2 + 0.0, 0.0, 'room') if False else None
        # kitchen open to living: zero-thickness wall
        W([[xk, hn], [xk, 39.10]], 0.0)
        # entrance
        D(e-0.9, (hn + 45.2)/2 if False else hn, 0.0, 'room') if False else None
    else:
        bw, kw = SW[i]
        x = w
        for wd in bw:
            x += wd
            W([[x, hn], [x, 39.10]], 0.1)
        xk = e - kw
        W([[xk, hn], [xk, 39.10]], 0.1)
        Lab(w+0.85, 36.9, 'bathroom', i)
        Lab(w+bw[0]+bw[1]/2, 36.9, 'bedroom', i)
        Lab((w+sum(bw)+xk)/2, 36.9, 'living', i)
        Lab((xk+e)/2, 36.9, 'kitchen', i)
        xb = w + 4.3
        W([[xb, 27.0], [xb, sn]], 0.1)
        Lab(w+2.15, 29.3, 'bedroom', i)
        Lab((xb+cx)/2, 29.3, 'living', i)
        Lab(e-1.2, (hn+sn)/2, 'corridor', i)
        D(e-0.9, hn, 0.9, 'room')
        D(w+2.8, hn, 0.8, 'room')
        D(w+0.85, hn, 0.8, 'room')
        D(w+2.15, sn, 0.8, 'room')
        D((xb+cx)/2 - 1.0, sn, 1.2, 'room')
        W([[xk, hn], [xk, 39.10]], 0.0)
    # entrance door: hall -> spine, in spine west wall at hall mid
    hm = (hn+sn)/2
    D(cx, hm, 1.0, 'entrance')

# unit0 spine jog: hall east wall segment at s=-30.2 between hn and stair wall
# (spine path already covers). living N east end at cx=-30.2.

# public corridor labels
Lab(-34.0, 41.0, 'corridor')
Lab(-29.4, 37.5, 'corridor')
Lab(-25.2, 40.5, 'corridor')
Lab(-16.0, 40.7, 'corridor')
Lab(-7.5, 37.5, 'corridor')
Lab(-5.3, 40.5, 'corridor')
Lab(3.0, 40.7, 'corridor')
Lab(12.6, 40.0, 'corridor')
Lab(14.8, 43.5, 'corridor')
Lab(18.5, 43.7, 'corridor')

# ---------------- build output ----------------
def rpath(path): return [[R(v) for v in inv(p)] for p in path]
out = {"facade": FAC,
       "walls": [{"path": rpath(p), "thickness": th} for p, th in walls],
       "labels": [{"at": [R(v) for v in inv((s, t))], "type": ty, **({"unit": un} if un is not None else {})}
                  for s, t, ty, un in labels],
       "doors": [{"at": [R(v) for v in inv((s, t))], "width": w, "kind": k}
                 for s, t, w, k in doors if w > 0]}
json.dump(out, open('/home/agent/work/layout.json', 'w'), indent=1)

# ---------------- verification ----------------
# rebuild in rotated frame from ROUNDED xy output to measure real areas
rwalls = []
for wl in out['walls']:
    pts = [fwd(p) for p in wl['path']]
    th = wl['thickness']
    if th == 0:
        continue
    from shapely.geometry import LineString
    rwalls.append(LineString(pts).buffer(th/2, cap_style=2, join_style=2))
facband = outline.difference(inner)
solid = unary_union(rwalls + [facband, core_union])
free = inner.difference(solid)
rooms = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 0.3]
print('free pieces:', len(rooms))
prog = {0: (4.5, 111), 1: (3.5, 85), 2: (4.5, 109), 3: (3.5, 86), 4: (4.5, 110), 5: (3.5, 84)}
tot = {i: 0.0 for i in range(6)}
counts = {i: {} for i in range(6)}
unassigned = []
for lb in out['labels']:
    p = fwd(lb['at'])
    hit = [g for g in rooms if g.contains(Point(p))]
    if not hit:
        print('LABEL MISSES:', lb); continue
    g = hit[0]
    if 'unit' in lb:
        i = lb['unit']
        tot[i] += g.area
        counts[i][lb['type']] = counts[i].get(lb['type'], 0) + 1
    else:
        print('public corridor piece %.2f at %s' % (g.area, lb['at']))
for i in range(6):
    rm, target = prog[i]
    print('unit %d: net %.1f (target %d, diff %+.1f) rooms %s' % (i, tot[i], target, tot[i]-target, counts[i]))
# unused pieces
lab_pts = [Point(fwd(lb['at'])) for lb in out['labels']]
for g in rooms:
    if not any(g.contains(p) for p in lab_pts):
        print('UNLABELLED piece area %.2f bounds %s' % (g.area, tuple(round(v,2) for v in g.bounds)))
print('total unit net %.1f' % sum(tot.values()))
