import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import INPUT, outline, to_frame, to_world

FAC = 0.22
DEM = 0.12; INT = 0.10; COR = 0.10; CORE = 0.10
walls_f = []; labels_f = []; doors_f = []
def wall(pts, th): walls_f.append((pts, th))
def label(s, t, typ, u=None): labels_f.append((s, t, typ, u))
def door(s, t, w, kind): doors_f.append((s, t, w, kind))
def V(s, t0, t1, th=DEM): wall([(s, t0), (s, t1)], th)
def H(t, s0, s1, th=DEM): wall([(s0, t), (s1, t)], th)

# ---- corridor ----
CS_S, CS_N = 5.45, 6.76
WS_S, WS_N = 4.95, 6.49
wall([(-19.2, WS_S), (-6.7, WS_S), (-6.7, CS_S), (46.6, CS_S)], COR)
wall([(-19.2, WS_N), (-6.7, WS_N), (-6.7, CS_N),
      (3.5, CS_N), (3.5, 8.36), (8.21, 8.36), (8.21, CS_N),
      (19.58, CS_N), (19.58, 8.36), (24.42, 8.36), (24.42, CS_N),
      (35.87, CS_N), (35.87, 8.31), (40.82, 8.31), (40.82, CS_N),
      (46.6, CS_N)], COR)
V(46.6, CS_S, CS_N, COR)
H(8.27, -19.2, -14.6, COR)      # wing west-of-stair south boundary / hall north
label(20.0, 6.1, 'corridor'); label(-9.0, 7.3, 'corridor'); label(-16.0, 5.7, 'corridor')
label(-16.0, 7.4, 'corridor')    # wing hall west
label(4.3, 7.5, 'corridor'); label(20.5, 7.5, 'corridor'); label(36.8, 7.5, 'corridor')

# ---- core rings ----
for c in INPUT['cores']:
    ring = Polygon(c['polygon']).buffer(CORE/2, join_style=2)
    wall([to_frame(p) for p in ring.exterior.coords], CORE)

SN = CS_S - COR/2   # 5.40 south unit north face
NN = CS_N + COR/2   # 6.81 north unit south face
WN = WS_S - COR/2   # 4.90 wing south north face

# ================= SOUTH ROW =================
sb = [-6.66, 4.0, 14.6, 25.2, 35.8, 46.6]
for s in sb: V(s, -1.5, CS_S)          # all demising verticals
def south_unit(u, s0, s1, bw=3.3, sw=2.3):
    V(s0+bw, -2.0, CS_S, INT)
    V(s1-sw, -2.0, CS_S, INT)
    H(3.0, s1-sw, s1+0.06, INT)
    label(s0+bw/2, 2.7, 'bedroom', u)
    label((s0+bw+s1-sw)/2, 2.7, 'living', u)
    label(s1-sw/2, 2.6, 'kitchen', u)
    label(s1-sw/2, 4.2, 'bathroom', u)
    door(s0+bw+1.2, CS_S, 0.95, 'entrance')
    door(s0+bw, 2.7, 0.85, 'room')
    door(s1-sw, 2.6, 0.85, 'room')
    door(s1-sw/2, 3.0, 0.8, 'room')
for i, u in enumerate([0,1,2,3,4]):
    south_unit(u, sb[i], sb[i+1])

# ================= NORTH ROW =================
# demising verticals full height
for s in [8.21, 19.58, 24.42, 32.6, 35.87, 40.82]: V(s, CS_N, 14.2)
def north_unit(u, s0, s1, bw=3.4, sw=2.4):
    V(s0+bw, CS_N, 14.2, INT)
    V(s1-sw, CS_N, 14.2, INT)
    H(10.0, s1-sw, s1+0.06, INT)
    label(s0+bw/2, 10.0, 'bedroom', u)
    label((s0+bw+s1-sw)/2, 10.0, 'living', u)
    label(s1-sw/2, 8.3, 'kitchen', u)
    label(s1-sw/2, 11.7, 'bathroom', u)
    door(s0+bw+1.2, CS_N, 0.95, 'entrance')
    door(s0+bw, 10.0, 0.85, 'room')
    door(s1-sw, 8.3, 0.85, 'room')
    door(s1-sw/2, 10.0, 0.8, 'room')
