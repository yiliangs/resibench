import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

ROT = json.load(open('rot.json'))
ANG = math.radians(ROT['angle_deg'])
CA, SA = math.cos(ANG), math.sin(ANG)
DATA = json.load(open('input.json'))
OUTLINE = Polygon(DATA['outline'])
CORES = [Polygon(c['poly']) for c in ROT['cores_rot']]  # rotated frame

FACADE = 0.30

def back(p):
    u, v = p
    return (CA*u - SA*v, SA*u + CA*v)

walls = []   # (path_rot, thickness)
labels = []  # (u, v, type, unit)
doors = []   # (u, v, width, kind)

def W(path, t):
    walls.append((path, t))

def L(u, v, typ, unit=None):
    labels.append((u, v, typ, unit))

def D(u, v, w, kind):
    doors.append((u, v, w, kind))

outline_rot = Polygon(ROT['outline_rot'])

def extend(p, d, inset=0.15):
    """extend from p along unit dir d until outline boundary, then back off inset"""
    p = np.array(p, float); d = np.array(d, float)
    far = p + 60*d
    ray = LineString([tuple(p), tuple(far)])
    inter = ray.intersection(outline_rot)
    if inter.is_empty:
        return tuple(p)
    # farthest point of intersection from p
    pts = []
    if inter.geom_type == 'LineString':
        pts = list(inter.coords)
    elif inter.geom_type == 'MultiLineString':
        for g in inter.geoms: pts += list(g.coords)
    elif inter.geom_type == 'Point':
        pts = [inter.coords[0]]
    elif inter.geom_type == 'MultiPoint':
        pts = [g.coords[0] for g in inter.geoms]
    elif inter.geom_type == 'GeometryCollection':
        for g in inter.geoms:
            if g.geom_type == 'LineString': pts += list(g.coords)
            elif g.geom_type == 'Point': pts += [g.coords[0]]
    best = max(pts, key=lambda q: (np.array(q)-p) @ d)
    q = np.array(best) - inset*d
    return (float(q[0]), float(q[1]))

# ---------------- key levels ----------------
VB = 10.93          # nominal interior bottom (rooms run to facade)
VC = 18.29          # corridor lower wall centreline (regions B,C)
VT = 18.23          # unit top face under corridor
HS = 0.16           # strip wall thickness
VS1 = 15.021        # strip3 top wall: upper face 2cm inside stair3
VS3 = 15.048        # strip2 top wall: upper face 2cm inside stair2
VS5 = 15.000        # strip1 top wall: upper face 2cm inside stair1
TW = 0.12           # internal partition
TD = 0.16           # demising / core wall

# core faces (rotated bboxes)
S3 = (9.311, 15.081, 11.852, 18.275)
S2 = (25.726, 15.108, 28.289, 18.274)
S1 = (43.802, 15.060, 46.377, 18.230)
E3 = (7.673, 16.776, 9.086, 18.189)
E2 = (28.523, 16.793, 29.930, 18.160)
E1 = (46.614, 16.748, 48.034, 18.113)

# ---------------- public corridor ----------------
# lower wall segments (open over staircases)
W([(7.683, 18.249), (9.311, 18.249)], TW)
W([(11.852, VC), (25.726, VC)], TW)
W([(28.289, 18.22), (29.930, 18.22)], TW)
W([(29.930, VC), (43.802, VC)], TW)
# corridor left end
W([(7.683, 18.20), (7.683, 19.75)], 0.20)
L(20.0, 19.0, 'corridor')

# ---------------- demising walls between units (full height) ----------------
for u in (11.932, 18.79, 25.606, 37.00, 43.722):
    W([extend((u, 12.0), (0, -1)), (u, VC)], TD)

