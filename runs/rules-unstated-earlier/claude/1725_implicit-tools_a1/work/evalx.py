import json, math, sys, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split
from rot import r as rotp

d = json.load(open('input.json'))
L = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'layout.json'))
O = Polygon(d['outline'])
f = L['facade']
inner = O.buffer(-f, join_style=2)
facade = O.difference(inner)
cores = []
for c in d['cores']:
    p = c['polygon']
    cores.append((c['type'], Polygon(p) if isinstance(p, list) else Polygon(p['exterior'], p.get('holes', []))))
coreU = unary_union([c for _, c in cores])
wallgeoms = []
zero = []
for w in L['walls']:
    ls = LineString(w['path'])
    if w['thickness'] == 0:
        zero.append(ls)
    else:
        wallgeoms.append(ls.buffer(w['thickness'] / 2, cap_style=2, join_style=2))
W = unary_union(wallgeoms)
free = inner.difference(W).difference(coreU)
# split by zero lines
polys = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
if zero:
    zl = unary_union(zero)
    out = []
    for p in polys:
        pieces = list(polygonize(unary_union([p.boundary, zl.intersection(p.buffer(0.001))])))
        pieces = [q for q in pieces if p.contains(q.representative_point())]
        out += pieces if pieces else [p]
    polys = out
spaces = [p for p in polys if p.area > 0.01]
lab = {}
for i, lb in enumerate(L['labels']):
    pt = Point(lb['at'])
    hit = [k for k, p in enumerate(spaces) if p.contains(pt)]
    if not hit:
        print('LABEL NOT IN SPACE', lb)
        continue
    k = hit[0]
    if k in lab:
        print('DUP LABEL', lb, L['labels'][lab[k]])
    lab[k] = i
units = {}
for k, p in enumerate(spaces):
    if k not in lab:
        if p.area > 0.05:
            print('unlabeled space area %.2f at %s' % (p.area, rotp(p.representative_point().coords[0])))
        continue
    lb = L['labels'][lab[k]]
    u = lb.get('unit', 'pub')
    units.setdefault(u, []).append((lb['type'], p.area, k))
prog = {p['unit_index']: p for p in d['programme']}
tot = 0
for u in sorted(units, key=str):
    rooms = units[u]
    a = sum(x[1] for x in rooms if x[0] != 'balcony')
    tot += a
    tgt = prog[u]['net_area'] if u in prog else None
    print('UNIT', u, 'area %.1f target %s' % (a, tgt), 'rooms', prog[u]['rooms'] if u in prog else '')
    for t, ar, k in sorted(rooms):
        sp = spaces[k]
        # facade contact length
        fl = sp.buffer(0.05).intersection(facade.buffer(0.01)).area / 0.06
        print('   %-10s %6.2f  facade~%.1f m  minw %.2f' % (t, ar, fl, mindim(sp) if False else 0))
print('total labeled %.1f' % tot)

# doors
def space_at(pt):
    P = Point(pt)
    for k, p in enumerate(spaces):
        if p.distance(P) < 1e-6:
            return k
    return None
G = {}
for dr in L['doors']:
    pt = Point(dr['at'])
    # find wall containing
    best = None
    for w in L['walls']:
        if w['thickness'] == 0: continue
        ls = LineString(w['path'])
        if ls.distance(pt) <= w['thickness'] / 2 + 1e-6:
            best = (w, ls); break
    if best is None:
        print('DOOR NOT IN WALL', dr); continue
    w, ls = best
    s = ls.project(pt)
    a = ls.interpolate(max(0, s - 0.01)); b = ls.interpolate(min(ls.length, s + 0.01))
    dx, dy = b.x - a.x, b.y - a.y; n = math.hypot(dx, dy); dx /= n; dy /= n
    off = w['thickness'] / 2 + 0.05
    s1 = space_at((pt.x - dy * off, pt.y + dx * off))
    s2 = space_at((pt.x + dy * off, pt.y - dx * off))
    # check door span fully in wall segment and both sides free
    hw = dr['width'] / 2
    ok = True
    for t in (-hw, hw):
        for sg in (1, -1):
            q = (pt.x + dx * t - sg * dy * off, pt.y + dy * t + sg * dx * off)
            if space_at(q) != (s1 if sg == 1 else s2):
                ok = False
    nm = lambda k: (L['labels'][lab[k]]['type'] + str(L['labels'][lab[k]].get('unit', 'P'))) if k is not None and k in lab else str(k)
    print('door %-8s %s <-> %s %s' % (dr['kind'], nm(s1), nm(s2), '' if ok else 'PARTIAL/BLOCKED'))
    if s1 is not None and s2 is not None:
        G.setdefault(s1, set()).add(s2); G.setdefault(s2, set()).add(s1)
# zero-wall adjacency
for i in range(len(spaces)):
    for j in range(i + 1, len(spaces)):
        if spaces[i].distance(spaces[j]) < 1e-6 and spaces[i].intersection(spaces[j]).length > 0.5:
            li = L['labels'][lab[i]] if i in lab else None
            lj = L['labels'][lab[j]] if j in lab else None
            if li and lj and li.get('unit') == lj.get('unit'):
                G.setdefault(i, set()).add(j); G.setdefault(j, set()).add(i)
            elif li and lj:
                print('TOUCH without wall between different units!', li, lj)
