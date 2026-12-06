import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from data import OUT, OUTL, CORES, CORESL, to_local, to_global, L

FAC = 0.30
TD = 0.25      # demising / corridor / core walls
TI = 0.12      # internal partitions
MIR = 56.08    # mirror axis * 2
GB = 28.04     # boundary between the two stair groups

CA = dict(w=8.91, s=13.88, n=19.52, e=14.22)
CB = dict(w=8.90, s=36.58, n=42.20, e=14.24)


def _ext(v, which):
    g = LineString([(-5, v), (20, v)]).intersection(OUTL)
    pts = list(g.coords) if hasattr(g, 'coords') else [c for p in g.geoms for c in p.coords]
    return (min if which == 'w' else max)(p[0] for p in pts)


def west(v):
    return _ext(v, 'w')


def east(v):
    return _ext(v, 'e')


class B:
    def __init__(self):
        self.walls = []
        self.labels = []
        self.doors = []

    def w(self, path, t):
        self.walls.append(([(float(x), float(y)) for x, y in path], t))

    def lab(self, u, v, ty, unit=None):
        self.labels.append((u, v, ty, unit))

    def d(self, u, v, width, kind):
        self.doors.append((u, v, width, kind))


def build(a=6.0, c1=19.0, cw=6.0, td=None, ti=None, fac=None):
    global TD, TI, FAC
    if td is not None:
        TD = td
    if ti is not None:
        TI = ti
    if fac is not None:
        FAC = fac
    b = B()
    hw = TD / 2.0
    hi = TI / 2.0
    W = cw - hw                 # unit W east clear edge
    us = W - 1.90               # west strip east clear edge
    uw = us + hi                # partition centre
    es = us + TI                # service strip west clear edge

    for mir in (False, True):
        T = (lambda v: v) if not mir else (lambda v: MIR - v)
        uS, uW, uN = (4, 3, 5) if mir else (0, 1, 2)
        cf_w = CB['w'] if mir else CA['w']
        cf_s = (MIR - CB['n']) if mir else CA['s']
        cf_n = (MIR - CB['s']) if mir else CA['n']
        cwc = cf_w - hw         # core west wall centre
        csc = cf_s - hw
        cnc = cf_n + hw
        tailN = cf_s - hw       # far clear end of S tail
        nse = cf_n + hw         # N south clear edge, east part

        def P(u, v):
            return (u, T(v))

        def wall(path, t):
            b.w([P(u, v) for u, v in path], t)

        def lab(u, v, ty, un):
            b.lab(*P(u, v), ty, un)

        def door(u, v, wd, k):
            b.d(*P(u, v), wd, k)

        # ---------------- public / demising walls ----------------------
        wall([(west(T(a)) + 0.05, a), (cwc, a)], TD)
        wall([(west(T(c1)) + 0.05, c1), (cwc, c1)], TD)
        wall([(cw, a), (cw, c1)], TD)
        wall([(cwc, a), (cwc, cnc)], TD)
        wall([(cwc, csc), (east(T(csc)) - 0.05, csc)], TD)
        wall([(cwc, cnc), (east(T(cnc)) - 0.05, cnc)], TD)
        if not mir:
            wall([(west(T(GB)) + 0.05, GB), (east(T(GB)) - 0.05, GB)], TD)
        lab((cw + cf_w) / 2, (a + c1) / 2 + 1.0, 'corridor', None)
        # door from public corridor into the stair landing
        door(cwc, (CA['s'] + 1.6) if not mir else (MIR - CB['n'] + 1.6), 1.2, 'room')

        # ---------------- UNIT S : 114 m2, 4.5 rooms -------------------
        kv = a - 1.60
        lv = 5.35
        b3w = 8.85
        hx = 10.25
        ba = 6.28
        ab = 9.95
        st = 11.05
        wall([(lv, FAC - 0.1), (lv, kv)], 0.0)
        wall([(lv, kv), (lv, a)], TI)
        wall([(lv, kv), (b3w, kv)], TI)
        wall([(b3w, FAC - 0.1), (b3w, kv)], TI)
        wall([(b3w, kv), (east(T(kv)) - 0.05, kv)], TI)
        wall([(hx, kv), (hx, csc)], TI)
        wall([(hx, ba), (east(T(ba)) - 0.05, ba)], TI)
        wall([(hx, ab), (east(T(ab)) - 0.05, ab)], TI)
        wall([(cwc, st), (hx, st)], TI)
        lab(2.6, (FAC + a - hw) / 2, 'living', uS)
        lab(7.0, (FAC + kv) / 2, 'kitchen', uS)
        lab(7.4, (kv + a - hw) / 2 + 0.05, 'corridor', uS)
        lab(11.6, (FAC + kv) / 2, 'bedroom', uS)
        lab(12.3, (kv + ba) / 2, 'bathroom', uS)
        lab(12.3, (ba + ab) / 2, 'bedroom', uS)
        lab(12.3, (ab + tailN) / 2, 'bedroom', uS)
        lab(9.55, (st + tailN) / 2, 'storeroom', uS)
        door(7.5, a, 1.0, 'entrance')
        door(lv, a - 0.9, 0.85, 'room')
        door(7.0, kv, 0.85, 'room')
        door(9.5, kv, 0.85, 'room')
        door(hx, (kv + ba) / 2, 0.75, 'room')
        door(hx, (ba + ab) / 2 - 0.6, 0.85, 'room')
        door(hx, ab + 0.55, 0.85, 'room')
        door(9.55, st, 0.7, 'room')

        # ---------------- UNIT W : 68 m2, 2.5 rooms --------------------
        bedn = a + 4.35
        bathn = a + 2.71
        halln = a + 6.00
        stw = a + 8.00
        kitn = c1 - 2.30
        wall([(uw, a), (uw, stw)], TI)
        wall([(west(T(bedn)) + 0.05, bedn), (uw, bedn)], TI)
        wall([(uw, bathn), (cw, bathn)], TI)
        wall([(uw, halln), (cw, halln)], TI)
        wall([(uw, stw), (cw, stw)], TI)
        wall([(west(T(kitn)) + 0.05, kitn), (cw, kitn)], 0.0)
        lab((FAC + us) / 2, (a + hw + bedn) / 2, 'bedroom', uW)
        lab((FAC + us) / 2 - 0.4, (bedn + halln) / 2 + 0.6, 'living', uW)
        lab((FAC + W) / 2, (kitn + c1 - hw) / 2, 'kitchen', uW)
        lab((es + W) / 2, (a + hw + bathn) / 2, 'bathroom', uW)
        lab((es + W) / 2, (bathn + halln) / 2, 'corridor', uW)
        lab((es + W) / 2, (halln + stw) / 2, 'storeroom', uW)
        door(cw, a + 4.5, 1.0, 'entrance')
        door(uw, a + 3.5, 0.85, 'room')
        door(uw, a + 5.2, 0.85, 'room')
        door((es + W) / 2, bathn, 0.75, 'room')
        door((es + W) / 2, halln, 0.7, 'room')

        # ---------------- UNIT N : 111 m2, 4.5 rooms -------------------
        hW, hE = 6.70, 8.30
        livn = 23.36
        bthx = 4.44
        bthn = c1 + 2.51
        kit2 = 22.46
        b23 = 25.26
        stx = 10.26
        stn = 21.16
        wall([(hW - hi, c1), (hW - hi, GB)], TI)
        wall([(hE + hi, c1), (hE + hi, GB)], TI)
        wall([(west(T(livn)) + 0.05, livn), (hW - hi, livn)], TI)
        wall([(bthx, c1), (bthx, bthn)], TI)
        wall([(bthx, bthn), (hW - hi, bthn)], TI)
        wall([(hE + hi, kit2), (east(T(kit2)) - 0.05, kit2)], TI)
        wall([(hE + hi, b23), (east(T(b23)) - 0.05, b23)], TI)
        wall([(stx, nse), (stx, stn)], TI)
        wall([(hE + hi, stn), (stx, stn)], TI)
        lab(3.0, (livn + GB - hw) / 2, 'living', uN)
        lab(2.2, (c1 + hw + livn) / 2 - 0.3, 'bedroom', uN)
        lab(5.5, (c1 + hw + bthn) / 2, 'bathroom', uN)
        lab((hW + hE) / 2, (c1 + 2.0 + GB) / 2, 'corridor', uN)
        lab(12.0, (nse + kit2) / 2, 'kitchen', uN)
        lab(12.0, (kit2 + b23) / 2, 'bedroom', uN)
        lab(12.0, (b23 + GB - hw) / 2, 'bedroom', uN)
        lab(9.3, (nse + stn) / 2, 'storeroom', uN)
        door(7.5, c1, 1.0, 'entrance')
        door(hW - hi, (bthn + livn) / 2, 0.85, 'room')
        door(hW - hi, (livn + GB) / 2, 0.85, 'room')
        door(hW - hi, (c1 + hw + bthn) / 2, 0.75, 'room')
        door(hE + hi, (stn + kit2) / 2, 0.85, 'room')
        door(hE + hi, (kit2 + b23) / 2, 0.85, 'room')
        door(hE + hi, (b23 + GB) / 2, 0.85, 'room')
        door(hE + hi, (nse + stn) / 2, 0.7, 'room')
    return b


