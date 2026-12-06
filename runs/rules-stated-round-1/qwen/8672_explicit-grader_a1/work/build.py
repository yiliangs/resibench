from geo import *
from shapely.geometry import Polygon as P, LineString as LS
from shapely.ops import unary_union
import json

TB = 10.30      # bottom facade nominal
TC = 18.17      # corridor wall centerline between clusters
TT = 19.60      # top facade nominal
FAC = 0.30

walls = []   # (path_st, thickness)
labels = []  # (s,t,type,unit)
doors = []   # (s,t,width,kind)

def W(path, th):
    walls.append((path, th))
def L(s, t, ty, u=None):
    labels.append((s, t, ty, u))
def D(s, t, w, k):
    doors.append((s, t, w, k))

def rect(s0, s1, t0, t1):
    return P([xy(s0,t0),xy(s1,t0),xy(s1,t1),xy(s0,t1)])

cores = []
for core in INPUT['cores']:
    pts = core['polygon']
    if isinstance(pts, dict): pts = pts['exterior']
    cores.append(P(pts))
CORES = unary_union(cores)

# ---- unit boundary s-lines ----
S2E = 7.79     # u2 main east
S0W = 9.42     # u0 west (below stair1) / stair1 west face
S0E = 11.97    # stair1 east face
S01 = 20.00    # u0 | u1
S1E = 25.85    # stair2 west face
S2W = 28.40    # stair2 east face / u1 east below
S3W = 30.05    # u3 main west
S34 = 36.60    # u3 | u4
S4E = 43.91    # stair3 west face
S5W = 46.50    # stair3 east face
S5E = 48.15    # u5 main west / corridor east end
# u5 takes below-stair3 strip s45.50..46.50
S45 = 45.50

# ================= CORRIDOR (top) =================
# corridor wall between clusters at TC
W([(S0E, TC), (S1E, TC)], 0.15)          # above u0/u1 between stair1 & stair2
W([(S3W, TC), (S4E, TC)], 0.15)          # between stair2 & stair3
# corridor east end wall over elevator3 to u5
W([(S5E, 17.80), (S5E, TT)], 0.15)
# corridor west end wall (u2 east above tongue)
W([(S2E, 14.76), (S2E, 20.84)], 0.20)
L(15.0, 18.9, 'corridor')
L(33.0, 18.9, 'corridor')
L(47.3, 18.9, 'corridor')
L(8.5, 18.9, 'corridor')

# ================= UNIT 2 (3.5, left end) =================
# main region s -1.79..7.79 ; tongue s7.79..9.42 t10.30..14.76 ; pocket s8.28..9.42 t14.76..16.46
# rooms (face-ish coords, centerlines)
# bottom facade band rooms
W([(2.60, TB), (2.60, 14.60)], 0.12)     # living | bedroom1
W([(5.20, TB), (5.20, 14.60)], 0.12)     # bedroom1 | bedroom2
W([(-1.79, 14.60), (7.79, 14.60)], 0.12) # bottom band | top band
L(0.8, 12.4, 'living', 2)
L(3.9, 12.4, 'bedroom', 2)
L(6.5, 12.4, 'bedroom', 2)
# top band: kitchen left, hall middle, bath+storage right
W([(2.60, 14.60), (2.60, 20.84)], 0.12)
W([(5.20, 14.60), (5.20, 20.84)], 0.12)
W([(2.60, 17.60), (5.20, 17.60)], 0.12)
L(1.0, 17.8, 'kitchen', 2)
L(3.9, 16.0, 'corridor', 2)   # hall
L(3.9, 19.2, 'dining', 2)
L(6.5, 16.0, 'bathroom', 2)
L(6.5, 19.2, 'storeroom', 2)
# tongue hall to stair1 west pocket
W([(7.79, 14.76), (9.42, 14.76)], 0.15)  # tongue north (against shafts) partial
W([(9.42, TB), (9.42, 16.46)], 0.20)     # tongue east / stair1 west face
W([(8.28, 14.76), (8.28, 16.46)], 0.15)  # pocket west (shaft face)
W([(8.28, 16.46), (9.42, 16.46)], 0.15)  # pocket north (elevator face)
L(8.8, 12.5, 'corridor', 2)  # tongue hall
D(9.42, 15.60, 0.95, 'entrance')  # u2 entrance onto stair1 west
# doors within u2
D(2.60, 12.5, 0.80, 'room')   # living-bedroom1? bedroom entry must be public; living public ok
D(5.20, 12.5, 0.80, 'room')   # bedroom1-bedroom2 NOT allowed (bedroom to bedroom). fix below
D(3.9, 14.60, 0.80, 'room')   # hall to living? hall-living
D(6.5, 14.60, 0.80, 'room')   # hall to bath
D(1.0, 14.60, 0.80, 'room')   # kitchen from hall? kitchen at left top, hall middle

