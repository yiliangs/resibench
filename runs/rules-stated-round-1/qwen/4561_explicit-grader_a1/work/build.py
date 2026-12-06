import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union, polygonize
from frame import DATA, OUT, CORES, to_local, to_world, W

FAC = 0.30
WALLS = []   # (path_local, thickness)
LABELS = []  # (pt_local, type, unit)
DOORS = []   # (pt_local, width, kind, orient)  orient 'h' or 'v'

def H(v, u0, u1, t=0.10):
    WALLS.append(([(u0, v), (u1, v)], t))

def V(u, v0, v1, t=0.10):
    WALLS.append(([(u, v0), (u, v1)], t))

def L(u, v, ty, un=None):
    LABELS.append(((u, v), ty, un))

def D(u, v, w, kind, orient):
    DOORS.append(((u, v), w, kind, orient))

# ---------------- global ----------------
# core A: landing u[3.68,10.77] v[7.30,9.41]; flight u[9.31,10.77] v[5.92,9.41]
# core B: landing u[18.33,25.40] v[7.30,9.41]; flight u[18.33,19.78] v[5.92,9.41]
H(9.47, 3.605, 10.845, 0.15)      # A north
V(3.605, 7.235, 13.80, 0.15)       # A west + N1 divider
H(7.235, 3.605, 9.235, 0.15)       # A landing south
V(9.235, 5.845, 7.235, 0.15)       # A flight west
H(5.845, 9.235, 19.855, 0.15)      # long south (flightA / corridor / flightB)
V(10.835, 7.30, 9.485, 0.15)       # A flight east
V(18.255, 7.30, 9.485, 0.15)       # B flight west
H(9.47, 18.255, 25.475, 0.15)     # B north
V(25.475, 7.235, 13.80, 0.15)      # B east + N3 divider
H(7.235, 19.705, 25.475, 0.15)     # B landing south
V(19.845, 5.845, 7.235, 0.15)      # B flight east
# north/south demising
H(7.30, -3.80, 3.605, 0.15)
H(7.30, 10.845, 18.255, 0.15)
H(7.30, 25.475, 32.80, 0.15)
# unit demising
V(10.0, 9.41, 13.80, 0.20)
V(20.0, 9.41, 13.80, 0.20)
V(9.31, 0.0, 5.92, 0.20)
V(23.65, 0.0, 7.235, 0.12)
# shaft box (shaft u[21.96,23.61] v[4.18,4.40]) inside S2 east edge
H(4.14, 21.90, 23.65, 0.12)
V(21.91, 0.0, 4.45, 0.12)
H(4.45, 21.90, 23.65, 0.12)

# ---------------- N1  unit 0 (63, 3.5) ----------------
H(9.65, -3.80, 2.60, 0.10)         # bedrooms south wall (west part)
V(2.60, 9.65, 10.55, 0.10)         # hall ext west wall
H(10.55, 2.60, 3.605, 0.10)        # hall ext north wall
V(0.55, 9.65, 13.80, 0.10)         # bed1|bed2
V(-2.15, 7.30, 9.65, 0.10)         # bath|kitchen
V(-0.55, 7.30, 9.65, 0.10)         # kitchen|hall
H(8.65, -0.55, 0.95, 0.10)         # WC north
V(0.95, 7.30, 8.65, 0.10)          # WC east
V(7.45, 11.95, 13.80, 0.10)        # loggia west
H(11.95, 7.45, 10.0, 0.10)         # loggia south
L(-1.5, 11.7, 'bedroom', 0)
L(1.6, 12.2, 'bedroom', 0)
L(-2.9, 8.5, 'bathroom', 0)
L(-1.35, 8.5, 'kitchen', 0)
L(2.2, 8.0, 'corridor', 0)
L(0.2, 8.0, 'bathroom', 0)
L(6.0, 11.0, 'living', 0)
L(8.7, 12.9, 'balcony', 0)
D(4.5, 9.47, 1.0, 'entrance', 'h')
D(3.605, 10.05, 0.8, 'room', 'v')   # hall ext -> living
D(0.0, 9.65, 0.8, 'room', 'h')      # hall -> bed1
D(1.6, 9.65, 0.8, 'room', 'h')      # hall -> bed2
D(-0.55, 9.15, 0.8, 'room', 'v')    # hall -> kitchen
D(0.2, 8.65, 0.8, 'room', 'h')      # hall -> WC
D(-2.9, 9.65, 0.8, 'room', 'h')     # bed1 -> en-suite bath
D(7.45, 12.8, 0.9, 'room', 'v')     # living -> loggia

