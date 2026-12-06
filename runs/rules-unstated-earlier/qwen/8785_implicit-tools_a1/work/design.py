import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from frame import OUT_L, CORES_L, to_world

F = 0.4
INNER = OUT_L.buffer(-F, join_style=2)

XW, XS1, XC5, XC8, XC10, XE = 3.60, 6.86, 8.54, 21.43, 23.11, 26.40
XSE = 29.30
YS, YN = 21.65, 23.35
YWT_S, YWT_N = 25.12, 27.20
YET_S, YET_N = 25.01, 26.70
YLOB, YST2 = 23.05, 17.08
BOT, TOP, RIG = 15.35, 30.65, 36.20
XL0 = -2.40          # unit0 loggia, east wall
Y0N = YWT_N

R = []
def room(a0, a1, b0, b1, unit, typ, name=None):
    R.append(dict(a0=a0, a1=a1, b0=b0, b1=b1, unit=unit, typ=typ,
                  name=name or typ))

# ---------------- public corridor
room(XW,   XC5,  YWT_S, YWT_N, None, 'corridor')
room(XS1,  XC5,  YS,    YWT_N, None, 'corridor')
room(XS1,  XC10, YS,    YN,    None, 'corridor')
room(XC8,  XC10, YS,    YET_N, None, 'corridor')
room(XC8,  XE,   YET_S, YET_N, None, 'corridor')
room(XC10, 24.46, YLOB, YET_S, None, 'corridor')

# ---------------- unit 0 : west end, 3.5 rooms, 120 m2
room(-7.30, XL0,  20.65, 24.95, 0, 'balcony')
room(-6.20, 0.56, BOT,   20.65, 0, 'living')
room( 0.56, XW,   BOT,   20.65, 0, 'kitchen')
room(XL0,   0.06, 20.65, Y0N,   0, 'dining')
room( 0.06, XW,   20.65, 23.60, 0, 'storeroom')
room( 0.06, XW,   23.60, Y0N,   0, 'corridor')
room(-6.30, -2.14, Y0N,  TOP,   0, 'bedroom', 'bed1')
room(-6.30, XL0,  24.95, Y0N,   0, 'dining')
room(-2.14, 1.30, Y0N,   TOP,   0, 'bedroom', 'bed2')
room( 1.30, XW,   Y0N,   TOP,   0, 'bathroom')

# ---------------- unit 1 : north middle, 3.5 rooms, 113 m2
room(XW,    XC5,   YWT_N, TOP,   1, 'bedroom', 'bed1')
room(XC5,   10.90, 27.80, TOP,   1, 'balcony')
room(XC5,   10.90, 25.80, 27.80, 1, 'living')
room(10.90, 15.00, 25.80, TOP,   1, 'living')
room(15.00, 18.60, 25.80, TOP,   1, 'kitchen')
room(18.60, XC8,   25.80, TOP,   1, 'dining')
room(19.00, XC8,   YN,    25.80, 1, 'dining')
room(XC5,   13.60, YN,    25.80, 1, 'corridor')
room(13.60, 16.60, YN,    25.80, 1, 'bathroom')
room(16.60, 19.00, YN,    25.80, 1, 'storeroom')
room(XC8,   XE,    YET_N, TOP,   1, 'bedroom', 'bed2')

# ---------------- unit 2 : south middle, 4.5 rooms, 109 m2
room(XS1,   10.20, BOT,   20.10, 2, 'bedroom', 'bed1')
room(10.20, 13.40, BOT,   20.10, 2, 'bedroom', 'bed2')
room(13.40, 16.60, BOT,   20.10, 2, 'bedroom', 'bed3')
room(16.60, 18.60, BOT,   18.20, 2, 'bathroom', 'bath')
room(16.60, 18.60, 18.20, 20.10, 2, 'bathroom', 'bath2')
room(21.30, XC10,  BOT,   18.20, 2, 'balcony')
room(18.60, 21.30, BOT,   YS,    2, 'living')
room(21.30, XC10,  18.20, YS,    2, 'living')
room(XS1,   18.60, 20.10, YS,    2, 'corridor')
room(XC10,  XE,    BOT,   YST2,  2, 'corridor', 'pass')
room(XE,    XSE,   BOT,   YS,    2, 'kitchen')

# ---------------- unit 3 : east end, 4.5 rooms, 112 m2
room(XE,    XSE,   YS,    24.00, 3, 'bathroom', 'bath1')
room(XE,    XSE,   24.00, 26.50, 3, 'corridor')
room(XSE,   31.50, 25.00, 26.50, 3, 'corridor')
room(XE,    XSE,   26.50, TOP,   3, 'bedroom', 'bed1')
room(XSE,   33.00, 26.50, TOP,   3, 'bedroom', 'bed2')
room(33.00, RIG,   26.50, TOP,   3, 'bedroom', 'bed3')
room(XSE,   31.50, 22.00, 25.00, 3, 'bathroom', 'bath2')
room(XSE,   31.50, 19.50, 22.00, 3, 'storeroom')
room(33.60, RIG,   21.00, 23.00, 3, 'balcony')
room(31.50, 33.60, 21.00, 23.00, 3, 'living')
room(31.50, RIG,   23.00, 26.50, 3, 'living')
room(31.50, RIG,   19.50, 21.00, 3, 'living')
room(XSE,   32.00, BOT,   19.50, 3, 'kitchen')
room(32.00, RIG,   BOT,   19.50, 3, 'dining')

OPEN = []

