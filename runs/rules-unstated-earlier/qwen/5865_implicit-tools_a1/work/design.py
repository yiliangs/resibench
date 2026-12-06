import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split

outline = [[7.59, 2.69], [7.26, 2.75], [7.26, 2.76], [3.86, 3.43], [3.85, 3.42], [3.52, 3.49], [3.47, 3.5], [3.34, 2.82], [0.36, 3.41], [0.5, 4.12], [0.49, 4.13], [0.0, 4.22], [0.2, 5.24], [0.22, 5.23], [1.98, 14.24], [2.05, 14.6], [9.08, 13.19], [10.65, 12.88], [13.26, 12.36], [20.26, 10.95], [20.22, 10.77], [18.33, 1.14], [18.32, 1.15], [18.22, 0.63], [17.86, 0.71], [17.85, 0.71], [17.72, 0.0], [14.69, 0.59], [14.83, 1.3], [14.8, 1.31], [14.4, 1.38], [14.4, 1.39], [10.99, 2.06], [10.99, 2.05], [10.66, 2.11], [10.62, 2.12], [10.49, 1.45], [7.5, 2.03], [7.62, 2.68], [7.59, 2.69]]
core = [[9.14, 8.84], [9.89, 12.65], [12.3, 12.17], [11.55, 8.36]]

O = np.array([2.05, 14.6])
d = np.array([20.26, 10.95]) - O
u = d / np.linalg.norm(d)
w = np.array([u[1], -u[0]])

def G(s, t):
    p = O + s * u + t * w
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

FAC = 0.3
STEP = 6.9
CE = 13.0
CB = 5.9
KW = 14.3
BATHW = 16.85
BED12 = 14.0
HW = 5.6
AB = 2.95
KITW = 3.0
KBT = 7.0
HLB = 5.65
B3S = 9.05
WCT = 8.05
WCW = 16.75
TABT = 9.9   # balcony wall line over tabs

walls = []
zero = []
def W(pts, th):
    (walls if th > 0 else zero).append((pts, th))

# core walls
W([(7.995, 0.15), (7.995, 4.325)], 0.15)
W([(10.615, 0.15), (10.615, 4.325)], 0.15)
W([(7.995, 4.325), (10.615, 4.325)], 0.15)
W([(7.995, 0.335), (10.615, 0.335)], 0.10)
# public corridor
W([(STEP, 4.325), (7.995, 4.325)], 0.15)
W([(10.615, 4.325), (CE, 4.325)], 0.15)
W([(STEP, 4.325), (STEP, 10.4)], 0.15)
W([(STEP, CB), (CE, CB)], 0.15)
W([(CE, 4.325), (CE, CB)], 0.15)
# unit 0
W([(0.15, 4.325), (HW, 4.325)], 0.10)
W([(HW, 4.325), (STEP, 4.325)], 0.0)   # hallU open to kitchen
W([(AB, 0.15), (AB, 4.325)], 0.10)
W([(HW, 0.15), (HW, 4.325)], 0.10)
W([(HW, 2.8), (7.995, 2.8)], 0.10)
W([(KITW, 4.325), (KITW, KBT)], 0.10)
W([(0.15, HLB), (KITW, HLB)], 0.0)
W([(KITW, KBT), (STEP, KBT)], 0.0)
W([(0.15, TABT), (3.58, TABT), (3.58, 10.4)], 0.15)  # unit0 tab balcony
# unit 1
W([(10.615, 4.325), (18.45, 4.325)], 0.15)
W([(BED12, 0.15), (BED12, 4.325)], 0.10)
W([(BATHW, 0.15), (BATHW, 4.325)], 0.10)
W([(CE, 5.6), (18.45, 5.6)], 0.0)
W([(10.54, CB), (10.54, B3S)], 0.10)
W([(STEP, B3S), (10.54, B3S)], 0.0)
W([(KW, 5.6), (KW, WCT)], 0.0)
W([(KW, WCT), (WCW, WCT)], 0.10)
W([(KW, WCT), (KW, 10.4)], 0.10)
W([(WCW, WCT), (WCW, TABT)], 0.10)
W([(7.81, 10.4), (7.81, TABT), (10.86, TABT), (10.86, 10.4)], 0.15)
W([(15.15, 10.4), (15.15, TABT), (18.45, TABT)], 0.15)

labels = [
    ((3.5, 8.3), 'living', 0),
    ((4.9, 5.6), 'kitchen', 0),
    ((1.5, 2.2), 'bedroom', 0),
    ((4.2, 2.2), 'bedroom', 0),
    ((6.8, 1.5), 'bathroom', 0),
    ((6.8, 3.6), 'corridor', 0),
    ((1.6, 5.0), 'corridor', 0),
    ((2.0, 10.6), 'balcony', 0),
    ((12.4, 7.8), 'living', 1),
    ((16.3, 6.8), 'kitchen', 1),
    ((12.2, 2.2), 'bedroom', 1),
    ((15.4, 2.2), 'bedroom', 1),
    ((8.7, 7.4), 'bedroom', 1),
    ((17.6, 2.2), 'bathroom', 1),
    ((15.5, 5.0), 'corridor', 1),
    ((15.9, 9.0), 'bathroom', 1),
    ((9.0, 5.1), 'corridor', None),
    ((9.3, 10.6), 'balcony', 1),
    ((16.7, 10.6), 'balcony', 1),
]

