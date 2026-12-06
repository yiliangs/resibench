import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
ANG = math.atan2(7.76-55.25, 42.35-12.94)
AX, AY = 12.94, 55.25
C, S = math.cos(ANG), math.sin(ANG)

def to_global(s, w):
    x, y = s, -w
    return (AX + x*C - y*S, AY + x*S + y*C)

def to_local(p):
    x, y = p[0]-AX, p[1]-AY
    c, s = math.cos(-ANG), math.sin(-ANG)
    t = x*s + y*c
    return (x*c - y*s, -t)

OUTL = Polygon([to_local(p) for p in data['outline']])

def jag_w(s):
    line = LineString([(s, -1), (s, 20)])
    inter = OUTL.boundary.intersection(line)
    ws = [p.y for p in (inter.geoms if hasattr(inter, 'geoms') else [inter])]
    return max(ws)

def endw(s):
    return jag_w(s) - 0.15

F = 0.30
walls, labels, doors = [], [], []
def W(path, t): walls.append((path, t))
def L(s, w, ty, u=None): labels.append((s, w, ty, u))
def D(s, w, wd, k): doors.append((s, w, wd, k))

# ---------------- parameters ----------------
s0 = 5.4
sAcl, sAch = 13.58, 19.36
s1w = 20.9
s1 = 24.2
sX = 27.9
s3 = 32.0
s3w = 34.5
sBcl, sBel, sBsh = 36.26, 41.35, 42.07
s4w = 42.9
s4 = 49.9
cwA1, cwB1 = 7.18, 7.18
wA, wB = 5.80, 5.77
u2w = 8.04
TI, TD, TC = 0.12, 0.20, 0.16
import sys
for kv in sys.argv[1:]:
    k, v = kv.split('=')
    exec(k + '=' + v)
uzw = u2w + 0.08
u5w = 7.90
uzw5 = u5w + 0.08

# ---------------- core walls ----------------
W([(sAcl, 0.15), (sAcl, 5.80)], TC)
W([(sAch, 0.15), (sAch, 5.80)], TC)
W([(sAcl, wA), (sAch, wA)], TC)
W([(sBcl, 0.15), (sBcl, wB)], TC)
W([(sBel, 0.15), (sBel, 3.92)], TC)
W([(sBel, 3.84), (sBsh, 3.84)], TC)
W([(sBsh, 3.84), (sBsh, wB)], TC)
W([(sBcl, wB), (sBsh, wB)], TC)

# ---------------- demising / corridor walls ----------------
W([(s0, 5.80), (s0, endw(s0))], TD)
W([(s0, 0.15), (s0, 4.60)], TI)
W([(s0, u2w), (s1, u2w)], TI)
W([(s0, 5.80), (sAcl, 5.80)], TC)
W([(s1w, 5.80), (s1, 5.80)], TC)
W([(s1, 5.80), (s1, endw(s1))], TD)
W([(s1, 0.15), (s1, 3.60)], TI)
W([(s1w, 0.15), (s1w, 5.80)], TD)
W([(sX, 0.15), (sX, endw(sX))], TD)
W([(s3, wB), (s3, endw(s3))], TD)
W([(s3, 0.15), (s3, 3.60)], TI)
W([(s3, wB), (s3w, wB)], TC)
W([(s3w, 0.15), (s3w, wB)], TD)
W([(s3, u5w), (s4, u5w)], TI)
W([(s4w, wB), (s4, wB)], TC)
W([(s4, wB), (s4, endw(s4))], TD)
W([(s4, 0.15), (s4, 4.60)], TI)
W([(s4w, 0.15), (s4w, wB)], TD)

# ---------------- unit 0 (4.5, 114) ----------------
W([(-0.10, 4.60), (s0+0.1, 4.60)], TI)
W([(2.90, 0.15), (2.90, 4.60)], TI)
W([(-0.10, 6.60), (4.40, 6.60)], TI)
W([(3.30, 6.60), (3.30, 9.20)], TI)
W([(4.40, 6.60), (4.40, 9.20)], TI)
W([(3.30, 9.20), (s0, 9.20)], TI)
W([(-0.10, 9.20), (3.30, 9.20)], 0.0)
W([(10.30, 0.15), (10.30, 5.80)], TI)
W([(10.30, 4.00), (sAcl, 4.00)], TI)
W([(s0, 2.80), (10.30, 2.80)], TI)
L(3.0, 11.8, 'living', 0)
L(1.6, 7.9, 'kitchen', 0)
L(1.6, 2.3, 'bedroom', 0)
L(4.2, 2.3, 'bedroom', 0)
L(11.9, 2.0, 'bedroom', 0)
L(11.9, 4.9, 'bathroom', 0)
L(3.85, 7.9, 'bathroom', 0)
L(8.3, 1.6, 'storeroom', 0)
L(5.0, 5.6, 'corridor', 0)
D(s0, 6.5, 1.0, 'entrance')
D(1.6, 4.60, 0.9, 'room')
D(4.2, 4.60, 0.9, 'room')
D(4.95, 9.20, 0.9, 'room')
D(1.6, 6.60, 0.9, 'room')
D(3.85, 6.60, 0.8, 'room')
D(10.30, 3.4, 0.9, 'room')
D(10.30, 4.9, 0.8, 'room')
D(8.3, 2.80, 0.8, 'room')