DOORS = []
def door(o, c, s, w, kind): DOORS.append((o, c, s, w, kind))

# unit 0
door('v', XW,   25.90, 1.00, 'entrance')
door('h', 20.65, -1.50, 0.90, 'room')
door('v', 0.56, 18.00, 0.90, 'room')
door('h', 20.65,  2.00, 0.90, 'room')
door('h', 23.60,  2.00, 0.90, 'room')
door('v', 0.06, 24.50, 0.90, 'room')
door('h', Y0N,  -4.00, 0.90, 'room')
door('h', Y0N,  -1.00, 0.90, 'room')
door('h', Y0N,   2.30, 0.80, 'room')
door('v', XL0,  22.80, 0.90, 'room')
# unit 1
door('h', YN,   10.50, 1.00, 'entrance')
door('h', 25.80, 12.00, 0.90, 'room')
door('v', 13.60, 24.60, 0.80, 'room')
door('h', 25.80, 17.80, 0.80, 'room')
door('v', XC5, 28.50, 0.90, 'room')
door('v', 18.60, 28.50, 0.90, 'room')
door('v', 15.00, 28.00, 1.20, 'room')
door('v', XC8,  28.50, 0.90, 'room')
door('v', 10.90, 28.80, 0.90, 'room')
# unit 2
door('h', YS,    9.50, 1.00, 'entrance')
door('h', 20.10, 8.00, 0.90, 'room')
door('h', 20.10, 11.80, 0.90, 'room')
door('h', 20.10, 15.00, 0.90, 'room')
door('h', 20.10, 17.60, 0.80, 'room')
door('v', 18.60, 17.00, 0.80, 'room')
door('v', 18.60, 20.90, 0.90, 'room')
door('v', XC10, 16.30, 0.90, 'room')
door('v', XE,   16.30, 0.90, 'room')
door('h', 18.20, 22.20, 0.90, 'room')
# unit 3
door('v', XE,   25.80, 1.00, 'entrance')
door('h', 26.50, 28.00, 0.90, 'room')
door('h', 24.00, 28.00, 0.80, 'room')
door('v', XSE,  24.50, 0.80, 'room')
door('h', 26.50, 30.70, 0.90, 'room')
door('v', 31.50, 25.80, 0.90, 'room')
door('h', 26.50, 34.50, 0.90, 'room')
door('h', 19.50, 34.00, 0.90, 'room')
door('v', 32.00, 17.50, 0.90, 'room')
door('v', 33.60, 22.00, 0.90, 'room')
door('h', 19.50, 30.40, 0.80, 'room')
# cores
door('h', YWT_S, 5.20, 1.00, 'room')
door('h', YLOB, 23.90, 1.00, 'room')
door('v', 24.46, 24.00, 1.00, 'room')

# ---------------------------------------------------------------- build
def neighbour(p):
    for r in R:
        if r['a0'] < p[0] < r['a1'] and r['b0'] < p[1] < r['b1']:
            return r
    return None

def is_open(o, c, u, v):
    for oo, cc, s0, s1 in OPEN:
        if oo == o and abs(cc-c) < 1e-9 and u >= s0-1e-9 and v <= s1+1e-9:
            return True
    return False

ALL_A = sorted({r[k] for r in R for k in ('a0', 'a1')})
ALL_B = sorted({r[k] for r in R for k in ('b0', 'b1')})

def build_walls():
    segs = {}
    for i, r in enumerate(R):
        sides = [('h', r['b0'], r['a0'], r['a1'], -1), ('h', r['b1'], r['a0'], r['a1'], +1),
                 ('v', r['a0'], r['b0'], r['b1'], -1), ('v', r['a1'], r['b0'], r['b1'], +1)]
        for o, c, s0, s1, sgn in sides:
            pool = ALL_A if o == 'h' else ALL_B
            cuts = {s0, s1}
            for v in pool:
                if s0+1e-9 < v < s1-1e-9: cuts.add(v)
            cs = sorted(cuts)
            for u, v in zip(cs, cs[1:]):
                m = (u+v)/2
                p = (m, c+sgn*0.03) if o == 'h' else (c+sgn*0.03, m)
                nb = neighbour(p)
                if nb is None and not INNER.contains(Point(p)):
                    continue
                if nb is not None and nb['unit'] == r['unit'] and nb['name'] == r['name']:
                    continue
                if is_open(o, c, u, v):
                    t = 0.0
                elif nb is None or nb['unit'] != r['unit']:
                    t = 0.20
                elif 'balcony' in (r['typ'], nb['typ']):
                    t = 0.20
                else:
                    t = 0.12
                k = (o, round(c, 4), round(u, 4), round(v, 4))
                segs[k] = max(segs.get(k, 0.0), t)
    out = []
    for o in ('h', 'v'):
        for t in sorted({val for k, val in segs.items() if k[0] == o}):
            for c in sorted({k[1] for k, val in segs.items() if k[0] == o and val == t}):
                iv = sorted([(k[2], k[3]) for k, val in segs.items()
                             if k[0] == o and k[1] == c and val == t])
                cur = None
                for u, v in iv:
                    if cur and u <= cur[1]+1e-9:
                        cur = (cur[0], max(cur[1], v))
                    else:
                        if cur: out.append((o, c, cur[0], cur[1], t))
                        cur = (u, v)
                if cur: out.append((o, c, cur[0], cur[1], t))
    return out

def path_of(o, c, u, v):
    return [[u, c], [v, c]] if o == 'h' else [[c, u], [c, v]]