def studio(u, s0, s1, sw=1.9):
    V(s1-sw, CS_N, 14.2, INT)
    H(10.2, s1-sw, s1+0.06, INT)
    label((s0+s1-sw)/2, 10.0, 'living', u)
    label(s1-sw/2, 8.4, 'kitchen', u)
    label(s1-sw/2, 11.8, 'bathroom', u)
    door((s0+s1-sw)/2, CS_N, 0.95, 'entrance')
    door(s1-sw, 8.4, 0.8, 'room')
    door(s1-sw/2, 10.2, 0.8, 'room')
# gapA unit5 (3.5-room: two bedrooms + living + kitchen)
V(10.71, CS_N, 12.3, INT)
V(13.21, CS_N, 12.3, INT)
V(17.21, CS_N, 12.3, INT)
H(10.0, 17.21, 19.58+0.06, INT)
H(12.3, 8.21, 19.58, INT)          # loggia to north facade
label(9.46, 9.5, 'bedroom', 5)
label(11.96, 9.5, 'bedroom', 5)
label(15.21, 9.5, 'living', 5)
label(18.4, 8.3, 'kitchen', 5)
label(18.4, 11.0, 'bathroom', 5)
label(9.5, 12.95, 'balcony', 5)
label(12.0, 12.95, 'balcony', 5)
label(15.2, 12.95, 'balcony', 5)
label(18.4, 12.95, 'balcony', 5)
door(15.21, CS_N, 0.95, 'entrance')
door(10.71, 9.5, 0.85, 'room')
door(13.21, 9.5, 0.85, 'room')
door(17.21, 8.3, 0.85, 'room')
door(18.4, 10.0, 0.8, 'room')
door(15.2, 12.3, 0.9, 'room')
north_unit(6, 24.42, 32.6, bw=3.6, sw=2.5)
studio(9, 32.6, 35.87)
# east zone unit8 (1.5-room): living + kitchen + bath
V(43.2, CS_N, 14.2, INT)
H(10.0, 40.82, 43.2+0.06, INT)
label(44.9, 10.0, 'living', 8)
label(42.0, 8.3, 'kitchen', 8)
label(42.0, 11.7, 'bathroom', 8)
door(44.0, CS_N, 0.95, 'entrance')
door(43.2, 8.3, 0.85, 'room')
door(42.0, 10.0, 0.8, 'room')

# stair pockets -> storerooms for adjacent units (enclose explicitly)
for s in [3.5, 4.59, 7.38]: V(s, 9.98, 13.6, INT)
H(9.98, 3.5, 4.59, INT); H(9.98, 7.38, 8.21, INT)
for s in [20.69, 23.44]: V(s, 9.97, 13.6, INT)
H(9.97, 19.58, 20.69, INT); H(9.97, 23.44, 24.42, INT)
for s in [36.96, 39.77]: V(s, 9.9, 13.6, INT)
H(9.9, 35.87, 36.96, INT); H(9.9, 39.77, 40.82, INT)
label(3.1, 12.5, 'storeroom', 14)
label(7.8, 11.5, 'storeroom', 5)
label(4.0, 11.5, 'storeroom', 14)
# stair2 west pocket s19.58-20.69 -> unit5 ; east pocket s23.44-24.42 -> unit6
label(20.1, 11.5, 'storeroom', 5)
label(23.9, 11.5, 'storeroom', 6)
# stair3 west pocket s35.87-36.96 -> unit9 ; east pocket s39.77-40.82 -> unit7
label(36.4, 11.5, 'storeroom', 9)
label(40.3, 11.5, 'storeroom', 7)

# ================= WEST SHALLOW + CONNECTING : unit13 + unit14 =================
for s in [-6.66, -1.2, 2.71]: V(s, CS_N, 11.6)
V(-8.53, CS_N, 8.22, COR)
label(-7.6, 7.4, 'corridor')
def shallow_unit(u, s0, s1, sw=2.0):
    V(s1-sw, CS_N, 11.6, INT)
    H(9.0, s1-sw, s1+0.06, INT)
    label((s0+s1-sw)/2, 9.0, 'living', u)
    label(s1-sw/2, 7.9, 'kitchen', u)
    label(s1-sw/2, 10.2, 'bathroom', u)
    door((s0+s1-sw)/2, CS_N, 0.95, 'entrance')
    door(s1-sw, 7.9, 0.8, 'room')
    door(s1-sw/2, 9.0, 0.8, 'room')
