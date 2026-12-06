import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA, OUTLINE, CORES, faces, report

S = 0.0711
C = 1 / math.sqrt(1 + S * S)
SN = S * C

def xy(u, v):
    return [round(u * C - v * SN, 2), round(u * SN + v * C, 2)]

def uv(x, y):
    return (x * C + y * SN, -x * SN + y * C)

# ---------------- parameters (rotated frame) ----------------
P = dict(
    cs=7.20,      # south band north edge / south corridor south edge
    wE=7.65,      # west unit east edge
    wN=15.50,     # west unit north edge
    ncN=15.40,    # north corridor north edge
    tabE=10.20,   # unit4 entrance tab east edge
    s3=13.30,     # south band split (unit3 | unit2)
    eW=17.82,     # east unit west edge (= stair bar east face wall)
    u1N=13.15,    # east unit north edge
)

def build(P):
    cs, wE, wN, ncN, tabE, s3, eW, u1N = (P[k] for k in ('cs','wE','wN','ncN','tabE','s3','eW','u1N'))
    W = []   # (path_uv, thickness)
    L = []   # (label_uv, type, unit)
    D = []   # (at_uv, width, kind)

    def wall(pts, t):
        W.append((pts, t))
    def lab(p, ty, u=None):
        L.append((p, ty, u))
    def door(p, w, k):
        D.append((p, w, k))

    # ---- primary demising walls ----
    wall([[1.60, cs], [25.60, cs]], 0.20)                 # south band north wall
    wall([[wE, cs], [wE, wN]], 0.20)                      # west unit east wall
    wall([[1.60, wN], [wE, wN]], 0.20)                    # west unit north wall
    wall([[wE, 13.58], [tabE, 13.58]], 0.20)              # unit4 tab south wall
    wall([[tabE, 13.58], [tabE, ncN]], 0.20)              # unit4 tab east wall
    wall([[tabE, ncN], [25.60, ncN]], 0.20)               # north corridor north wall
    wall([[eW, cs], [eW, 10.55]], 0.20)                   # east unit west wall + bar east core wall
    wall([[16.30, u1N], [25.60, u1N]], 0.20)              # east unit north wall
    wall([[s3, 0.30], [s3, cs]], 0.20)                    # unit3 | unit2

    # ---- core walls ----
    wall([[9.245, 8.96], [eW, 8.96]], 0.20)               # bar south
    wall([[9.245, 8.96], [9.245, 10.56]], 0.20)           # bar west
    wall([[9.245, 10.56], [11.82, 10.56]], 0.20)          # bar north (west of lift)
    wall([[11.82, 10.56], [11.82, 12.46]], 0.20)          # lift west
    wall([[11.82, 12.46], [13.629, 12.46]], 0.20)         # lift north
    wall([[13.629, 10.47], [13.629, 13.668]], 0.28)       # lift/stair gap fill
    wall([[11.82, 10.60], [13.629, 10.60]], 0.28)         # bar/lift gap fill
    wall([[13.629, 13.668], [16.393, 13.668]], 0.20)      # stair tower north
    wall([[16.393, 10.55], [16.393, 13.668]], 0.20)       # stair tower east
    wall([[16.393, 10.55], [eW, 10.55]], 0.20)            # bar north (east of tower)

    # ---- unit 0 (west wing, 2.5 rooms) ----
    wall([[5.60, cs], [5.60, 11.90]], 0.15)
    wall([[5.60, 9.50], [wE, 9.50]], 0.15)
    wall([[1.60, 11.90], [wE, 11.90]], 0.15)
    wall([[4.70, 11.90], [4.70, wN]], 0.15)
    wall([[4.70, 13.30], [wE, 13.30]], 0.15)
    lab([3.6, 9.5], 'living', 0)
    lab([3.1, 13.7], 'bedroom', 0)
    lab([6.2, 12.6], 'corridor', 0)
    lab([6.2, 14.4], 'bathroom', 0)
    lab([6.7, 10.7], 'kitchen', 0)
    lab([6.7, 8.3], 'storeroom', 0)
    door([wE, 12.6], 1.00, 'entrance')
    door([5.15, 11.90], 0.80, 'room')
    door([6.70, 11.90], 0.80, 'room')
    door([4.70, 12.6], 0.80, 'room')
    door([6.20, 13.30], 0.80, 'room')
    door([6.70, 9.50], 0.80, 'room')
    door([5.60, 10.70], 0.80, 'room')

    # ---- unit 1 (east wing, 2.5 rooms) ----
    wall([[21.00, cs], [21.00, u1N]], 0.15)
    wall([[21.00, 10.35], [25.60, 10.35]], 0.15)
    wall([[19.60, 9.00], [21.00, 9.00]], 0.15)
    wall([[19.60, cs], [19.60, u1N]], 0.15)
    wall([[16.393, 10.55], [19.60, 10.55]], 0.15)
    lab([23.3, 8.7], 'living', 1)
    lab([23.3, 11.9], 'bedroom', 1)
    lab([20.3, 11.3], 'corridor', 1)
    lab([18.0, 12.0], 'kitchen', 1)
    lab([18.7, 8.9], 'bathroom', 1)
    lab([20.3, 8.1], 'storeroom', 1)
    door([20.30, u1N], 1.00, 'entrance')
    door([21.00, 9.80], 0.80, 'room')
    door([21.00, 12.00], 0.80, 'room')
    door([19.60, 12.00], 0.80, 'room')
    door([19.60, 9.70], 0.80, 'room')
    door([20.30, 9.00], 0.80, 'room')

    # ---- unit 2 (south east, 3.5 rooms) ----
    wall([[s3, 4.50], [20.00, 4.50]], 0.15)
    wall([[20.00, 4.50], [22.00, 4.50]], 0.00)            # open living/kitchen/dining
    wall([[16.50, 0.30], [16.50, 4.50]], 0.15)
    wall([[20.00, 0.30], [20.00, 4.50]], 0.15)
    wall([[15.50, 4.50], [15.50, cs]], 0.15)
    wall([[18.50, 4.50], [18.50, cs]], 0.15)
    wall([[22.00, 4.50], [22.00, cs]], 0.00)
    lab([22.8, 2.4], 'living', 2)
    lab([18.2, 2.4], 'bedroom', 2)
    lab([14.7, 2.4], 'bedroom', 2)
    lab([17.0, 5.9], 'corridor', 2)
    lab([14.2, 5.9], 'bathroom', 2)
    lab([20.2, 5.9], 'kitchen', 2)
    door([16.80, cs], 1.00, 'entrance')
    door([17.50, 4.50], 0.80, 'room')
    door([16.00, 4.50], 0.80, 'room')
    door([15.50, 5.80], 0.80, 'room')
    door([18.50, 5.80], 0.80, 'room')

    # ---- unit 3 (south west, 3.5 rooms) ----
    wall([[6.00, 0.30], [6.00, 4.50]], 0.15)
    wall([[9.40, 0.30], [9.40, 4.50]], 0.15)
    wall([[5.00, 4.50], [s3, 4.50]], 0.15)
    wall([[5.00, 4.50], [5.00, 6.00]], 0.15)
    wall([[1.60, 6.00], [7.90, 6.00]], 0.15)
    wall([[7.90, 4.50], [7.90, 6.00]], 0.15)
    wall([[4.00, 6.00], [4.00, cs]], 0.15)
    wall([[10.60, 4.50], [10.60, cs]], 0.15)
    lab([3.3, 2.4], 'living', 3)
    lab([7.7, 2.4], 'bedroom', 3)
    lab([11.2, 2.4], 'bedroom', 3)
    lab([9.2, 5.9], 'corridor', 3)
    lab([6.4, 5.2], 'bathroom', 3)
    lab([2.8, 6.6], 'storeroom', 3)
    lab([11.8, 5.9], 'kitchen', 3)
    door([9.20, cs], 1.00, 'entrance')
    door([8.60, 4.50], 0.80, 'room')
    door([10.00, 4.50], 0.80, 'room')
    door([10.60, 5.80], 0.80, 'room')
    door([6.60, 6.00], 0.80, 'room')
    door([4.50, 6.00], 0.80, 'room')
    door([4.00, 6.60], 0.80, 'room')

    # ---- unit 4 (north band, 4.5 rooms) ----
    wall([[5.30, wN], [5.30, 18.90]], 0.15)
    wall([[5.30, 16.70], [11.00, 16.70]], 0.15)
    wall([[wE, wN], [wE, 20.70]], 0.15)
    wall([[11.00, ncN], [11.00, 16.70]], 0.15)
    wall([[11.00, 16.70], [11.00, 20.70]], 0.00)          # open kitchen / living
    wall([[16.00, ncN], [16.00, 20.70]], 0.15)
    wall([[16.00, 16.70], [21.50, 16.70]], 0.15)
    wall([[19.53, 16.70], [19.53, 20.70]], 0.15)
    wall([[21.50, ncN], [21.50, 18.90]], 0.15)
    lab([3.4, 17.2], 'bedroom', 4)
    lab([6.5, 17.8], 'bathroom', 4)
    lab([6.5, 16.1], 'corridor', 4)
    lab([10.1, 15.9], 'corridor', 4)
    lab([9.4, 18.7], 'kitchen', 4)
    lab([13.5, 18.0], 'living', 4)
    lab([18.7, 16.1], 'corridor', 4)
    lab([17.7, 18.5], 'bedroom', 4)
    lab([20.5, 17.7], 'bathroom', 4)
    lab([23.5, 17.0], 'bedroom', 4)
    door([9.50, 13.58], 1.00, 'entrance')
    door([wE, 16.10], 0.80, 'room')
    door([5.30, 16.10], 0.80, 'room')
    door([6.60, 16.70], 0.80, 'room')
    door([9.40, 16.70], 0.80, 'room')
    door([11.00, 16.10], 0.90, 'room')
    door([16.00, 16.10], 0.90, 'room')
    door([17.70, 16.70], 0.80, 'room')
    door([20.50, 16.70], 0.80, 'room')
    door([21.50, 16.10], 0.80, 'room')

    # ---- public corridor + stair access ----
    lab([12.5, 8.1], 'corridor')
    door([16.50, 8.96], 1.20, 'room')                     # corridor -> staircase

    walls = [{'path': [xy(u, v) for u, v in pts], 'thickness': t} for pts, t in W]
    labels = []
    for p, ty, u in L:
        d = {'at': xy(*p), 'type': ty}
        if u is not None:
            d['unit'] = u
        labels.append(d)
    doors = [{'at': xy(*p), 'width': w, 'kind': k} for p, w, k in D]
    return {'facade': 0.30, 'walls': walls, 'labels': labels, 'doors': doors}

if __name__ == '__main__':
    lay = build(P)
    with open('layout.json', 'w') as f:
        json.dump(lay, f)
    report(lay)