# ---------------- unit / core walls ----------------
# cluster 3 (unit 1 side)
W([(7.593, VS1), (7.593, 18.249)], TD)                      # left of shafts+lift
W([(7.593, VS1), (11.932, VS1)], HS)                        # strip3 top
W([(9.1985, VS1), (9.1985, 18.249)], 0.28)                  # gap lift/stair
# cluster 2 (unit 3 side)
W([(25.606, VS3), (30.010, VS3)], HS)                       # strip2 top
W([extend((30.010, 12.0), (0, -1)), (30.010, VC)], TD)      # right of cluster2 + bedroom door wall
W([(28.406, VS3), (28.406, 18.22)], 0.28)                   # gap stair/lift
# cluster 1 (unit 5 side)
W([(43.722, VS5), extend((56.0, VS5), (1, 0))], HS)         # strip1 top + bed1/bed2
W([(48.114, VS5), (48.114, 19.75)], TD)                     # right of cluster1
W([(46.4955, VS5), (46.4955, 19.75)], 0.28)                 # gap stair/lift + corridor end
W([(46.4955, 18.193), (50.00, 18.193)], TD)                 # over lift1 (kitchen floor)

# ================= UNIT 1  (3.5 rooms, 97) left end =================
W([extend((-1.0, VS1), (-1, 0)), (11.932, VS1)], HS)        # H1 bottom band ceiling
W([extend((3.00, 12.0), (0, -1)), (3.00, 19.60)], TW)       # bed1/living, bed2/hall
W([(5.00, VS1), (5.00, 20.90)], TW)                         # hall / kitchen+bath
W([(5.00, 17.60), (7.60, 17.60)], TW)                      # kitchen / bath
W([extend((-1.0, 19.60), (-1, 0)), (5.00, 19.60)], 0.15)   # balcony / storeroom wall
W([(3.25, 19.60), (3.25, 22.00)], 0.20)                    # balcony right
L(7.5, 12.9, 'living', 1)
L(0.7, 12.9, 'bedroom', 1)
L(0.7, 17.3, 'bedroom', 1)
L(4.0, 17.3, 'corridor', 1)
L(6.3, 16.3, 'kitchen', 1)
L(6.3, 19.2, 'bathroom', 1)
L(4.1, 20.3, 'storeroom', 1)
L(0.8, 21.2, 'balcony', 1)
D(10.70, VS1, 1.00, 'entrance')
D(4.00, VS1, 0.85, 'room')       # living -> hall
D(3.00, 12.50, 0.85, 'room')       # living -> bed1
D(3.00, 17.00, 0.85, 'room')       # hall -> bed2
D(5.00, 16.30, 0.85, 'room')       # hall -> kitchen
D(5.00, 18.60, 0.85, 'room')       # hall -> bath
D(4.10, 19.60, 0.80, 'room')       # hall -> storeroom
D(1.00, 19.60, 0.90, 'room')       # bed2 -> balcony

# ================= UNIT 0 (1.5 rooms, 46) =================
W([(11.932, 15.39), (14.94, 15.39)], 0.0)                  # kitchen open to living
W([(14.94, 15.39), (18.79, 15.39)], TW)
W([(14.94, 15.39), (14.94, VC)], TW)
W([(17.04, 15.39), (17.04, VC)], TW)
L(15.3, 13.1, 'living', 0)
L(13.4, 16.8, 'kitchen', 0)
L(16.0, 16.8, 'corridor', 0)
L(17.9, 16.8, 'bathroom', 0)
D(16.00, VC, 1.00, 'entrance')
D(15.50, 15.39, 0.85, 'room')
D(17.04, 16.80, 0.85, 'room')

# ================= UNIT 2 (1.5 rooms, 46) =================
W([(18.79, 15.39), (22.60, 15.39)], TW)
W([(22.60, 15.39), (25.606, 15.39)], 0.0)
W([(20.55, 15.39), (20.55, VC)], TW)
W([(22.60, 15.39), (22.60, VC)], TW)
L(22.2, 13.1, 'living', 2)
L(24.1, 16.8, 'kitchen', 2)
L(21.6, 16.8, 'corridor', 2)
L(19.7, 16.8, 'bathroom', 2)
D(21.80, VC, 1.00, 'entrance')
D(21.50, 15.39, 0.85, 'room')
D(20.55, 16.80, 0.85, 'room')