shallow_unit(13, -6.66, -1.2)
shallow_unit(14, -1.2, 2.71)

# ================= WING SOUTH unit8 =================
V(-6.66, -1.5, WS_S)   # already drawn via sb? sb starts -6.66 to CS_S; ensure wing part
def wing_south():
    u=7; s0=-19.07; s1=-6.66
    V(s0+3.6, -2.0, WS_S, INT)
    V(s1-2.6, -2.0, WS_S, INT)
    H(2.6, s1-2.6, s1+0.06, INT)
    label(s0+1.8, 2.3, 'bedroom', u)
    label((s0+3.6+s1-2.6)/2, 2.3, 'living', u)
    label(s1-1.3, 1.3, 'kitchen', u)
    label(s1-1.3, 3.7, 'bathroom', u)
    door(s0+3.6+1.2, WS_S, 0.95, 'entrance')
    door(s0+3.6, 2.3, 0.85, 'room')
    door(s1-2.6, 1.3, 0.85, 'room')
    door(s1-1.3, 2.6, 0.8, 'room')
wing_south()

# ================= WING WEST-OF-STAIR unit10 + unit11 =================
# public corridor strip along stair side s -14.6..-13.4
V(-14.6, 8.27, 18.3, COR)
V(-13.4, 8.27, 18.3, COR)
label(-14.0, 12.0, 'corridor')
H(13.3, -19.2, -14.6)
def wingw_unit(u, t0, t1):
    s0=-19.07; s1=-14.6
    V(s0+2.0, t0-0.06, t1+0.06, INT)
    V(s1-1.7, t0-0.06, t1+0.06, INT)
    H((t0+t1)/2, s1-1.7, s1+0.06, INT)
    label(s0+1.0, (t0+t1)/2, 'living', u)
    label((s0+2.0+s1-1.7)/2, (t0+t1)/2, 'living', u)
    label(s1-0.85, t0+1.1, 'kitchen', u)
    label(s1-0.85, t1-1.1, 'bathroom', u)
    door(s1, t0+1.1, 0.95, 'entrance')
    door(s1-1.7, t0+1.1, 0.8, 'room')
    door(s1-0.85, (t0+t1)/2, 0.8, 'room')
wingw_unit(10, 8.27, 13.25)
wingw_unit(11, 13.35, 18.25)

# ================= WING NORTH-OF-STAIR unit12 =================
V(-8.83, 10.82, 14.46)
def wingn():
    u=12
    V(-13.36+2.3, 10.82, 18.3, INT)
    V(-10.63, 10.82, 18.3, INT)
    H(14.4, -10.63, -9.62+0.06, INT)
    label(-13.36+1.15, 14.4, 'living', u)
    label((-13.36+2.3-10.63)/2, 14.4, 'living', u)
    label(-9.7, 12.6, 'kitchen', u)
    label(-10.1, 16.2, 'bathroom', u)
    door(-13.36+1.15, 10.82, 0.95, 'entrance')
    door(-10.63, 12.6, 0.8, 'room')
    door(-10.1, 14.4, 0.8, 'room')
wingn()

# ---- output ----
def r2(p): return [round(p[0],2), round(p[1],2)]
ow = []
for pts, th in walls_f:
    wp = [r2(to_world(p)) for p in pts]
    dd = [wp[0]]
    for p in wp[1:]:
        if p != dd[-1]: dd.append(p)
    if len(dd) >= 2: ow.append({"path": dd, "thickness": th})
ol = []
for s,t,typ,u in labels_f:
    e = {"at": r2(to_world((s,t))), "type": typ}
    if u is not None: e["unit"] = u
    ol.append(e)
od = [{"at": r2(to_world((s,t))), "width": w, "kind": k} for s,t,w,k in doors_f]
json.dump({"facade": FAC, "walls": ow, "labels": ol, "doors": od}, open('/home/agent/work/layout.json','w'))
print('walls', len(ow), 'labels', len(ol), 'doors', len(od))
