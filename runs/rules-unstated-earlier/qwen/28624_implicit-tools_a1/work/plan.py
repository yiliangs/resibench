import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from core import *

FACADE = 0.35
TI = 0.12
walls = []
def add(path, t, name=''):
    walls.append(W(path, t, name))

def W_(u, v0, v1, t, name='', ext_s=False, ext_n=False):
    a = (u, v0); b = (u, v1)
    if ext_s: a = facade_end(b, a)
    if ext_n: b = facade_end(a, b)
    add([a, b], t, name)

def H_(v, u0, u1, t, name='', ext_w=False, ext_e=False):
    a = (u0, v); b = (u1, v)
    if ext_w: a = facade_end(b, a)
    if ext_e: b = facade_end(a, b)
    add([a, b], t, name)

# ---------------- demising / core ----------------
H_(12.60, -0.62, 7.52, 0.20, 'demise S', ext_w=True)
W_(7.52, 12.60, 17.24, 0.20, 'stair east')
H_(14.25, 7.52, 12.00, 0.20, 'nook N / shaftA S', ext_e=True)
H_(17.24, 3.60, 7.52, 0.20, 'corridor N + stair N')
W_(3.60, 12.60, 17.24, 0.15, 'corridor W')
W_(7.615, 14.25, 15.255, 0.15, 'shaftA W')
H_(15.255, 7.615, 9.34, 0.15, 'shaftA N', ext_e=True)

# ---------------- unit 0 ----------------
W_(4.335, 4.45, 8.00, 0.45, 'shaftB wall', ext_s=True)
W_(0.71, 4.45, 6.53, TI, 'B west', ext_s=True)
H_(6.53, 0.71, 1.30, TI, 'B step')
W_(1.30, 6.53, 10.48, TI, 'A east')
H_(9.10, 1.30, 3.90, TI, 'B north')
H_(10.48, -0.62, 3.90, TI, 'bath0 south', ext_w=True)
W_(1.30, 10.48, 12.60, TI, 'store0 / bath0')
W_(3.90, 8.00, 9.10, TI, 'hall0 west low')
W_(3.90, 10.48, 12.60, TI, 'hall0 west up')
H_(8.00, 3.90, 5.50, TI, 'hall0 south')
H_(8.00, 5.50, 8.60, 0.0, 'kitchen0 open')
H_(8.00, 8.60, 12.00, TI, 'living0 / C', ext_e=True)
W_(5.50, 8.00, 11.20, TI, 'hall0 / kitchen0')
H_(11.20, 5.50, 8.60, TI, 'kitchen0 north')
W_(8.60, 8.00, 12.60, TI, 'kitchen0 / C')
H_(12.60, 7.52, 12.00, TI, 'C / ensuite', ext_e=True)

# ---------------- unit 1 ----------------
H_(18.05, -3.25, 0.60, TI, 'W1 / living1')
H_(18.60, 0.60, 3.60, TI, 'D1 / living1')
H_(22.00, -1.92, 1.50, 0.0, 'kitchen1 open')
H_(22.00, 1.50, 5.05, TI, 'living1 / N2')
W_(1.50, 22.00, 26.76, TI, 'kitchen1 / N2', ext_n=True)
W_(5.05, 17.24, 26.76, TI, 'hall / east col', ext_n=True)
H_(20.40, 5.05, 9.34, TI, 'E1 / E2', ext_e=True)
H_(23.60, 5.05, 9.34, TI, 'E2 / loggia', ext_e=True)
W_(0.60, 13.85, 18.60, TI, 'W1 east')
H_(13.85, -0.62, 0.60, TI, 'W1 south')
W_(2.00, 12.60, 15.10, TI, 'bathS / store1')
H_(15.10, 0.60, 3.60, TI, 'bathS+store1 north')
W_(2.10, 16.70, 18.60, TI, 'WC east')
H_(16.70, 0.60, 2.10, TI, 'WC south')
W_(3.60, 18.60, 22.00, TI, 'living1 / D2')

# ---------------- labels (rotated) ----------------
L = []
def lab(u, v, t, unit=None):
    d = {'at_rot': (u, v), 'type': t}
    if unit is not None: d['unit'] = unit
    L.append(d)

lab(4.30, 15.00, 'corridor')
lab(-1.00, 8.50, 'bedroom', 0)      # A
lab(2.60, 6.00, 'bedroom', 0)       # B
lab(10.30, 10.30, 'bedroom', 0)     # C
lab(8.00, 6.00, 'living', 0)
lab(7.00, 9.60, 'kitchen', 0)
lab(2.60, 11.50, 'bathroom', 0)
lab(0.30, 11.50, 'storeroom', 0)
lab(10.00, 13.40, 'bathroom', 0)    # ensuite
lab(4.70, 11.00, 'corridor', 0)     # hall0
lab(-3.50, 20.00, 'living', 1)
lab(-0.20, 24.50, 'kitchen', 1)
lab(3.30, 24.50, 'bedroom', 1)      # N2
lab(-1.50, 16.00, 'bedroom', 1)     # W1
lab(7.50, 18.80, 'bedroom', 1)      # E1
lab(7.50, 22.00, 'bedroom', 1)      # E2
lab(7.50, 25.20, 'balcony', 1)
lab(1.30, 13.80, 'bathroom', 1)     # bathS
lab(2.80, 13.80, 'storeroom', 1)
lab(1.30, 17.60, 'bathroom', 1)     # WC
lab(2.80, 17.80, 'corridor', 1)     # hall D1+D2

# ---------------- doors (rotated) ----------------
DOORS = [
    ((4.47, 12.60), 0.90, 'entrance'),
    ((1.30, 9.80), 0.85, 'room'),
    ((2.60, 9.10), 0.85, 'room'),
    ((2.60, 10.48), 0.80, 'room'),
    ((0.30, 10.48), 0.80, 'room'),
    ((8.60, 11.90), 0.85, 'room'),
    ((5.50, 9.60), 0.85, 'room'),
    ((5.00, 8.00), 0.85, 'room'),
    ((10.00, 12.60), 0.80, 'room'),
    ((4.30, 17.24), 1.00, 'entrance'),
    ((0.60, 15.80), 0.85, 'room'),
    ((1.30, 15.10), 0.80, 'room'),
    ((2.80, 15.10), 0.80, 'room'),
    ((1.30, 16.70), 0.80, 'room'),
    ((3.60, 20.00), 0.90, 'room'),
    ((4.30, 22.00), 0.85, 'room'),
    ((5.05, 18.80), 0.85, 'room'),
    ((5.05, 21.50), 0.85, 'room'),
    ((7.00, 23.60), 0.90, 'room'),
]

if __name__ == '__main__':
    report(walls, FACADE, L)
