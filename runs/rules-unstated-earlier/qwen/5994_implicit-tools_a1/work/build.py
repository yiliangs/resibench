import math, json
import geom
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import render

A1, A2 = 26.4, 21.4
def inv(p, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [round(p[0]*c - p[1]*s, 2), round(p[0]*s + p[1]*c, 2)]

class B:
    def __init__(self):
        self.walls = []; self.labels = []; self.doors = []
    def wall(self, pts, t, deg):
        self.walls.append({'path': [inv(p, deg) for p in pts], 'thickness': t})
    def label(self, p, typ, deg, unit=None):
        d = {'at': inv(p, deg), 'type': typ}
        if unit is not None: d['unit'] = unit
        self.labels.append(d)
    def door(self, p, w, kind, deg):
        self.doors.append({'at': inv(p, deg), 'width': w, 'kind': kind})

b = B()
F = 0.30; TW = 0.20; TI = 0.12; T0 = 0.0
def cutv1(u): return 12.94 - 0.0323*(u - 15.36)
def cutv2(u): return 14.23 + 0.0548*(u - 14.17)

# ================= LOWER WING (frame 1) =================
c0, c1 = 1.80, 3.80
s02 = 28.00
n1 = 1.71
cutW = (8.00, 18.42); cutE = (27.45, 27.30)
b.wall([cutW, cutE], TW, 0)

# corridor A (full width to west facade); south wall steps to notch bottom over unit2
b.wall([(15.80, c0), (s02, c0), (s02, n1), (30.14, n1)], TW, A1)
b.wall([(15.80, c1), (28.17, c1)], TW, A1)          # north wall (to elev west face)
b.wall([(28.17, c1), (28.17, 3.89)], TW, A1)        # jog to elev south-west corner
# core A demising (unit1 side)
b.wall([(28.17, 3.89), (28.17, 5.47)], TW, A1)      # elev west face
b.wall([(28.17, 5.47), (30.14, 5.47)], TW, A1)      # elev north face + sliver top
b.wall([(30.14, 5.47), (30.14, 6.11)], TW, A1)      # stair west face (upper)
b.wall([(30.14, 6.11), (37.08, 6.11)], TW, A1)      # stair north face
# unit0/2 split
b.wall([(s02, -7.90), (s02, c0)], TW, A1)
# notch demising (unit2 north boundary is the stepped corridor south wall)
b.wall([(30.14, 1.71), (31.68, 1.71)], TW, A1)      # notch south
b.wall([(31.68, 1.71), (31.68, 3.24)], TW, A1)      # notch east
b.wall([(31.68, 3.24), (37.08, 3.24)], TW, A1)      # stair south
b.wall([(31.68, n1), (37.26, n1)], TW, A1)          # niche south wall (storeroom)
# balcony (bump)
b.wall([(37.26, -4.83), (37.26, 3.25)], TW, A1)
# unit1 NE pocket (unused)
pu, pv = 30.14, 9.40
b.wall([(pu, pv), (37.30, pv)], TW, A1)

# ---- unit 0 (SW, 3.5-room) ----
h0a, h0b = 23.60, 26.00
vrow = -3.60
b.wall([(15.80, vrow), (s02, vrow)], TI, A1)
b.wall([(h0a, vrow), (h0a, c0)], TI, A1)
b.wall([(h0b, vrow), (h0b, c0)], TI, A1)
b.wall([(21.20, -7.90), (21.20, vrow)], TI, A1)
b.wall([(26.00, -7.90), (26.00, vrow)], TI, A1)
b.label((19.5, -0.8), 'living', A1, 0)
b.label((24.8, -0.8), 'corridor', A1, 0)
b.label((26.9, -0.8), 'kitchen', A1, 0)
b.label((18.4, -5.6), 'bedroom', A1, 0)
b.label((23.5, -5.6), 'bedroom', A1, 0)
b.label((26.9, -5.6), 'bathroom', A1, 0)
b.door((24.8, c0), 0.95, 'entrance', A1)
b.door((h0a, -0.8), 0.85, 'room', A1)
b.door((h0b, -0.8), 0.85, 'room', A1)
b.door((18.4, vrow), 0.85, 'room', A1)
b.door((23.5, vrow), 0.85, 'room', A1)
b.door((26.9, vrow), 0.80, 'room', A1)

# ---- unit 2 (SE, 2.5-room) ----
u2k = 33.68
v2a, v2b = -0.50, -4.00
b.wall([(s02, v2a), (u2k, v2a)], TI, A1)        # hall | living (west)
b.wall([(u2k, v2a), (37.26, v2a)], TI, A1)      # living-east | kitchen
b.wall([(u2k, -7.00), (u2k, v2b)], TI, A1)      # bath | living-east (south)
b.wall([(u2k, v2b), (u2k, v2a)], T0, A1)        # living-west | living-east (open)
b.wall([(u2k, v2a), (u2k, n1)], T0, A1)         # hall | kitchen (open)
b.wall([(s02, v2b), (u2k, v2b)], TI, A1)        # living | bed/bath
b.wall([(31.60, -7.00), (31.60, v2b)], TI, A1)  # bed | bath
b.label((30.5, 0.6), 'corridor', A1, 2)
b.label((35.5, 0.6), 'kitchen', A1, 2)
b.label((31.0, -2.2), 'living', A1, 2)
b.label((35.5, -2.2), 'dining', A1, 2)
b.label((29.5, -5.5), 'bedroom', A1, 2)
b.label((32.6, -5.5), 'bathroom', A1, 2)
b.label((34.5, 2.5), 'storeroom', A1, 2)
b.door((29.0, n1), 0.95, 'entrance', A1)
b.door((30.0, v2a), 0.85, 'room', A1)   # hall->living
b.door((35.0, v2a), 0.85, 'room', A1)   # living-east->kitchen
b.door((29.5, v2b), 0.85, 'room', A1)   # living->bed
b.door((32.6, v2b), 0.80, 'room', A1)   # living->bath
b.door((35.0, n1), 0.80, 'room', A1)    # kitchen->niche
b.door((37.26, 0.6), 0.90, 'room', A1)  # kitchen->balcony
b.label((38.3, -0.5), 'balcony', A1, 2)

# ---- unit 1 (N, 5.5-room) ----
v1s = 8.00; vk = 5.80
b.wall([(15.80, v1s), (30.14, v1s)], TI, A1)     # bed row south
b.wall([(22.00, c1), (22.00, v1s)], TI, A1)      # living | spine
b.wall([(24.00, c1), (24.00, vk)], T0, A1)       # spine | kitchen (open)
b.wall([(24.00, vk), (24.00, v1s)], TI, A1)      # spine | bath
b.wall([(24.00, vk), (28.17, vk)], TI, A1)       # kitchen north
b.wall([(28.17, c1), (28.17, vk)], TI, A1)       # kitchen east (seal around elevator)
b.wall([(26.50, vk), (26.50, v1s)], TI, A1)      # bath | hall branch
b.wall([(19.00, v1s), (19.00, cutv1(19.0)+0.05)], TI, A1)
b.wall([(22.50, v1s), (22.50, cutv1(22.5)+0.05)], TI, A1)
b.wall([(26.50, v1s), (26.50, cutv1(26.5)+0.05)], TI, A1)
b.wall([(30.14, 6.11), (30.14, cutv1(30.14)+0.05)], TI, A1)  # bed4/dining/pocket west
b.label((18.5, 5.8), 'living', A1, 1)
b.label((23.0, 5.5), 'corridor', A1, 1)
b.label((26.0, 4.6), 'kitchen', A1, 1)
b.label((25.2, 6.9), 'bathroom', A1, 1)
b.label((28.3, 6.9), 'corridor', A1, 1)
b.label((17.3, 10.3), 'bedroom', A1, 1)
b.label((20.7, 10.3), 'bedroom', A1, 1)
b.label((24.5, 10.3), 'bedroom', A1, 1)
b.label((28.3, 10.3), 'bedroom', A1, 1)
b.label((33.5, 7.8), 'dining', A1, 1)
b.door((23.0, c1), 0.95, 'entrance', A1)
b.door((22.00, 5.5), 0.85, 'room', A1)  # living-spine
b.door((24.00, 6.9), 0.80, 'room', A1)  # spine-bath
b.door((27.30, vk), 0.85, 'room', A1)   # kitchen-hall branch
b.door((21.0, v1s), 0.85, 'room', A1)   # spine-bed2
b.door((23.0, v1s), 0.85, 'room', A1)   # spine-bed3
b.door((28.0, v1s), 0.85, 'room', A1)   # hall branch-bed4
b.door((30.14, 7.0), 0.85, 'room', A1)  # hall branch-dining
b.door((17.0, v1s), 0.85, 'room', A1)   # living-bed1

b.label((22.0, 2.8), 'corridor', A1)

# ================= UPPER WING (frame 2) =================
# core B: stair u27.39-34.38 v21.49-24.35 + protrusion u27.4-28.93 v24.35-25.91 ; elev u25.39-27.12 v22.11-23.7
cb0, cb1 = 23.90, 25.90
s34 = 22.80
# corridor B (north of elevator), full width to west facade
b.wall([(13.90, cb1), (27.40, cb1)], TW, A2)                 # north wall (unit3/4 above)
b.wall([(27.40, 24.35), (27.40, 25.91)], TW, A2)            # protrusion west face (seal corridor)
b.wall([(13.90, cb0), (25.39, cb0), (25.39, 23.70), (27.12, 23.70), (27.12, cb0), (27.39, cb0)], TW, A2)  # south wall stepped
# core B demising for unit5 (south side)
b.wall([(25.39, 22.11), (27.12, 22.11)], TW, A2)            # elev south face
b.wall([(25.39, 22.11), (25.39, 23.70)], TW, A2)            # elev west face
b.wall([(27.12, 22.11), (27.12, 23.70)], TW, A2)            # elev east face (sliver)
b.wall([(27.39, 21.49), (27.39, 23.90)], TW, A2)            # stair west face (lower)
b.wall([(27.39, 21.49), (34.38, 21.49)], TW, A2)            # stair south face
# core B demising for unit3/4 (north side)
b.wall([(27.40, 25.91), (28.93, 25.91)], TW, A2)            # protrusion north face
b.wall([(28.93, 24.35), (28.93, 25.91)], TW, A2)            # protrusion east face
b.wall([(28.93, 24.35), (34.38, 24.35)], TW, A2)            # stair north face (east of protrusion)
# unit3/4 split
b.wall([(s34, cb1), (s34, 34.40)], TW, A2)
# unit5 south-east pocket (unused, whole block south of stair)
p5u, p5v = 27.00, 19.50
b.wall([(p5u, cutv2(p5u)), (p5u, p5v)], TW, A2)     # pocket west
b.wall([(p5u, p5v), (34.60, p5v)], TW, A2)          # pocket north
# unit4 north-east pocket (unused)
p4u, p4v = 30.50, 32.00
b.wall([(p4u, p4v), (34.60, p4v)], TW, A2)
b.wall([(p4u, p4v), (p4u, 34.40)], TW, A2)

# ---- unit 5 (south, 4.5-room) ----
v5a, v5b = 18.00, 19.50
b.wall([(13.90, v5a), (27.39, v5a)], TI, A2)        # north rooms | south bed row
b.wall([(22.00, v5a), (22.00, cb0)], TI, A2)        # living | hall
b.wall([(24.00, v5a), (24.00, cb0)], T0, A2)        # hall | kitchen (open)
b.wall([(24.00, v5b), (27.39, v5b)], TI, A2)        # kitchen | bath
b.wall([(24.00, v5a), (24.00, v5b)], TI, A2)        # hall | bath
b.wall([(27.39, v5b), (27.39, 21.49)], T0, A2)      # kitchen | dining (open)
b.wall([(18.00, cutv2(18.0)), (18.00, v5a)], TI, A2)  # bed1 | bed2
b.wall([(22.00, cutv2(22.0)), (22.00, v5a)], TI, A2)  # bed2 | bed3
b.label((17.5, 20.8), 'living', A2, 5)
b.label((23.0, 20.8), 'corridor', A2, 5)
b.label((25.7, 21.5), 'kitchen', A2, 5)
b.label((25.7, 18.7), 'bathroom', A2, 5)
b.label((15.8, 16.0), 'bedroom', A2, 5)
b.label((20.0, 16.0), 'bedroom', A2, 5)
b.label((24.5, 16.5), 'bedroom', A2, 5)
b.label((30.5, 20.5), 'dining', A2, 5)
b.door((23.0, cb0), 0.95, 'entrance', A2)
b.door((22.00, 20.8), 0.85, 'room', A2)   # living-hall
b.door((24.00, 18.7), 0.80, 'room', A2)   # hall-bath
b.door((17.0, v5a), 0.85, 'room', A2)     # living-bed1
b.door((20.0, v5a), 0.85, 'room', A2)     # hall-bed2
b.door((23.0, v5a), 0.85, 'room', A2)     # hall-bed3
b.label((20.0, 24.9), 'corridor', A2)     # public corridor B

# ---- unit 3 (NW, 2.5-room) ----
v3a = 30.00
b.wall([(13.90, v3a), (s34, v3a)], TI, A2)          # south rooms | north bed/bath
b.wall([(18.50, cb1), (18.50, v3a)], TI, A2)        # living | kitchen
b.wall([(18.50, v3a), (18.50, 35.20)], TI, A2)      # bedroom | storeroom
b.wall([(20.50, v3a), (20.50, 34.40)], TI, A2)      # storeroom | bath
b.label((16.0, 27.8), 'living', A2, 3)
b.label((20.5, 27.8), 'kitchen', A2, 3)
b.label((16.0, 32.5), 'bedroom', A2, 3)
b.label((19.5, 32.5), 'storeroom', A2, 3)
b.label((21.6, 32.5), 'bathroom', A2, 3)
b.door((18.0, cb1), 0.95, 'entrance', A2)
b.door((18.50, 27.8), 0.85, 'room', A2)   # living-kitchen
b.door((16.0, v3a), 0.85, 'room', A2)     # living-bed
b.door((19.5, v3a), 0.80, 'room', A2)     # kitchen-storeroom
b.door((21.6, v3a), 0.80, 'room', A2)     # kitchen-bath

# ---- unit 4 (NE, 3.5-room) ----
v4a = 30.00
b.wall([(s34, v4a), (34.60, v4a)], TI, A2)          # south rooms | north row
b.wall([(25.00, cb1), (25.00, v4a)], TI, A2)        # hall | living
b.wall([(30.50, 24.35), (30.50, v4a)], T0, A2)      # living | kitchen (open, thru strip)
b.wall([(27.00, v4a), (27.00, 34.40)], TI, A2)      # bed1 | bed2
b.wall([(30.50, v4a), (30.50, 34.40)], TI, A2)      # bed2 | bath/pocket
b.label((23.8, 27.8), 'corridor', A2, 4)
b.label((27.5, 27.8), 'living', A2, 4)
b.label((32.5, 27.8), 'kitchen', A2, 4)
b.label((24.8, 32.0), 'bedroom', A2, 4)
b.label((28.7, 32.0), 'bedroom', A2, 4)
b.label((32.5, 31.0), 'bathroom', A2, 4)
b.door((24.0, cb1), 0.95, 'entrance', A2)
b.door((25.00, 27.8), 0.85, 'room', A2)   # hall-living
b.door((24.0, v4a), 0.85, 'room', A2)     # hall-bed1
b.door((28.0, v4a), 0.85, 'room', A2)     # living-bed2
b.door((32.5, v4a), 0.80, 'room', A2)     # kitchen-bath

layout = {'facade': F, 'walls': b.walls, 'labels': b.labels, 'doors': b.doors}
json.dump(layout, open('/home/agent/work/layout.json', 'w'))
geom.report(layout)
render.render(layout, '/home/agent/work/full.png')
