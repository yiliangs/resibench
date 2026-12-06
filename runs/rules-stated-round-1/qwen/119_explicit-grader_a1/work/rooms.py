import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import shapely
from build import (FAC, K, WW, LO, HI, U0, U2, U4E, W4, WT, IT,
                   rA, rB, clean, unit_polys, corridor_poly, boundsA)
from plan import OUT, COREU, CORES, w, f, polyA, clip

ROOMS = []
UPS = unit_polys()
def add(u, t, p):
    p = clean(p.intersection(UPS[u]))
    if not p.is_empty and p.area > 0.3:
        ROOMS.append((u, t, p))
def rAS(u0, u1, s0, s1):
    return polyA([(u0, s0-u0), (u1, s0-u1), (u1, s1-u1), (u0, s1-u0)])
def UA(*rs):
    return unary_union(list(rs))

# UNIT 1 (106, 4.5)
add(1,'corridor', rA(12.5,10.5,20,12))
add(1,'kitchen',  rA(12.5,12,16.5,14))
add(1,'bathroom', rA(16.5,12,20,14))
add(1,'living',   rA(12.5,14,20,19))
add(1,'bedroom',  rA(20,14,23.5,19))
add(1,'bedroom',  rA(23.5,14,26.5,19))
add(1,'bedroom',  rA(23.5,9.6,26.5,14))
add(1,'bathroom', rA(20,9.6,23.5,12))
add(1,'storeroom',rA(20,12,23.5,14))
add(1,'corridor', rA(19.3,9.6,20,10.5))
# UNIT 0 (82, 3.5) frame B band s[13.15,23.08], u[12.5,22]
add(0,'corridor', UA(rAS(12.5,22,20,23.1), rAS(19,22,17,20)))  # hall top + mid corridor
add(0,'living',   rAS(12.5,16,13.15,18.5))
add(0,'storeroom',rAS(12.5,16,18.5,20))
add(0,'bedroom',  rAS(16,19,13.15,17))
add(0,'bedroom',  rAS(19,22,13.15,17))
add(0,'kitchen',  rAS(16,18,17,20))
add(0,'bathroom', rAS(18,19,17,20))
# UNIT 5 (99, 4.5)
add(5,'corridor', rA(41.4,-19,44,-17))
add(5,'living',   UA(rA(41.4,-17,45,-10.1), rA(45,-17,47,-14)))
add(5,'kitchen',  rA(47,-14,50.7,-10.1))
add(5,'bedroom',  rA(47,-17,50.7,-14))
add(5,'bedroom',  UA(rA(45,-24.4,50.7,-19), rA(47,-19,50.7,-17)))
add(5,'bedroom',  rA(41.4,-24.4,45,-19))
add(5,'bathroom', rA(45,-19,47,-17))
add(5,'bathroom', rA(44,-19,45,-17))
add(5,'storeroom',rA(45,-14,47,-10.1))
# UNIT 2 (82, 3.5)
add(2,'living',   rAS(22,25,11.3,15.5))
add(2,'bedroom',  rAS(25,27.5,11.3,15.5))
add(2,'bedroom',  rAS(27.5,30,11.3,15.5))
add(2,'kitchen',  rAS(22,25,15.5,19))
add(2,'bathroom', rAS(25,27.5,15.5,19))
add(2,'storeroom',rAS(27.5,30,15.5,19))
add(2,'corridor', rAS(22,30,19,23.1))
# UNIT 3 (104, 4.5)
add(3,'living',   rAS(30,33.5,11.3,16))
add(3,'bedroom',  rAS(33.5,36.5,11.3,16))
add(3,'bedroom',  rAS(36.5,39,11.3,16))
add(3,'bedroom',  rAS(39,41.4,11.3,16))
add(3,'kitchen',  rAS(30,33.5,16,19.5))
add(3,'bathroom', rAS(33.5,36.5,16,19.5))
add(3,'bathroom', rAS(36.5,39,16,19.5))
add(3,'storeroom',rAS(39,41.4,16,19.5))
add(3,'corridor', rAS(30,41.4,19.5,23.1))
# UNIT 4 (100, 4.5)
add(4,'corridor', rAS(24,43,24.9,28.5))
add(4,'kitchen',  rAS(24,27.5,28.5,32))
add(4,'bathroom', rAS(27.5,31,28.5,32))
add(4,'living',   rAS(31,38,28.5,32))
add(4,'bedroom',  rAS(38,43,28.5,32))
add(4,'storeroom',rAS(24,27.5,32,36.2))
add(4,'bathroom', rAS(27.5,31,32,36.2))
add(4,'bedroom',  rAS(31,38,32,36.2))
add(4,'bedroom',  rAS(38,43,32,36.2))

def check():
    for i, up in enumerate(UPS):
        rs = [(t, p) for (u, t, p) in ROOMS if u == i]
        ru = unary_union([p for t, p in rs])
        cov = ru.intersection(up).area
        ov = 0
        for a in range(len(rs)):
            for b in range(a+1, len(rs)):
                ov += rs[a][1].intersection(rs[b][1]).area
        types = [t for t, p in rs]
        cnt = {t: types.count(t) for t in set(types)}
        rc = cnt.get('living',0)+cnt.get('bedroom',0)+0.5*cnt.get('kitchen',0)
        flag = '' if abs(up.area-cov) < 0.6 and ov < 0.2 else '  <<<'
        print(f'unit {i}: area {up.area:.1f} cover {cov:.1f} gap {up.area-cov:.1f} ov {ov:.2f} rc {rc} {cnt}{flag}')

if __name__ == '__main__':
    check()
