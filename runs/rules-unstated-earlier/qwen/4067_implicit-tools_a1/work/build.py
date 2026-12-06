import json
import numpy as np
from geom import *

D = Design(facade=0.3)

def L(y, x=3.0):  return snap((x, y), (-1, 0))
def R(y, x=9.0):  return snap((x, y), (1, 0))
def B(x, y=3.0):  return snap((x, y), (0, -1))
def T(x, y=35.0): return snap((x, y), (0, 1))

# ---------------- macro ----------------
yB0, yB1 = 10.04, 12.37
yA0, yA1 = 27.43, 29.75
xSW, xSPW = 5.70, 4.90
xSPB, xSPM, xSPA = 6.30, 7.00, 6.36
ySPN = 30.90
xN = 5.40
tD = 0.15   # demising / corridor
tP = 0.10   # partition

D.wall([(xSPW, yB0), (xSPW, ySPN)], tD)                 # spine west
D.wall([(xSPM, yB1), (xSPM, yA0)], tD)                  # spine east / M-E west
D.wall([(xSPA, 29.70), (xSPA, ySPN)], tD)               # corridor stub east
D.wall([(xSPW, yB0), (xSPB, yB0)], tD)                  # spine south end / S-E north
D.wall([L(yB1), (xSPW, yB1)], tD)                       # S-W | M-W
D.wall([L(yA1), (xSPW, yA1)], tD)                       # M-W | N-W
D.wall([(xSPW, ySPN), (xSPA, ySPN)], tD)                # spine north end
# stair enclosures: closed rings on the core faces
for ci in (0, 1):
    D.wall([(p[0], p[1]) for p in CORES_L[ci].exterior.coords], tD)
D.wall([(xN, ySPN), T(xN)], tD)                         # N-W | N-E
D.wall([B(xSW), (xSW, yB0)], tD)                        # S-W | S-E

# shaft ring (inside S-E bathroom)
sh = CORES_L[2]
c = list(sh.exterior.coords)
D.wall([(p[0], p[1]) for p in c], 0.12)

# ---------------- S-W  unit 2 (2.5 rooms, 51) ----------------
D.wall([L(4.40), (xSW, 4.40)], tP)                      # bedroom | living
D.wall([L(7.00), (2.80, 7.00)], 0.0)                    # kitchen open
D.wall([(2.80, 7.00), (2.80, 9.03)], 0.0)
D.wall([L(9.03), (xSW, 9.03)], tP)                      # living/kitchen | bath/hall
D.wall([(3.30, 9.03), (3.30, yB1)], tP)                 # bath | hall
D.label((2.5, 2.9), 'bedroom', 2)
D.label((4.3, 6.0), 'living', 2)
D.label((1.9, 8.0), 'kitchen', 2)
D.label((2.4, 10.8), 'bathroom', 2)
D.label((4.2, 11.3), 'corridor', 2)
D.door((xSPW, 11.30), 0.9, 'entrance')
D.door((4.50, 9.03), 0.8, 'room')
D.door((3.30, 11.30), 0.8, 'room')
D.door((4.80, 4.40), 0.8, 'room')

# ---------------- S-E  unit 1 (2.5 rooms, 50) ----------------
D.wall([B(8.20), (8.20, 4.20)], 0.0)                    # kitchen open to living
D.wall([(8.20, 4.20), (8.20, yB0)], tP)                 # hall | living/bedroom
D.wall([(8.20, 6.20), R(6.20)], tP)                     # living | bedroom
D.wall([(xSW, 4.20), (8.20, 4.20)], tP)                 # kitchen | hall/storeroom
D.wall([(7.00, 4.20), (7.00, yB0)], tP)                 # hall | storeroom/bath
D.wall([(xSW, 6.80), (7.00, 6.80)], tP)                 # storeroom | bath
D.label((9.9, 3.5), 'living', 1)
D.label((9.9, 8.2), 'bedroom', 1)
D.label((6.6, 2.6), 'kitchen', 1)
D.label((7.6, 7.5), 'corridor', 1)
D.label((6.6, 9.5), 'bathroom', 1)
D.label((6.3, 5.5), 'storeroom', 1)
D.door((7.60, yB0), 0.9, 'entrance')
D.door((8.20, 5.20), 0.8, 'room')
D.door((8.20, 8.00), 0.8, 'room')
D.door((7.60, 4.20), 0.8, 'room')
D.door((7.00, 5.50), 0.8, 'room')
D.door((7.00, 8.50), 0.8, 'room')

