import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
TH = math.radians(55.0)
C, S = math.cos(TH), math.sin(TH)

def to_glob(p):
    u, v = p
    return (round(u*C + v*S, 2), round(u*S - v*C, 2))

def to_loc(p):
    x, y = p
    return (x*C + y*S, x*S - y*C)

def core_poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p['holes'])
    return Polygon(p)

OUT = Polygon(D['outline'])
CORES = [core_poly(c['polygon']) for c in D['cores']]
FAC = 0.30

# ---------------- design parameters (local frame) ----------------
P = dict(
    GB=24.78,      # group boundary
    W4=10.5,       # unit4 strip east wall
    E5=39.2,       # unit5 strip west wall
    td=0.20, tp=0.10,
)

walls = []   # (path_local, thickness)
labels = []  # (pt_local, type, unit)
doors = []   # (pt_local, width, kind)

def W(path, t):
    walls.append((path, t))

def L(pt, ty, u=None):
    labels.append((pt, ty, u))

def Dr(pt, w, k):
    doors.append((pt, w, k))

GB = P['GB']; W4 = P['W4']; E5 = P['E5']
td = P['td']; tp = P['tp']

# ---- stair1 / elev1 geometry (local, from core transform) ----
s1 = dict(u0=12.95, u1=17.85, v0=1.06, v1=3.86)
e1 = dict(u0=18.03, u1=19.32, v0=1.06, v1=2.47)
s2 = dict(u0=31.71, u1=36.64, v0=1.06, v1=3.87)
e2 = dict(u0=30.23, u1=31.53, v0=1.06, v1=2.46)

# ---------------- global demising + core walls ----------------
W([(GB, -4.9), (GB, 10.2)], td)
W([(W4, -6.0), (W4, s1['v0'])], td)
W([(W4, s1['v1']), (W4, 10.2)], td)
W([(W4, s1['v0']), (e1['u1'], s1['v0'])], td)          # notch4 south + stair1 south + elev1 south
W([(W4, s1['v1']), (e1['u0'], s1['v1'])], td)          # notch4 north + stair1 north
W([(s1['u0'], s1['v0']), (s1['u0'], s1['v1'])], td)    # stair1 west
W([(17.94, s1['v0']), (17.94, 3.96)], 0.18)            # sliver stair1|elev1
W([(e1['u0'], e1['v1']), (e1['u1'], e1['v1'])], 0.15)  # elev1 north
W([(e1['u1'], 0.9), (e1['u1'], e1['v1'])], td)    # elev1 east
W([(e1['u1'], e1['v1']), (GB, e1['v1'])], td)          # unit0|unit1

W([(E5, -6.0), (E5, s2['v0'])], td)
W([(E5, s2['v1']), (E5, 10.2)], td)
W([(e2['u0'], s2['v0']), (E5, s2['v0'])], td)          # elev2 south + stair2 south + notch5 south
W([(e2['u1'], s2['v1']), (E5, s2['v1'])], td)          # sliver + stair2 north + notch5 north
W([(s2['u1'], s2['v0']), (s2['u1'], s2['v1'])], td)    # stair2 east
W([(31.62, s2['v0']), (31.62, 3.97)], 0.18)            # sliver elev2|stair2
W([(e2['u0'], e2['v1']), (e2['u1'], e2['v1'])], 0.15)  # elev2 north
W([(e2['u0'], 0.9), (e2['u0'], e2['v1'])], td)    # elev2 west
W([(GB, e2['v1']), (e2['u0'], e2['v1'])], td)          # unit2|unit3

# stair voids (holes in the staircase cores) filled solid
W([(14.08, 2.435), (16.73, 2.435)], 0.45)
W([(32.83, 2.44), (35.52, 2.44)], 0.45)

