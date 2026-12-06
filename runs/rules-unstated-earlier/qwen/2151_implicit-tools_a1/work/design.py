import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import layout_engine as E
from layout_engine import R, clip, FREE, INNER, CORES, SPACES, add
import geom

X0 = 8.77; X2 = 22.99; X1 = 15.79; X3 = 24.4; XB = 23.55
def P(*rects): return clip(unary_union(rects))

# ---------------- public corridor ----------------
add(None, 'corridor', P(R(0.3,6.96,7.07,12.34),
                        R(6.26,6.96,18.85,8.66),
                        R(7.07,8.66,12.74,10.17),
                        R(12.74,8.66,18.52,10.1),
                        R(15.36,10.1,18.52,12.34)))

# ---------------- balconies ----------------
add(2, 'balcony', P(R(X2, 0.3, XB, 6.96)))
add(3, 'balcony', P(R(XB, 0.3, X3, 6.96)))

# ---------------- UNIT 0 (2.5) ----------------
add(0, 'living',    P(R(0.3, 3.0, 4.6, 6.96)))
add(0, 'bedroom',   P(R(0.3, 0.3, 4.6, 3.0)))
add(0, 'kitchen',   P(R(4.6, 2.4, X0, 4.6)))
add(0, 'corridor',  P(R(4.6, 4.6, X0, 6.96)))
add(0, 'bathroom',  P(R(6.6, 0.3, X0, 2.4)))
add(0, 'storeroom', P(R(4.6, 0.3, 6.6, 2.4)))

# ---------------- UNIT 2 (3.5) ----------------
add(2, 'living',    P(R(X0, 2.6, 13.6, 6.96)))
add(2, 'bedroom',   P(R(X0, 0.3, 13.6, 2.6)))
add(2, 'bedroom',   P(R(13.6, 0.3, 17.4, 3.3)))
add(2, 'kitchen',   P(R(13.6, 3.3, 17.4, 6.96)))
add(2, 'corridor',  P(R(17.4, 4.6, X2, 6.96)))
add(2, 'dining',    P(R(17.4, 2.6, X2, 4.6)))
add(2, 'bathroom',  P(R(17.4, 0.3, 19.8, 2.6)))
add(2, 'storeroom', P(R(19.8, 0.3, X2, 2.6)))

# ---------------- UNIT 1 (3.5) ----------------
add(1, 'living',    P(R(0.3, 12.34, 5.0, 17.26), R(0.3, 17.26, 5.0, 18.11)))
add(1, 'corridor',  P(R(5.0, 12.34, 15.79, 13.54), R(7.07, 11.57, 12.74, 12.34), R(12.74, 11.57, 15.36, 12.34)))
add(1, 'bedroom',   P(R(5.0, 13.54, 8.6, 17.26), R(5.0, 17.26, 8.6, 18.11)))
add(1, 'bedroom',   P(R(8.6, 13.54, 11.8, 17.26), R(8.6, 17.26, 9.54, 18.11)))
add(1, 'kitchen',   P(R(13.9, 13.54, 15.79, 17.26), R(11.8, 15.6, 13.9, 17.26)))
add(1, 'bathroom',  P(R(11.8, 13.54, 13.9, 15.6)))
add(1, 'storeroom', P(R(12.74, 10.1, 15.36, 11.57)))

# ---------------- UNIT 3 (3.5) ----------------
add(3, 'corridor',  P(R(15.79, 12.34, 22.0, 13.54), R(20.5, 9.5, 22.0, 12.34)))
add(3, 'living',    P(R(15.79, 13.54, 22.0, 17.26)))
add(3, 'bedroom',   P(R(22.0, 12.34, 24.2, 17.26)))
add(3, 'bedroom',   P(R(24.2, 12.34, 26.34, 17.26)))
add(3, 'kitchen',   P(R(22.0, 9.5, 24.5, 12.34)))
add(3, 'bathroom',  P(R(24.5, 9.5, 26.34, 12.34)))
add(3, 'dining',    P(R(20.49, 6.96, 26.34, 9.5)))
add(3, 'storeroom', P(R(X3, 0.3, 26.34, 6.96)))

DOORS = [
 (5.4, 6.96, 0.9, 'entrance'),  # unit0 hall <- left landing
 (4.6, 5.6, 0.8, 'room'),
 (5.5, 4.6, 0.8, 'room'),
 (7.5, 2.4, 0.8, 'room'),
 (5.5, 2.4, 0.8, 'room'),
 (2.5, 3.0, 0.8, 'room'),
 (18.0, 6.96, 0.9, 'entrance'), # unit2 hall <- spine
 (17.4, 5.6, 0.8, 'room'),
 (18.5, 4.6, 0.9, 'room'),
 (18.5, 2.6, 0.8, 'room'),
 (21.0, 2.6, 0.8, 'room'),
 (13.6, 5.0, 0.9, 'room'),
 (15.5, 3.3, 0.8, 'room'),
 (11.0, 2.6, 0.8, 'room'),
 (6.0, 12.34, 0.9, 'entrance'), # unit1 hall <- left landing
 (5.0, 15.0, 0.9, 'room'),
 (6.8, 13.54, 0.8, 'room'),
 (10.2, 13.54, 0.8, 'room'),
 (14.6, 13.54, 0.8, 'room'),
 (12.7, 13.54, 0.8, 'room'),
 (14.0, 11.57, 0.8, 'room'),
 (16.8, 12.34, 0.9, 'entrance'), # unit3 hall <- hall_upper
 (18.0, 13.54, 0.9, 'room'),
 (22.0, 12.9, 0.8, 'room'),
 (22.0, 10.8, 0.8, 'room'),
 (21.2, 9.5, 0.9, 'room'),
 (24.5, 9.8, 0.8, 'room'),
 (24.2, 15.0, 0.8, 'room'),
 (25.5, 6.96, 0.8, 'room'),
 (9.6, 8.83, 0.9, 'room'),     # corridor -> stair12 (core edge)
 (18.47, 10.8, 0.9, 'room'),   # corridor -> stair5 (core edge)
 (22.99, 3.5, 0.9, 'room'),     # unit2 -> balcony2
 (23.8, 6.96, 0.9, 'room'),    # unit3 dining -> balcony3
]

if __name__ == '__main__':
    walls = E.build_walls()
    res, polys = E.report(walls)
    tot = {}
    for s, p in res:
        a = p.area if p else 0
        u = s['unit']
        print(u, s['type'], round(a,2), 'OK' if p else 'MISSING')
        if u is not None and s['type'] != 'balcony':
            tot[u] = tot.get(u, 0) + a
    print('NET', {k: round(v,2) for k,v in sorted(tot.items())})
    print('targets', {0:52,1:86,2:87,3:89})
    print('n walls', len(walls), 'n polys', len(polys))