def core_filler(b):
    """Fill every dead pocket inside a core bounding box with wall material,
    decomposed into exact horizontal rectangles so nothing overlaps the cores."""
    for C, cs in ((CA, [CORESL[3], CORESL[0]]), (CB, [CORESL[1], CORESL[2]])):
        bb = box(C['w'], C['s'], C['e'], C['n'])
        free = bb.difference(unary_union(cs))
        parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else ([free] if free.area > 1e-9 else [])
        for p in parts:
            if p.area < 0.005:
                continue
            rings = [p.exterior] + list(p.interiors)
            xs = sorted({round(c[0], 4) for r in rings for c in r.coords})
            ys = sorted({round(c[1], 4) for r in rings for c in r.coords})
            def rect(xa, xb, ya, yb):
                if (xb - xa) >= (yb - ya):
                    b.w([(xa - 0.02, (ya + yb) / 2), (xb + 0.02, (ya + yb) / 2)], (yb - ya) + 0.04)
                else:
                    b.w([((xa + xb) / 2, ya - 0.02), ((xa + xb) / 2, yb + 0.02)], (xb - xa) + 0.04)

            for y0, y1 in zip(ys, ys[1:]):
                run = None
                for x0, x1 in zip(xs, xs[1:]):
                    inside = p.covers(Point((x0 + x1) / 2, (y0 + y1) / 2))
                    if inside and run is None:
                        run = x0
                    if not inside and run is not None:
                        rect(run, x0, y0, y1)
                        run = None
                if run is not None:
                    rect(run, xs[-1], y0, y1)
        xin = east((C['s'] + C['n']) / 2) - FAC
        gap = xin - C['e']
        if gap > 0.005:
            b.w([(C['e'] + gap / 2, C['s'] - 0.05), (C['e'] + gap / 2, C['n'] + 0.05)], gap + 0.02)