# ---------------- N2  unit 2 (53, 2.5) ----------------
H(9.55, 10.0, 20.0, 0.10)
V(13.65, 9.55, 13.80, 0.10)        # bed|living
V(12.55, 7.30, 9.55, 0.10)         # bath|hall
V(15.25, 7.30, 9.55, 0.10)         # hall|kitchen
L(11.8, 11.6, 'bedroom', 2)
L(16.8, 11.6, 'living', 2)
L(11.7, 8.4, 'bathroom', 2)
L(13.9, 8.4, 'corridor', 2)
L(16.7, 8.4, 'kitchen', 2)
D(19.0, 9.47, 1.0, 'entrance', 'h')
D(14.4, 9.55, 0.8, 'room', 'h')     # hall -> living
D(13.1, 9.55, 0.8, 'room', 'h')     # hall -> bedroom
D(12.55, 8.4, 0.8, 'room', 'v')
D(15.25, 8.4, 0.8, 'room', 'v')

# ---------------- N3  unit 5 (63, 3.5) ----------------
V(23.35, 11.65, 13.80, 0.10)        # living west part | east part
H(11.65, 23.35, 25.475, 0.10)      # living | kitchen
H(9.65, 26.60, 32.80, 0.10)        # bedrooms south wall
V(26.60, 9.65, 10.55, 0.10)        # hall ext east wall
H(10.55, 25.475, 26.60, 0.10)      # hall ext north wall
V(28.95, 9.65, 13.80, 0.10)        # bed1|bed2
V(30.05, 7.30, 9.65, 0.10)         # hall|bath
L(21.6, 11.6, 'living', 5)
L(24.4, 12.7, 'kitchen', 5)
L(27.6, 12.0, 'bedroom', 5)
L(30.6, 11.6, 'bedroom', 5)
L(28.0, 8.5, 'corridor', 5)
L(31.2, 8.5, 'bathroom', 5)
D(21.5, 9.47, 1.0, 'entrance', 'h')
D(25.475, 10.05, 0.8, 'room', 'v')  # hall ext -> living
D(24.4, 11.65, 0.8, 'room', 'h')    # living -> kitchen
D(27.6, 9.65, 0.8, 'room', 'h')     # hall -> bed1
D(29.5, 9.65, 0.8, 'room', 'h')     # hall -> bed2
D(30.05, 8.5, 0.8, 'room', 'v')

# ---------------- S1  unit 1 (70, 3.5) ----------------
H(5.55, -3.80, 9.31, 0.10)
V(-1.20, 0.0, 5.55, 0.10)          # loggia|bed1
V(1.55, 0.0, 5.55, 0.10)           # bed1|bed2
V(4.35, 0.0, 5.55, 0.10)           # bed2|living
V(-1.25, 5.55, 7.30, 0.10)         # kitchen|hall
V(5.65, 5.55, 7.30, 0.10)          # hall|bath
V(7.45, 5.55, 7.30, 0.10)          # bath|store
L(-2.5, 2.9, 'balcony', 1)
L(0.1, 2.9, 'bedroom', 1)
L(2.95, 2.9, 'bedroom', 1)
L(6.8, 2.9, 'living', 1)
L(-2.4, 6.4, 'kitchen', 1)
L(2.2, 6.4, 'corridor', 1)
L(6.55, 6.4, 'bathroom', 1)
L(8.35, 6.4, 'storeroom', 1)
D(4.5, 7.235, 1.0, 'entrance', 'h')
D(-1.25, 6.4, 0.8, 'room', 'v')
D(5.65, 6.4, 0.8, 'room', 'v')
D(0.1, 5.55, 0.8, 'room', 'h')
D(2.95, 5.55, 0.8, 'room', 'h')
D(5.0, 5.55, 0.8, 'room', 'h')
D(8.35, 5.55, 0.8, 'room', 'h')
D(-1.20, 2.9, 0.9, 'room', 'v')    # bed1 -> loggia