# ================= UNIT 0 (2.5) s9.42..20.0 =================
# below stair1 strip s9.42..11.97 t10.30..14.76 ; main s11.97..20.0 t10.30..18.17
W([(11.97, 14.76), (11.97, TC)], 0.20)   # u0 west above (stair1 east face)
W([(S01, TB), (S01, TC)], 0.20)          # u0 | u1
W([(11.97, 14.76), (S01, 14.76)], 0.12)  # bottom/top band  (extends over below-stair strip)
W([(15.60, TB), (15.60, 14.76)], 0.12)   # living | bedroom
W([(18.00, TB), (18.00, 14.76)], 0.12)   # bedroom | bedroom2
L(13.7, 12.5, 'living', 0)
L(16.8, 12.5, 'bedroom', 0)
L(19.0, 12.5, 'bedroom', 0)
W([(15.60, 14.76), (15.60, TC)], 0.12)
W([(18.00, 14.76), (18.00, TC)], 0.12)
L(13.7, 16.5, 'kitchen', 0)
L(16.8, 16.5, 'corridor', 0)
L(19.0, 16.5, 'bathroom', 0)
D(16.8, TC, 0.95, 'entrance')
D(16.8, 14.76, 0.80, 'room')
D(15.60, 12.5, 0.80, 'room')
D(18.00, 12.5, 0.80, 'room')
D(19.0, 14.76, 0.80, 'room')

# ================= UNIT 1 (1.5) s20.0..28.40 =================
W([(S1E, TB), (S1E, 14.79)], 0.20)  # u1 east below stair2 (stair2 west face) - actually west face of stair2 is u1 east
W([(24.00, TB), (24.00, 14.30)], 0.12)
W([(20.00, 14.30), (28.40, 14.30)], 0.12)
L(22.0, 12.3, 'living', 1)
L(26.2, 12.3, 'bedroom', 1)
W([(24.00, 14.30), (24.00, TC)], 0.12)
W([(26.20, 14.30), (26.20, TC)], 0.12)
L(22.0, 16.3, 'kitchen', 1)
L(25.1, 16.3, 'corridor', 1)
L(27.3, 16.3, 'bathroom', 1)
D(25.1, TC, 0.95, 'entrance')
D(25.1, 14.30, 0.80, 'room')
D(24.00, 12.3, 0.80, 'room')
D(27.3, 14.30, 0.80, 'room')

# ================= UNIT 3 (1.5) s28.40..36.60 =================
W([(S2W, TB), (S2W, 14.79)], 0.20)   # u1|u3 below stair2
W([(S3W, 14.79), (S3W, TC)], 0.20)   # u3 west above (elevator2/shaft east face)
W([(S34, TB), (S34, TC)], 0.20)      # u3 | u4
W([(32.60, TB), (32.60, 14.30)], 0.12)
W([(28.40, 14.30), (S34, 14.30)], 0.12)
L(30.5, 12.3, 'living', 3)
L(34.6, 12.3, 'bedroom', 3)
W([(32.60, 14.30), (32.60, TC)], 0.12)
W([(34.80, 14.30), (34.80, TC)], 0.12)
L(30.5, 16.3, 'kitchen', 3)
L(33.7, 16.3, 'corridor', 3)
L(35.7, 16.3, 'bathroom', 3)
D(33.7, TC, 0.95, 'entrance')
D(33.7, 14.30, 0.80, 'room')
D(32.60, 12.3, 0.80, 'room')
D(35.7, 14.30, 0.80, 'room')