# ---------------- UNIT 4 (west strip + notch) ----------------
W([(7.0, 4.6), (W4, 4.6)], tp)
W([(7.0, -2.5), (W4, -2.5)], tp)
W([(9.05, -2.5), (9.05, -6.0)], tp)
Dr((s1['u0'], 2.46), 1.0, 'entrance')
Dr((9.0, 4.6), 0.85, 'room')
Dr((8.2, -2.5), 0.85, 'room')
Dr((9.8, -2.5), 0.85, 'room')
L((8.9, 7.2), 'bedroom', 4)
L((8.9, 1.0), 'living', 4)
L((8.2, -3.5), 'kitchen', 4)
L((9.75, -3.5), 'bathroom', 4)

# ---------------- UNIT 0 (north west) ----------------
W([(16.0, 3.86), (16.0, 5.3)], tp)          # living | hall
W([(16.0, 5.2), (16.0, 9.6)], 0.0)          # living | kitchen (open)
W([(18.03, 5.3), (18.03, 9.6)], tp)        # kitchen | bed1
W([(16.0, 5.3), (GB, 5.3)], tp)             # hall north
W([(21.4, 5.3), (21.4, 10.2)], tp)          # bed1 | bed2
W([(17.94, 3.96), (GB, 3.96)], tp)          # hall | bath/storeroom
W([(21.4, 2.47), (21.4, 3.96)], tp)         # bath | storeroom
# balcony 0
W([(12.9, 9.6), (19.3, 9.6)], td)
W([(12.9, 9.6), (12.9, 10.6)], td)
W([(19.3, 9.6), (19.3, 10.6)], td)
Dr((14.0, 3.86), 1.0, 'entrance')
Dr((16.0, 4.6), 0.85, 'room')
Dr((19.7, 5.3), 0.85, 'room')
Dr((22.0, 5.3), 0.85, 'room')
Dr((19.7, 3.96), 0.85, 'room')
Dr((22.5, 3.96), 0.85, 'room')
Dr((14.5, 9.6), 0.9, 'room')
L((13.0, 6.5), 'living', 0)
L((17.0, 7.5), 'kitchen', 0)
L((20.0, 4.6), 'corridor', 0)
L((19.7, 7.5), 'bedroom', 0)
L((23.0, 7.5), 'bedroom', 0)
L((19.7, 3.2), 'bathroom', 0)
L((23.0, 3.2), 'storeroom', 0)
L((16.0, 10.4), 'balcony', 0)

# ---------------- UNIT 1 (south west) ----------------
W([(W4, -0.24), (GB, -0.24)], tp)           # hall / storeroom south
W([(22.5, -0.24), (22.5, 0.96)], tp)        # hall east end
W([(19.0, 0.96), (GB, 0.96)], tp)       # hall | kitchen/bath extension
W([(16.0, -4.9), (16.0, -0.24)], tp)        # living | bed1
W([(20.3, -4.9), (20.3, -0.24)], tp)        # bed1 | bed2
W([(22.0, 0.96), (22.0, 2.47)], tp)         # kitchen | bath
# balcony 1 (bump A2)
W([(20.4, -4.82), (24.44, -4.82)], td)
Dr((14.0, 1.06), 1.0, 'entrance')
Dr((13.0, -0.24), 0.85, 'room')
Dr((18.0, -0.24), 0.85, 'room')
Dr((21.0, -0.24), 0.85, 'room')
Dr((20.7, 0.96), 0.85, 'room')
Dr((22.3, 0.96), 0.85, 'room')
Dr((22.5, 0.35), 0.85, 'room')
Dr((22.5, -4.82), 0.9, 'room')
L((12.0, 0.35), 'corridor', 1)
L((13.0, -2.5), 'living', 1)
L((18.0, -2.5), 'bedroom', 1)
L((22.5, -2.5), 'bedroom', 1)
L((20.7, 1.7), 'kitchen', 1)
L((23.3, 1.7), 'bathroom', 1)
L((23.6, 0.35), 'storeroom', 1)
L((22.4, -5.3), 'balcony', 1)