# ---------------- M-W  unit 0 (3.5 rooms, 60) ----------------
D.wall([L(16.00), (xSPW, 16.00)], tP)                   # bedroom A | rest
D.wall([(3.80, 16.00), (3.80, 22.00)], tP)              # hall | bedroom B / bath
D.wall([L(19.60), (3.80, 19.60)], tP)                   # bedroom B | store/bath
D.wall([(2.20, 19.60), (2.20, 22.00)], tP)              # store | bath
D.wall([L(22.00), (xSPW, 22.00)], tP)                   # hall/bath/store | living
D.wall([L(26.60), (3.30, 26.60)], 0.0)                  # kitchen open
D.wall([(3.30, 26.60), (3.30, yA1)], 0.0)
D.label((3.0, 14.2), 'bedroom', 0)
D.label((2.0, 18.0), 'bedroom', 0)
D.label((4.4, 18.0), 'corridor', 0)
D.label((3.0, 20.8), 'bathroom', 0)
D.label((1.2, 20.8), 'storeroom', 0)
D.label((2.5, 24.0), 'living', 0)
D.label((2.3, 28.3), 'kitchen', 0)
D.door((xSPW, 20.00), 0.9, 'entrance')
D.door((4.40, 16.00), 0.8, 'room')
D.door((3.80, 17.80), 0.8, 'room')
D.door((3.80, 20.80), 0.8, 'room')
D.door((4.40, 22.00), 0.8, 'room')
D.door((1.30, 19.60), 0.8, 'room')

# ---------------- M-E  unit 3 (3.5 rooms, 64) ----------------
D.wall([(9.40, yB1), (9.40, 14.80)], 0.0)               # kitchen open
D.wall([(9.40, 14.80), R(14.80)], 0.0)
D.wall([(xSPM, 18.60), R(18.60)], tP)                   # living | hall/bath
D.wall([(8.10, 18.60), (8.10, yA0)], tP)                # hall | bath/bedrooms
D.wall([(8.10, 20.40), R(20.40)], tP)                   # bath | bedroom A
D.wall([(8.10, 24.00), R(24.00)], tP)                   # bedroom A | bedroom B
D.wall([(xSPM, 25.60), (8.10, 25.60)], tP)              # hall | storeroom
D.label((10.0, 16.5), 'living', 3)
D.label((10.5, 13.5), 'kitchen', 3)
D.label((7.5, 22.0), 'corridor', 3)
D.label((10.0, 19.5), 'bathroom', 3)
D.label((10.0, 22.2), 'bedroom', 3)
D.label((10.0, 25.8), 'bedroom', 3)
D.label((7.5, 26.5), 'storeroom', 3)
D.door((xSPM, 19.60), 0.9, 'entrance')
D.door((7.55, 18.60), 0.8, 'room')
D.door((8.10, 19.50), 0.8, 'room')
D.door((8.10, 22.00), 0.8, 'room')
D.door((8.10, 24.80), 0.8, 'room')
D.door((7.55, 25.60), 0.8, 'room')

# ---------------- N-W  unit 5 (1.5 rooms, 32) ----------------
D.wall([(3.60, yA1), (3.60, 32.00)], tP)                # bath | hall
D.wall([L(32.00), (xN, 32.00)], tP)                     # bath/hall | kitchen/living
D.wall([(2.60, 32.00), (2.60, 34.20)], 0.0)             # kitchen open
D.wall([L(34.20), (2.60, 34.20)], 0.0)
D.label((4.3, 30.3), 'corridor', 5)
D.label((2.0, 31.2), 'bathroom', 5)
D.label((1.5, 33.1), 'kitchen', 5)
D.label((3.0, 35.5), 'living', 5)
D.door((xSPW, 30.30), 0.9, 'entrance')
D.door((3.60, 31.20), 0.8, 'room')
D.door((4.50, 32.00), 0.8, 'room')

# ---------------- N-E  unit 4 (2.5 rooms, 42) ----------------
D.wall([(7.70, yA1), (7.70, 35.00)], tP)                # hall | bath/bedroom
D.wall([(7.70, 31.80), R(31.80)], tP)                   # bath/store | bedroom
D.wall([(9.80, yA1), (9.80, 31.80)], tP)                # bath | storeroom
D.wall([(xN, 33.00), (7.70, 33.00)], tP)                # hall | living
D.wall([(7.70, 35.00), R(35.00)], tP)                   # bedroom | living/kitchen
D.wall([(9.40, 35.00), T(9.40)], 0.0)                   # kitchen open to living
D.label((7.0, 31.5), 'corridor', 4)
D.label((8.7, 30.7), 'bathroom', 4)
D.label((10.7, 30.7), 'storeroom', 4)
D.label((9.7, 33.4), 'bedroom', 4)
D.label((7.0, 36.2), 'living', 4)
D.label((10.5, 36.2), 'kitchen', 4)
D.door((xSPA, 30.30), 0.9, 'entrance')
D.door((7.70, 30.80), 0.8, 'room')
D.door((7.70, 32.40), 0.8, 'room')
D.door((10.70, 31.80), 0.8, 'room')
D.door((7.00, 33.00), 0.8, 'room')

# ---------------- public corridor ----------------
D.label((5.8, 20.0), 'corridor')
D.door((xSPB, 11.20), 0.9, 'room')
D.door((xSPA, 28.60), 0.9, 'room')

if __name__ == '__main__':
    comps, assigned, walls_xy, labels_xy, doors_xy, net, unlabeled = D.analyse()
    walls, labels, doors = D.build()
    out = {
        'facade': D.facade,
        'walls': [{'path': p, 'thickness': t} for p, t in walls],
        'labels': ([({'at': p, 'type': typ, 'unit': u} if u is not None else {'at': p, 'type': typ}) for p, typ, u in labels]),
        'doors': [{'at': p, 'width': w, 'kind': k} for p, w, k in doors],
    }
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    print('wrote layout.json')