def emit(b, path='/home/agent/work/layout.json'):
    walls = [{'path': [[round(float(x), 2), round(float(y), 2)] for x, y in to_global(p)],
              'thickness': round(t, 2)} for p, t in b.walls]
    labels = []
    for u, v, ty, un in b.labels:
        x, y = to_global([(u, v)])[0]
        d = {'at': [round(float(x), 2), round(float(y), 2)], 'type': ty}
        if un is not None:
            d['unit'] = un
        labels.append(d)
    doors = []
    for u, v, wd, k in b.doors:
        x, y = to_global([(u, v)])[0]
        doors.append({'at': [round(float(x), 2), round(float(y), 2)], 'width': round(wd, 2), 'kind': k})
    obj = {'facade': FAC, 'walls': walls, 'labels': labels, 'doors': doors}
    with open(path, 'w') as f:
        json.dump(obj, f)
    return obj


if __name__ == '__main__':
    a = float(sys.argv[1]) if len(sys.argv) > 1 else 6.0
    c1 = float(sys.argv[2]) if len(sys.argv) > 2 else 19.0
    cw = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0
    b = build(a, c1, cw)
    core_filler(b)
    emit(b)
    print('a=%.2f c1=%.2f cw=%.2f  walls=%d labels=%d doors=%d' % (a, c1, cw, len(b.walls), len(b.labels), len(b.doors)))