# ---------------- S2  unit 3 (70, 3.5) ----------------
H(4.13, 9.31, 19.865, 0.12)
V(19.865, 4.07, 5.92, 0.13)
V(12.75, 0.0, 4.13, 0.10)          # bed1|bed2
V(16.05, 0.0, 4.13, 0.10)          # bed2|living
V(11.65, 4.13, 5.92, 0.10)         # kitchen|hall
V(17.25, 4.13, 5.92, 0.10)         # hall|bath
L(11.05, 2.2, 'bedroom', 3)
L(14.4, 2.2, 'bedroom', 3)
L(18.5, 2.2, 'living', 3)
L(22.8, 2.2, 'balcony', 3)
L(10.5, 5.0, 'kitchen', 3)
L(14.4, 5.0, 'corridor', 3)
L(18.5, 5.0, 'bathroom', 3)
D(14.3, 5.845, 1.0, 'entrance', 'h')
D(11.65, 5.0, 0.8, 'room', 'v')
D(17.25, 5.0, 0.8, 'room', 'v')
D(12.2, 4.13, 0.8, 'room', 'h')
D(14.4, 4.13, 0.8, 'room', 'h')
D(16.65, 4.13, 0.8, 'room', 'h')
D(21.90, 2.2, 0.9, 'room', 'v')    # living -> loggia

# ---------------- S3  unit 4 (53, 2.5) ----------------
H(4.55, 23.65, 30.05, 0.10)
V(27.05, 0.0, 4.55, 0.10)          # bed|living
V(28.25, 4.55, 7.30, 0.10)         # hall|bath
V(30.05, 4.55, 7.30, 0.10)         # bath|kitchen
H(4.55, 30.05, 32.80, 0.0)         # kitchen open to living
V(30.15, 0.0, 2.45, 0.10)          # loggia west
H(2.45, 30.15, 32.80, 0.10)        # loggia north
L(25.3, 2.4, 'bedroom', 4)
L(28.8, 3.4, 'living', 4)
L(31.5, 1.2, 'balcony', 4)
L(25.9, 5.9, 'corridor', 4)
L(29.15, 5.9, 'bathroom', 4)
L(31.2, 5.9, 'kitchen', 4)
D(24.6, 7.235, 1.0, 'entrance', 'h')
D(25.0, 4.55, 0.8, 'room', 'h')
D(27.65, 4.55, 0.8, 'room', 'h')
D(28.25, 5.9, 0.8, 'room', 'v')
D(30.15, 1.3, 0.9, 'room', 'v')    # living -> loggia

# public corridor
L(14.5, 6.6, 'corridor')

# fix N1 bathroom door: bathroom must be en-suite off bedroom1 OR off hall.
# bathroom u[-3.55,-2.2] neighbours: kitchen(east), bedroom1(north). use bedroom1 en-suite?
# instead open bathroom to kitchen is not allowed -> put door from bedroom1 and add WC later.

def build():
    walls = [{"path": [W(p) for p in path], "thickness": t} for path, t in WALLS]
    labels = []
    for p, ty, un in LABELS:
        d = {"at": W(p), "type": ty}
        if un is not None:
            d["unit"] = un
        labels.append(d)
    doors = [{"at": W(p), "width": w, "kind": k} for p, w, k, o in DOORS]
    return {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}

if __name__ == '__main__':
    out = build()
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    print('walls', len(WALLS), 'labels', len(LABELS), 'doors', len(DOORS))