# ---------------- unit 2 (4.5, 111) ----------------
W([(s0, 10.80), (16.60, 10.80)], TI)
W([(10.20, 10.80), (10.20, endw(10.2))], TI)
W([(13.40, 10.80), (13.40, endw(13.4))], TI)
W([(16.60, 9.40), (16.60, endw(16.6))], TI)
W([(s0, 9.40), (16.60, 9.40)], TI)
W([(9.60, uzw), (9.60, 9.40)], TI)
W([(11.60, uzw), (11.60, 9.40)], TI)
W([(19.60, uzw), (19.60, 10.80)], TI)
W([(16.60, 10.80), (19.60, 10.80)], 0.0)
W([(19.60, 9.40), (s1, 9.40)], 0.0)
W([(16.60, u2w-0.06), (16.60, 9.40)], 0.0)
L(8.5, 12.5, 'bedroom', 2)
L(11.8, 12.5, 'bedroom', 2)
L(15.0, 12.5, 'bedroom', 2)
L(20.5, 12.5, 'living', 2)
L(22.0, 8.5, 'dining', 2)
L(18.0, 9.3, 'kitchen', 2)
L(8.0, 8.5, 'bathroom', 2)
L(10.6, 8.5, 'storeroom', 2)
L(14.0, 8.5, 'corridor', 2)
L(12.0, 10.1, 'corridor', 2)
D(14.5, u2w, 1.0, 'entrance')
D(8.5, 10.80, 0.9, 'room')
D(11.8, 10.80, 0.9, 'room')
D(15.0, 10.80, 0.9, 'room')
D(8.3, 9.40, 0.8, 'room')
D(10.6, 9.40, 0.8, 'room')
D(14.0, 9.40, 0.9, 'room')

# ---------------- unit 1 (2.5, 68) ----------------
W([(s1, 3.60), (sX, 3.60)], TI)
W([(25.40, 3.60), (25.40, 8.20)], TI)
W([(s1, 8.20), (25.40, 8.20)], TI)
W([(25.40, 8.20), (sX, 8.20)], 0.0)
W([(s1w, 3.20), (s1, 3.20)], TI)
L(26.0, 1.8, 'bedroom', 1)
L(22.2, 1.6, 'bathroom', 1)
L(24.8, 5.5, 'corridor', 1)
L(26.6, 5.5, 'kitchen', 1)
L(25.8, 11.5, 'living', 1)
D(s1, 6.5, 1.0, 'entrance')
D(24.8, 3.60, 0.9, 'room')
D(22.2, 3.20, 0.8, 'room')
D(25.40, 5.5, 0.9, 'room')
D(24.8, 8.20, 0.9, 'room')

# ---------------- unit 3 (2.5, 68) ----------------
W([(sX, 3.60), (s3, 3.60)], TI)
W([(29.60, 3.60), (29.60, 8.60)], TI)
W([(29.60, 8.60), (s3, 8.60)], TI)
W([(sX, 8.60), (29.60, 8.60)], 0.0)
W([(s3, 3.00), (s3w, 3.00)], TI)
L(30.0, 1.8, 'bedroom', 3)
L(33.2, 1.5, 'bathroom', 3)
L(30.8, 5.5, 'corridor', 3)
L(28.8, 5.5, 'kitchen', 3)
L(30.0, 11.5, 'living', 3)
D(s3, 6.5, 1.0, 'entrance')
D(31.2, 3.60, 0.9, 'room')
D(33.2, 3.00, 0.8, 'room')
D(29.60, 5.5, 0.9, 'room')
D(30.8, 8.60, 0.9, 'room')