doors = [
    ((9.3, 4.325), 1.0, 'room'),
    ((7.4, 4.325), 0.95, 'entrance'),
    ((CE, 5.1), 0.95, 'entrance'),
    ((1.8, 4.325), 0.8, 'room'),
    ((HW, 3.6), 0.8, 'room'),
    ((6.8, 2.8), 0.8, 'room'),
    ((2.0, TABT), 0.8, 'room'),
    ((13.5, 4.325), 0.8, 'room'),
    ((15.4, 4.325), 0.8, 'room'),
    ((17.6, 4.325), 0.8, 'room'),
    ((10.54, 6.6), 0.8, 'room'),
    ((15.9, WCT), 0.8, 'room'),
    ((9.3, TABT), 0.8, 'room'),
    ((17.5, TABT), 0.8, 'room'),
]

op = Polygon(outline)
cp = Polygon(core)
interior = op.buffer(-FAC, join_style=2)
solids = [LineString([G(*p) for p in pts]).buffer(th / 2, cap_style=2) for pts, th in walls]
wu = unary_union(solids)
base = interior.difference(cp).difference(wu)
polys = list(base.geoms) if isinstance(base, MultiPolygon) else [base]

def extend_outside(a, b, poly):
    dv = (b - a) / np.linalg.norm(b - a)
    ea, eb = a.copy(), b.copy()
    for _ in range(8):
        if not poly.contains(Point(*G(*ea))): break
        ea = ea - 0.15 * dv
    for _ in range(8):
        if not poly.contains(Point(*G(*eb))): break
        eb = eb + 0.15 * dv
    return ea, eb

for pts, th in zero:
    a, b = np.array(pts[0], float), np.array(pts[-1], float)
    base_line = LineString([G(*a), G(*b)])
    nxt = []
    for p in polys:
        inter = p.intersection(base_line)
        if inter.length > 0.05:
            ea, eb = extend_outside(a, b, p)
            line = LineString([G(*ea), G(*eb)])
            r = split(p, line)
            nxt.extend(g for g in r.geoms if g.area > 1e-9)
        else:
            nxt.append(p)
    polys = nxt

def region_of(pt):
    q = Point(*pt)
    for i, p in enumerate(polys):
        if p.contains(q):
            return i
    return None

net = {0: 0.0, 1: 0.0}
print("regions:")
assigned = {}
for at, typ, un in labels:
    i = region_of(G(*at))
    if i is None:
        print("  LABEL NOT IN ANY REGION:", at, typ, un); continue
    if i in assigned:
        print("  DUPLICATE REGION for", at, typ, un, "and", assigned[i])
    assigned[i] = (at, typ, un)
    a = polys[i].area
    print(f"  {typ:10s} unit={un} local={at} area={a:.2f}")
    if un is not None and typ != 'balcony':
        net[un] += a
for i, p in enumerate(polys):
    if i not in assigned and p.area > 0.02:
        c = p.representative_point()
        print(f"  UNLABELED area={p.area:.2f} global ({c.x:.2f},{c.y:.2f})")
print("net unit0 = %.2f (66), unit1 = %.2f (83)" % (net[0], net[1]))

print("doors:")
for at, wd, kind in doors:
    gp = G(*at)
    q = Point(*gp)
    hit = None
    for pts, th in walls:
        ls = LineString([G(*p) for p in pts])
        if ls.distance(q) < 0.02:
            hit = (pts, th, ls); break
    if hit is None:
        print("  DOOR NOT ON WALL:", at); continue
    pts, th, ls = hit
    pr = ls.project(q)
    dd = ls.interpolate(min(pr + 0.01, ls.length))
    d0 = ls.interpolate(max(pr - 0.01, 0))
    vx, vy = dd.x - d0.x, dd.y - d0.y
    n = np.hypot(vx, vy); vx, vy = vx / n, vy / n
    px, py = -vy, vx
    off = th / 2 + 0.06
    sides = []
    for sgn in (1, -1):
        pp = Point(gp[0] + sgn * off * px, gp[1] + sgn * off * py)
        if cp.contains(pp):
            sides.append('CORE'); continue
        r = None
        for i, (at2, typ, un) in assigned.items():
            if polys[i].contains(pp):
                r = f"{typ}(u{un})"; break
        sides.append(r or 'unknown')
    print(f"  {kind:8s} {at} w={wd}: {sides[0]} <-> {sides[1]}")

out = {
    "facade": FAC,
    "walls": [{"path": [G(*p) for p in pts], "thickness": th} for pts, th in walls + zero],
    "labels": [{"at": G(*at), "type": typ, **({"unit": un} if un is not None else {})} for at, typ, un in labels],
    "doors": [{"at": G(*at), "width": wd, "kind": k} for at, wd, k in doors],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'), indent=1)
print("wrote layout.json")