# reachability from public
pub = [k for k in lab if 'unit' not in L['labels'][lab[k]]]
seen = set(pub); st = list(pub)
while st:
    k = st.pop()
    for m in G.get(k, ()):
        if m not in seen:
            seen.add(m); st.append(m)
for k in lab:
    if k not in seen:
        print('UNREACHABLE', L['labels'][lab[k]])
# core touching
for k, p in enumerate(spaces):
    if k in lab and 'unit' in L['labels'][lab[k]]:
        if p.distance(coreU) < 1e-6:
            print('ROOM TOUCHES CORE', L['labels'][lab[k]])

# render in rotated frame
S = 25
from rot import A
c, s_ = math.cos(A), math.sin(A)
def tr(g):
    return shapely.affinity.rotate(g, math.degrees(A), origin=(0, 0))
import shapely.affinity
Ob = tr(O).bounds
x0, y0 = Ob[0] - 1, Ob[1] - 1
Wd = int((Ob[2] - x0 + 1) * S); Ht = int((Ob[3] - y0 + 1) * S)
xs = x0 + (np.arange(Wd) + 0.5) / S
ys = Ob[3] + 1 - (np.arange(Ht) + 0.5) / S
X, Y = np.meshgrid(xs, ys)
img = np.full((Ht, Wd, 3), 255, np.uint8)
def fill(g, col):
    m = shapely.contains_xy(tr(g), X, Y)
    img[m] = col
ucol = {0: (230, 120, 120), 1: (120, 200, 120), 2: (120, 140, 230), 3: (230, 200, 100), 4: (200, 120, 220), 'pub': (200, 200, 200)}
fill(facade, (60, 60, 60))
fill(W, (40, 40, 40)) if not W.is_empty else None
for k, p in enumerate(spaces):
    if k in lab:
        lb = L['labels'][lab[k]]
        col = ucol[lb.get('unit', 'pub')]
        sh = {'living': 1.0, 'kitchen': 0.85, 'dining': 0.9, 'bedroom': 0.75, 'bathroom': 0.55, 'corridor': 0.95, 'storeroom': 0.45, 'balcony': 0.3}[lb['type']]
        fill(p, tuple(int(255 - (255 - v) * sh) if sh <= 1 else v for v in col))
    else:
        fill(p, (255, 0, 255))
for t, cpoly in cores:
    fill(cpoly, (0, 0, 0) if t != 'shaft' else (255, 0, 0))
for z in zero:
    fill(z.buffer(0.03), (90, 90, 90))
for dr in L['doors']:
    fill(Point(dr['at']).buffer(dr['width'] / 2), (255, 255, 0) if dr['kind'] == 'room' else (0, 255, 255))
# grid ticks every metre in rotated frame
for gx in range(int(x0), int(Ob[2]) + 2):
    i = int((gx - x0) * S)
    if 0 <= i < Wd: img[:6, i] = (0, 0, 255); img[-6:, i] = (0, 0, 255)
    if gx % 5 == 0 and 0 <= i < Wd: img[:14, i] = (255, 0, 0)
for gy in range(int(Ob[1]), int(Ob[3]) + 2):
    j = int((Ob[3] + 1 - gy) * S)
    if 0 <= j < Ht: img[j, :6] = (0, 0, 255); img[j, -6:] = (0, 0, 255)
    if gy % 5 == 0 and 0 <= j < Ht: img[j, :14] = (255, 0, 0)
# glyphs
FONT = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001',
        'L': '100100100100111', 'K': '101101110101101', 'D': '110101101101110', 'B': '110101110101110', 'T': '111010010010010',
        'C': '111100100100111', 'S': '111100111001111', 'P': '111101111100100'}
def text(x, y, st, sc=3):
    i0 = int((x - x0) * S); j0 = int((Ob[3] + 1 - y) * S)
    for n, ch in enumerate(st):
        g = FONT.get(ch)
        if not g: continue
        for rr in range(5):
            for cc in range(3):
                if g[rr * 3 + cc] == '1':
                    ii = i0 + (n * 4 + cc) * sc; jj = j0 + rr * sc
                    img[jj:jj + sc, ii:ii + sc] = (0, 0, 0)
ab = {'living': 'L', 'kitchen': 'K', 'dining': 'D', 'bedroom': 'B', 'bathroom': 'T', 'corridor': 'C', 'storeroom': 'S', 'balcony': 'L'}
for lb in L['labels']:
    pu, pv = rotp(lb['at'])
    text(pu - 0.3, pv + 0.3, ab[lb['type']] + str(lb.get('unit', 'P')))
raw = b''.join(b'\x00' + img[j].tobytes() for j in range(Ht))
def chunk(t, data):
    return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', Wd, Ht, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')
open('render.png', 'wb').write(png)
# shape checks
for k,p in enumerate(spaces):
    if k not in lab: continue
    lb=L['labels'][lab[k]]
    core=p.buffer(-0.45,join_style=2)
    opened=p.buffer(-0.3,join_style=2).buffer(0.3,join_style=2)
    bad=p.area-opened.area
    nparts=len(core.geoms) if hasattr(core,'geoms') else (0 if core.is_empty else 1)
    if bad>0.3 or nparts!=1:
        print('SHAPE', lb['type'], lb.get('unit'), 'thin area %.2f'%bad, 'parts(0.9 wide)',nparts, 'at', rotp(lb['at']))
