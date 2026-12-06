import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import geom
from model import Layout, clip_end

OUT = geom.outline
STAIR, LIFT1, SHAFT, LIFT2 = geom.cores

P = dict(s1=2.0, s2=18.9, sW=10.25, sE=10.68, tS=18.2, tN=18.63,
         cw=21.0, ce=23.3, td=0.2, ti=0.15, tc=0.2,
         tLK=14.6, sK=0.2, tH0=16.6, sB=6.6, sWC=4.0,
         tH1=16.8, sB1a=12.9, sB1b=16.6, tBath=14.4, tLK1=15.0, sK1=21.2,
         sBed2=-0.2, tBed2=23.2, tKit2=24.5, tBath2=22.0,
         sBed3=21.4, tBed3=23.7, tKit3=24.9, tBath3=22.2)

def build(P):
    L = Layout()
    g = lambda k: P[k]
    s1, s2, sW, sE = g('s1'), g('s2'), g('sW'), g('sE')
    tS, tN, cw, ce = g('tS'), g('tN'), g('cw'), g('ce')
    td, ti, tc = g('td'), g('ti'), g('tc')
    W = lambda t, a, b, th=None: L.wall([(t, a), (t, b)], th if th is not None else td)
    H = lambda s, a, b, th=None: L.wall([(a, s), (b, s)], th if th is not None else td)

    for c in geom.cores:
        L.wall(list(c.buffer(tc/2.0, join_style=2).exterior.coords), tc)

    lobS0, lobS1 = 5.39, 8.53
    lobN0, lobN1 = 13.90, 15.72
    W(cw, s1, lobS0); W(cw, lobN1, s2)
    L.wall([(cw, lobS0), (20.43, lobS0), (20.43, 6.73), (cw, 6.73)], tc)
    W(18.03, lobS0, lobS1); H(lobS0-0.1, 18.03, cw+0.1)
    W(18.03, lobN0, lobN1); H(lobN1-0.1, 18.03, cw+0.1)
    W(ce, s1, s2)
    H(s1, tS, ce); H(s2, tN, ce)
    L.label(22.1, 11.0, 'corridor')

    W(tS, -6, s1)
    H(sW, 10.0, 18.03)
    W(tN, s2, 26)
    H(sE, ce, 30)

    # ---------------- UNIT 0 (SW, 4.5) ----------------
    tLK, sK, tH0, sB, sWC = g('tLK'), g('sK'), g('tH0'), g('sB'), g('sWC')
    W(tLK, -6, sK, ti)
    H(sK, tLK, tS, ti)
    L.wall([(tLK, sK), (tLK, s1)], 0)
    H(s1, 10.0, cw, ti)
    W(tH0, s1, sW, ti)
    H(sB, 10.0, tH0, ti)
    W(18.13, s1, lobS0, ti)
    H(sWC, 18.13, cw, ti)
    H(8.6, tH0, 18.13, ti)
    L.label(17.35, 9.4, 'storeroom', 0)
    L.door(17.35, 8.6, 0.7)
    L.label(13.0, -1.6, 'living', 0)
    L.label(17.4, -1.6, 'bedroom', 0)
    L.label(17.4, 1.1, 'kitchen', 0)
    L.label(14.0, 4.0, 'bedroom', 0)
    L.label(14.0, 7.6, 'bedroom', 0)
    L.label(17.35, 5.0, 'corridor', 0)
    L.label(19.5, 3.0, 'bathroom', 0)
    L.label(19.5, 4.7, 'bathroom', 0)
    L.door(tLK, -1.5, 0.9)
    L.door(tH0, 4.0, 0.9); L.door(tH0, 7.6, 0.9)
    L.door(17.35, s1, 0.9)
    L.door(18.13, 3.0, 0.8); L.door(18.13, 4.7, 0.8)
    L.door(18.03, 7.6, 1.0, 'entrance')

    # ---------------- UNIT 1 (NW, 4.5) ----------------
    tH1, sB1a, sB1b, tBath, tLK1, sK1 = g('tH1'), g('sB1a'), g('sB1b'), g('tBath'), g('tLK1'), g('sK1')
    W(tH1, sW, s2, ti)
    H(sB1a, 10.0, tH1, ti)
    H(sB1b, 10.0, tH1, ti)
    W(tBath, sB1b, s2, ti)
    H(s2, 10.0, tN, ti)
    W(18.13, 16.98, s2, ti)
    W(tLK1, sK1, 26, ti)
    H(sK1, tLK1, tN, ti)
    L.wall([(tLK1, sK1), (tLK1, s2)], 0)
    L.label(14.0, 11.0, 'bedroom', 1)
    L.label(14.0, 14.7, 'bedroom', 1)
    L.label(15.6, 17.7, 'bathroom', 1)
    L.label(13.0, 17.7, 'storeroom', 1)
    L.label(17.45, 12.0, 'corridor', 1)
    L.label(19.5, 17.9, 'bathroom', 1)
    L.label(13.2, 21.8, 'living', 1)
    L.label(17.2, 20.0, 'kitchen', 1)
    L.label(17.2, 22.9, 'bedroom', 1)
    L.door(tH1, 11.0, 0.9); L.door(tH1, 14.7, 0.9)
    L.door(tH1, 17.7, 0.8); L.door(13.0, sB1b, 0.8)
    L.door(18.13, 17.9, 0.8)
    L.door(18.03, 14.8, 1.0, 'entrance')
    L.door(tLK1, 22.9, 0.9)
    L.door(17.45, s2, 0.9)

    # ---------------- UNIT 2 (SE, 3.5) ----------------
    sBed2, tBed2, tKit2, tBath2 = g('sBed2'), g('tBed2'), g('tKit2'), g('tBath2')
    H(sBed2, tS, 30, ti)
    W(tBed2, -6, sBed2, ti)
    H(s1, ce, 30, ti)
    W(tKit2, sBed2, s1, ti)
    W(tBath2, sBed2, s1, ti)
    W(19.4, sBed2, s1, ti)
    L.label(18.8, 0.9, 'storeroom', 2)
    L.door(18.85, sBed2, 0.7)
    L.label(21.5, -2.0, 'bedroom', 2)
    L.label(25.8, -2.0, 'bedroom', 2)
    L.label(26.2, 0.9, 'kitchen', 2)
    L.label(20.7, 0.9, 'bathroom', 2)
    L.label(23.2, 0.9, 'corridor', 2)
    L.label(25.0, 6.0, 'living', 2)
    L.door(tBath2, 0.9, 0.8)
    L.door(tKit2, 0.9, 0.9)
    L.door(22.6, sBed2, 0.9)
    L.door(23.85, sBed2, 0.9)
    L.door(24.1, s1, 1.2)
    L.door(22.7, s1, 1.0, 'entrance')

    # ---------------- UNIT 3 (NE, 3.5) ----------------
    sBed3, tBed3, tKit3, tBath3 = g('sBed3'), g('tBed3'), g('tKit3'), g('tBath3')
    H(sBed3, tN, 30, ti)
    W(tBed3, sBed3, 26, ti)
    H(s2, ce, 30, ti)
    W(tKit3, s2, sBed3, ti)
    W(tBath3, s2, sBed3, ti)
    W(19.8, s2, sBed3, ti)
    L.label(19.2, 20.1, 'storeroom', 3)
    L.door(19.2, sBed3, 0.7)
    L.label(21.0, 23.2, 'bedroom', 3)
    L.label(25.5, 23.2, 'bedroom', 3)
    L.label(26.2, 20.1, 'kitchen', 3)
    L.label(20.1, 20.1, 'bathroom', 3)
    L.label(23.5, 20.1, 'corridor', 3)
    L.label(25.0, 14.5, 'living', 3)
    L.door(tBath3, 20.1, 0.8)
    L.door(tKit3, 20.1, 0.9)
    L.door(22.9, sBed3, 0.9)
    L.door(24.25, sBed3, 0.85)
    L.door(24.1, s2, 1.2)
    L.door(22.7, s2, 1.0, 'entrance')

    for i, (path, th) in enumerate(L.walls):
        p = list(path)
        if len(p) == 2:
            a, b = p
            d = (b[0]-a[0], b[1]-a[1]); n = math.hypot(*d)
            if n > 0:
                d = (d[0]/n, d[1]/n)
                if not OUT.contains(Point(a)):
                    p[0] = clip_end(b, (-d[0], -d[1]))
                if not OUT.contains(Point(b)):
                    p[1] = clip_end(a, d)
                L.walls[i] = (p, th)
    return L

if __name__ == '__main__':
    kw = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
    PP = dict(P); PP.update(kw)
    L = build(PP)
    L.report()