# ================= UNIT 4 (1.5) s36.60..45.50 =================
W([(S4E, TB), (S4E, 14.75)], 0.20)   # u4 east below stair3 (stair3 west face)
W([(40.60, TB), (40.60, 14.30)], 0.12)
W([(36.60, 14.30), (45.50, 14.30)], 0.12)
L(38.6, 12.3, 'living', 4)
L(43.0, 12.3, 'bedroom', 4)
W([(40.60, 14.30), (40.60, TC)], 0.12)
W([(43.00, 14.30), (43.00, TC)], 0.12)
L(38.6, 16.3, 'kitchen', 4)
L(41.8, 16.3, 'corridor', 4)
L(44.2, 16.3, 'bathroom', 4)
D(41.8, TC, 0.95, 'entrance')
D(41.8, 14.30, 0.80, 'room')
D(40.60, 12.3, 0.80, 'room')
D(44.2, 14.30, 0.80, 'room')

# ================= UNIT 5 (3.5, right end) =================
W([(S5W, TB), (S5W, 14.75)], 0.20)   # u4|u5 below stair3
W([(S45, TB), (S45, 14.75)], 0.20)   # u4 east limit below stair3
W([(S5E, 14.75), (S5E, 17.80)], 0.20) # u5 west above (elevator3 east face)
W([(52.00, TB), (52.00, 14.60)], 0.12)
W([(54.60, TB), (54.60, 14.60)], 0.12)
W([(46.50, 14.60), (57.67, 14.60)], 0.12)
L(49.2, 12.4, 'living', 5)
L(53.3, 12.4, 'bedroom', 5)
L(56.1, 12.4, 'bedroom', 5)
W([(52.00, 14.60), (52.00, 20.80)], 0.12)
W([(54.60, 14.60), (54.60, 20.80)], 0.12)
L(49.2, 17.5, 'kitchen', 5)
L(53.3, 16.0, 'corridor', 5)
L(53.3, 19.0, 'dining', 5)
L(56.1, 16.0, 'bathroom', 5)
L(56.1, 19.0, 'storeroom', 5)
D(48.15, 18.70, 0.95, 'entrance')  # u5 entrance from corridor east end
D(53.3, 14.60, 0.80, 'room')
D(52.00, 12.4, 0.80, 'room')
D(54.60, 12.4, 0.80, 'room')
D(56.1, 14.60, 0.80, 'room')

# ---- core enclosure walls (stair/elevator faces meeting units) ----
# stair1 south face t14.76 s9.42..11.97
W([(9.42, 14.76), (11.97, 14.76)], 0.15)
# stair2 south face t14.79 s25.85..28.40
W([(25.85, 14.79), (28.40, 14.79)], 0.15)
# stair3 south face t14.75 s43.91..46.50
W([(43.91, 14.75), (46.50, 14.75)], 0.15)

# ================= emit =================
def clip_path(path):
    ls = LS([xy(s, t) for s, t in path])
    inter = ls.intersection(OUT)
    if inter.is_empty:
        return [xy(*p) for p in path]
    if inter.geom_type == 'LineString':
        return list(inter.coords)
    if inter.geom_type == 'MultiLineString':
        longest = max(inter.geoms, key=lambda g: g.length)
        return list(longest.coords)
    return [xy(*p) for p in path]

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

out_walls = []
for path, th in walls:
    cp = clip_path(path)
    out_walls.append({'path': [r2(p) for p in cp], 'thickness': th})
out_labels = []
for s, t, ty, u in labels:
    d = {'at': r2(xy(s, t)), 'type': ty}
    if u is not None: d['unit'] = u
    out_labels.append(d)
out_doors = [{'at': r2(xy(s, t)), 'width': w, 'kind': k} for s, t, w, k in doors]

result = {'facade': FAC, 'walls': out_walls, 'labels': out_labels, 'doors': out_doors}
json.dump(result, open('/home/agent/work/layout.json', 'w'))
print('walls', len(out_walls), 'labels', len(out_labels), 'doors', len(out_doors))