# ---------------- UNIT 2 (north east) ----------------
W([(34.0, 3.87), (34.0, 5.3)], tp)
W([(34.0, 5.2), (34.0, 9.6)], 0.0)
W([(31.71, 5.3), (31.71, 9.6)], tp)
W([(GB, 5.3), (34.0, 5.3)], tp)
W([(28.1, 5.3), (28.1, 10.2)], tp)
W([(GB, 3.97), (31.62, 3.97)], tp)
W([(28.1, 2.46), (28.1, 3.97)], tp)
W([(30.35, 9.6), (36.75, 9.6)], td)
W([(30.35, 9.6), (30.35, 10.6)], td)
W([(36.75, 9.6), (36.75, 10.6)], td)
Dr((35.2, 3.87), 1.0, 'entrance')
Dr((34.0, 4.6), 0.85, 'room')
Dr((30.5, 5.3), 0.85, 'room')
Dr((27.0, 5.3), 0.85, 'room')
Dr((30.0, 3.97), 0.85, 'room')
Dr((26.5, 3.97), 0.85, 'room')
Dr((35.0, 9.6), 0.9, 'room')
L((36.5, 6.5), 'living', 2)
L((32.8, 7.5), 'kitchen', 2)
L((31.0, 4.6), 'corridor', 2)
L((29.8, 7.5), 'bedroom', 2)
L((26.5, 7.5), 'bedroom', 2)
L((29.8, 3.2), 'bathroom', 2)
L((26.5, 3.2), 'storeroom', 2)
L((33.5, 10.4), 'balcony', 2)

# ---------------- UNIT 3 (south east) ----------------
W([(GB, -0.24), (E5, -0.24)], tp)
W([(27.0, -0.24), (27.0, 0.96)], tp)
W([(GB, 0.96), (30.5, 0.96)], tp)
W([(27.5, 0.96), (27.5, 2.46)], tp)
W([(33.9, -4.9), (33.9, -0.24)], tp)
W([(29.4, -4.9), (29.4, -0.24)], tp)
W([(34.16, -4.82), (E5, -4.82)], td)
Dr((35.2, 1.06), 1.0, 'entrance')
Dr((36.5, -0.24), 0.85, 'room')
Dr((31.5, -0.24), 0.85, 'room')
Dr((28.5, -0.24), 0.85, 'room')
Dr((28.8, 0.96), 0.85, 'room')
Dr((27.2, 0.96), 0.85, 'room')
Dr((27.0, 0.35), 0.85, 'room')
Dr((36.5, -4.82), 0.9, 'room')
L((38.0, 0.35), 'corridor', 3)
L((36.5, -2.5), 'living', 3)
L((31.5, -2.5), 'bedroom', 3)
L((27.0, -2.5), 'bedroom', 3)
L((28.8, 1.7), 'kitchen', 3)
L((26.2, 1.7), 'bathroom', 3)
L((25.9, 0.35), 'storeroom', 3)
L((36.5, -5.3), 'balcony', 3)

# ---------------- UNIT 5 (east strip + notch) ----------------
W([(E5, 4.6), (42.7, 4.6)], tp)
W([(E5, -2.5), (42.7, -2.5)], tp)
W([(40.65, -2.5), (40.65, -6.0)], tp)
Dr((36.68, 2.46), 1.1, 'entrance')
Dr((40.8, 4.6), 0.85, 'room')
Dr((41.5, -2.5), 0.85, 'room')
Dr((39.9, -2.5), 0.85, 'room')
L((40.8, 7.2), 'bedroom', 5)
L((40.8, 1.0), 'living', 5)
L((41.5, -3.5), 'kitchen', 5)
L((39.95, -3.5), 'bathroom', 5)


def build():
    out = {
        'facade': FAC,
        'walls': [{'path': [list(to_glob(p)) for p in path], 'thickness': t} for path, t in walls],
        'labels': [{'at': list(to_glob(pt)), 'type': ty, **({'unit': u} if u is not None else {})} for pt, ty, u in labels],
        'doors': [{'at': list(to_glob(pt)), 'width': w, 'kind': k} for pt, w, k in doors],
    }
    return out

if __name__ == '__main__':
    json.dump(build(), open('/home/agent/work/layout.json', 'w'))
    print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