# ---------------- unit 5 (4.5, 111) ----------------
W([(39.20, 10.80), (s4, 10.80)], TI)
W([(45.60, 10.80), (45.60, endw(45.6))], TI)
W([(42.40, 10.80), (42.40, endw(42.4))], TI)
W([(39.20, 9.40), (39.20, endw(39.2))], TI)
W([(39.20, 9.40), (s4, 9.40)], TI)
W([(46.20, uzw5), (46.20, 9.40)], TI)
W([(44.20, uzw5), (44.20, 9.40)], TI)
W([(36.20, uzw5), (36.20, 10.80)], TI)
W([(36.20, 10.80), (39.20, 10.80)], 0.0)
W([(31.90, 9.40), (36.20, 9.40)], 0.0)
W([(39.20, u5w-0.06), (39.20, 9.40)], 0.0)
L(47.4, 12.5, 'bedroom', 5)
L(44.0, 12.5, 'bedroom', 5)
L(40.8, 12.5, 'bedroom', 5)
L(35.6, 12.5, 'living', 5)
L(34.3, 8.5, 'dining', 5)
L(37.8, 9.3, 'kitchen', 5)
L(47.6, 8.5, 'bathroom', 5)
L(45.2, 8.5, 'storeroom', 5)
L(41.8, 8.5, 'corridor', 5)
L(43.8, 10.1, 'corridor', 5)
D(41.8, u5w, 1.0, 'entrance')
D(47.4, 10.80, 0.9, 'room')
D(44.0, 10.80, 0.9, 'room')
D(40.8, 10.80, 0.9, 'room')
D(47.6, 9.40, 0.8, 'room')
D(45.2, 9.40, 0.8, 'room')
D(41.8, 9.40, 0.9, 'room')

# ---------------- unit 4 (4.5, 114) ----------------
W([(s4, 4.60), (55.70, 4.60)], TI)
W([(52.50, 0.15), (52.50, 4.60)], TI)
W([(51.17, 6.60), (55.70, 6.60)], TI)
W([(52.27, 6.60), (52.27, 9.20)], TI)
W([(51.17, 6.60), (51.17, 9.20)], TI)
W([(s4, 9.20), (52.27, 9.20)], TI)
W([(52.27, 9.20), (55.70, 9.20)], 0.0)
W([(46.10, 0.15), (46.10, 5.80)], TI)
W([(s4w, 4.00), (46.10, 4.00)], TI)
W([(46.10, 2.00), (s4, 2.00)], TI)
L(52.2, 11.8, 'living', 4)
L(54.2, 7.9, 'kitchen', 4)
L(54.0, 2.3, 'bedroom', 4)
L(50.6, 2.3, 'bedroom', 4)
L(44.2, 2.0, 'bedroom', 4)
L(44.2, 4.9, 'bathroom', 4)
L(51.7, 7.9, 'bathroom', 4)
L(47.5, 1.1, 'storeroom', 4)
L(50.2, 5.6, 'corridor', 4)
D(s4, 6.5, 1.0, 'entrance')
D(54.0, 4.60, 0.9, 'room')
D(50.6, 4.60, 0.9, 'room')
D(50.55, 9.20, 0.9, 'room')
D(54.0, 6.60, 0.9, 'room')
D(51.7, 6.60, 0.8, 'room')
D(46.10, 2.8, 0.9, 'room')
D(46.10, 4.9, 0.8, 'room')
D(47.5, 2.00, 0.8, 'room')

# ---------------- public corridors ----------------
L(16.0, 6.5, 'corridor')
L(45.0, 6.5, 'corridor')
D(14.3, wA, 1.2, 'room')
D(37.0, wB, 1.2, 'room')
D(sAch, 2.86, 1.1, 'room')
D(sBel, 2.99, 1.1, 'room')

# ---------------- emit ----------------
def r2(v): return round(v + 1e-9, 2)
out = {'facade': F, 'walls': [], 'labels': [], 'doors': []}
for path, t in walls:
    gp = [to_global(s, w) for s, w in path]
    out['walls'].append({'path': [[r2(x), r2(y)] for x, y in gp], 'thickness': t})
for s, w, ty, u in labels:
    x, y = to_global(s, w)
    lab = {'at': [r2(x), r2(y)], 'type': ty}
    if u is not None: lab['unit'] = u
    out['labels'].append(lab)
for s, w, wd, k in doors:
    x, y = to_global(s, w)
    out['doors'].append({'at': [r2(x), r2(y)], 'width': wd, 'kind': k})
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