# ================= UNIT 3 (2.5 rooms, 64) =================
W([(30.010, 15.39), (32.94, 15.39)], 0.0)
W([(32.94, 15.39), (37.00, 15.39)], TW)
W([(32.94, 15.39), (32.94, VC)], TW)
W([(35.10, 15.39), (35.10, VC)], TW)
L(33.5, 13.1, 'living', 3)
L(27.8, 12.9, 'bedroom', 3)
L(31.5, 16.8, 'kitchen', 3)
L(34.0, 16.8, 'corridor', 3)
L(36.0, 16.8, 'bathroom', 3)
D(34.05, VC, 1.00, 'entrance')
D(34.00, 15.39, 0.85, 'room')
D(35.10, 16.80, 0.85, 'room')
D(30.010, 12.50, 0.85, 'room')     # living -> bedroom (strip2)

# ================= UNIT 4 (1.5 rooms, 46) =================
W([(37.00, 15.39), (39.90, 15.39)], 0.0)
W([(39.90, 15.39), (43.722, 15.39)], TW)
W([(39.90, 15.39), (39.90, VC)], TW)
W([(41.90, 15.39), (41.90, VC)], TW)
L(40.3, 13.1, 'living', 4)
L(38.4, 16.8, 'kitchen', 4)
L(40.9, 16.8, 'corridor', 4)
L(42.8, 16.8, 'bathroom', 4)
D(40.90, VC, 1.00, 'entrance')
D(40.90, 15.39, 0.85, 'room')
D(41.90, 16.80, 0.85, 'room')

# ================= UNIT 5 (3.5 rooms, 97) right end =================
W([extend((52.00, 12.0), (0, -1)), (52.00, 19.60)], TW)                    # bed1/living, bed2/hall
W([(50.00, VS5), (50.00, 20.90)], TW)                    # hall / kitchen+bath
W([(50.00, 19.60), extend((56.0, 19.60), (1, 0))], 0.15)   # storeroom + balcony wall
W([(52.00, 19.60), (52.00, 21.85)], 0.20)                  # balcony left
L(47.9, 12.9, 'living', 5)
L(54.6, 12.9, 'bedroom', 5)
L(54.6, 17.3, 'bedroom', 5)
L(51.0, 17.3, 'corridor', 5)
L(48.3, 19.5, 'kitchen', 5)
L(49.0, 16.5, 'bathroom', 5)
L(51.0, 20.3, 'storeroom', 5)
L(54.8, 21.2, 'balcony', 5)
D(45.00, VS5, 1.00, 'entrance')
D(51.00, VS5, 0.85, 'room')         # living -> hall  (wall v=14.98)
D(52.00, 12.50, 0.85, 'room')      # living -> bed1
D(52.00, 17.00, 0.85, 'room')      # hall -> bed2
D(50.00, 19.00, 0.85, 'room')      # hall -> kitchen
D(50.00, 16.50, 0.85, 'room')      # hall -> bath
D(51.00, 19.60, 0.80, 'room')      # hall -> storeroom
D(54.50, 19.60, 0.90, 'room')      # bed2 -> balcony

# ---------------- emit ----------------
def r2(x): return round(x + 0.0, 2)
out = {'facade': FACADE, 'walls': [], 'labels': [], 'doors': []}
for path, t in walls:
    out['walls'].append({'path': [[r2(x), r2(y)] for x, y in (back(p) for p in path)],
                         'thickness': r2(t)})
for u, v, typ, unit in labels:
    x, y = back((u, v))
    d = {'at': [r2(x), r2(y)], 'type': typ}
    if unit is not None: d['unit'] = unit
    out['labels'].append(d)
for u, v, w, kind in doors:
    x, y = back((u, v))
    out['doors'].append({'at': [r2(x), r2(y)], 'width': r2(w), 'kind': kind})
json.dump(out, open('layout.json', 'w'), indent=1)
print('walls', len(out['walls']), 'labels', len(out['labels']), 'doors', len(out['doors']))
