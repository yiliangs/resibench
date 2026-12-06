import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]

U = np.array([0.823, -0.568]); V = np.array([0.568, 0.823])
def st(p):
    p = np.array(p); return (float(p@U), float(p@V))
def xy(s, t):
    p = s*U + t*V; return [round(float(p[0]), 2), round(float(p[1]), 2)]

WALLS = []
def _spans(line, lo, hi, axis):
    inter = line.intersection(OUT)
    gs = inter.geoms if hasattr(inter, 'geoms') else [inter]
    out = []
    for g in gs:
        if g.geom_type != 'LineString' or g.length < 0.05:
            continue
        a, b = st(g.coords[0]), st(g.coords[-1])
        u0, u1 = sorted((a[axis], b[axis]))
        out.append((max(u0, lo), min(u1, hi)))
    return out

def ws(s, t0, t1, th, e0=0.0, e1=0.0):
    line = LineString([xy(s, t0-e0), xy(s, t1+e1)])
    for a, b in _spans(line, t0-e0, t1+e1, 1):
        WALLS.append(([(s, a), (s, b)], th))
def wt(t, s0, s1, th, e0=0.0, e1=0.0):
    line = LineString([xy(s0-e0, t), xy(s1+e1, t)])
    for a, b in _spans(line, s0-e0, s1+e1, 0):
        WALLS.append(([(a, t), (b, t)], th))

FAC = 0.30
DEM = 0.20
PAR = 0.10
COR = 0.15

sU0 = -10.4
sU1 = -2.0
sU2 = 4.4
sU2n = 5.65
sD  = 9.66
tSP = 24.5
tSPn = 26.0
tU0 = 31.18

# demising / corridor / core walls
ws(sU0, 25.0, 37.6, DEM, 0, 1)
ws(sU1, 15.2, tSP, DEM, 1, 0)
ws(sU2, 15.2, tSP, DEM, 1, 0)
ws(sU2n, tSP, 29.9, DEM, 0, 1)
ws(sD, 14.0, 29.4, DEM, 1, 1)
ws(15.74, 14.0, 29.4, DEM, 1, 1)
ws(13.4, 22.72, 29.4, DEM, 0, 1)
ws(1.0, tSP, tSPn, COR)
ws(1.0, tSPn, 29.9, DEM, 0, 1)
wt(tSP, sU2, sU2n, DEM)
wt(tSP, -10.6, 1.0, COR)
wt(tSPn, -3.63, 1.0, COR)
wt(19.7, 10.86, 14.09, DEM)
wt(22.72, 10.86, 13.4, DEM)
wt(25.68, 13.4, 15.74, DEM)
wt(21.4, 13.4, 15.74, DEM)
ws(10.86, 14.0, 22.72, DEM, 1, 0)
ws(14.09, 19.7, 21.4, DEM)
ws(14.2, 19.8, 21.26, DEM)
ws(15.63, 19.8, 21.26, DEM)
wt(19.8, 14.2, 15.63, DEM)
wt(21.26, 14.2, 15.63, DEM)
ws(-6.64, 26.0, 37.2, DEM, 0, 1)
wt(27.92, -6.64, -4.90, DEM)
ws(-4.94, 26.05, 27.92, DEM)
wt(26.05, -4.94, -3.63, DEM)
ws(-3.63, 26.05, 32.76, DEM)
ws(-4.90, 27.92, 32.76, DEM)
wt(31.26, -6.64, -5.02, DEM)
ws(-6.51, 31.26, 32.64, DEM)
ws(-6.51, 32.64, 33.0, DEM)
wt(32.64, -6.64, -5.02, DEM)
ws(-5.02, 31.26, 32.76, DEM)
wt(32.76, -5.02, -3.61, DEM)
wt(tU0, -3.61, -0.61, DEM)
ws(-0.61, 29.83, tU0, DEM)
ws(-0.61, 31.18, 37.2, 0)
wt(29.83, -3.61, -0.61, DEM)

# unit partitions
# U0
wt(31.0, -13.6, sU0, PAR, 1, 0)
ws(-4.6, 32.76, 37.2, PAR, 0, 1)
wt(28.0, -3.63, -0.61, PAR)
wt(31.18, -0.61, 0.99, 0)
ws(-1.9, 26.0, 29.83, PAR)
# U1
wt(20.2, -10.6, sU1, PAR, 1, 0)
ws(-6.6, 20.2, tSP, PAR)
wt(22.3, -6.6, -4.4, PAR)
ws(-4.4, 20.2, tSP, PAR)
# U2
wt(20.4, sU1, 3.2, PAR)
ws(-0.6, 20.4, 24.4, PAR)
ws(1.6, 20.4, 24.4, PAR)
ws(3.2, 20.4, 24.4, PAR)
wt(24.4, sU1, 3.2, PAR)
wt(20.4, 3.2, 4.4, 0)
wt(24.4, 3.2, 4.4, 0)
wt(26.9, 1.0, sU2n, 0)
ws(4.4, 24.5, 26.9, PAR)
wt(26.9, 4.4, sU2n, PAR)
# U4
wt(20.6, sU2, sD, PAR)
ws(7.6, 20.6, 29.0, PAR, 0, 1)
wt(24.6, 7.6, sD, PAR)
wt(26.6, 7.6, sD, PAR)
wt(17.0, sU2, sD, 0)
# U3
wt(16.5, 15.74, 17.0, 0)
ws(17.0, 16.5, 21.6, PAR)
ws(-4.4, 15.6, 20.2, PAR)
wt(20.6, 7.6, sD, 0)
wt(21.6, 15.74, 20.4, PAR, 0, 1)
ws(18.1, 21.6, 29.0, PAR, 0, 1)
wt(24.4, 18.1, 20.4, PAR, 0, 1)
wt(26.6, 18.1, 20.4, PAR, 0, 1)

walls = [{"path": [xy(*p) for p in path], "thickness": th} for path, th in WALLS]

LAB = []
def lab(s, t, typ, unit=None):
    d = {"at": xy(s, t), "type": typ}
    if unit is not None:
        d["unit"] = unit
    LAB.append(d)
# U0
lab(-11.8, 28.2, "dining", 2)
lab(-11.8, 34.0, "bedroom", 2)
lab(-5.6, 34.8, "bedroom", 2)
lab(-2.5, 34.5, "living", 2)
lab(0.2, 34.5, "kitchen", 2)
lab(0.0, 28.0, "corridor", 2)
lab(-2.8, 27.0, "bathroom", 2)
lab(-2.8, 29.0, "storeroom", 2)
# U1
lab(-6.0, 17.8, "living", 0)
lab(-8.5, 22.3, "bedroom", 0)
lab(-5.5, 21.2, "kitchen", 0)
lab(-5.5, 23.4, "bathroom", 0)
lab(-3.2, 22.3, "corridor", 0)
lab(-3.2, 17.8, "bedroom", 0)
# U2
lab(1.2, 18.0, "living", 4)
lab(-1.3, 22.4, "corridor", 4)
lab(0.5, 22.4, "bedroom", 4)
lab(2.4, 22.4, "bedroom", 4)
lab(3.8, 22.4, "corridor", 4)
lab(3.3, 28.1, "kitchen", 4)
lab(2.5, 25.7, "dining", 4)
lab(5.0, 25.7, "bathroom", 4)
# U4
lab(7.0, 18.0, "living", 3)
lab(8.0, 15.8, "kitchen", 3)
lab(6.0, 22.5, "bedroom", 3)
lab(8.5, 22.6, "dining", 3)
lab(8.5, 25.6, "bathroom", 3)
lab(8.5, 27.7, "corridor", 3)
# U3
lab(18.5, 18.0, "living", 1)
lab(16.3, 19.0, "corridor", 1)
lab(16.9, 25.0, "bedroom", 1)
lab(19.1, 23.0, "kitchen", 1)
lab(19.1, 25.5, "bathroom", 1)
lab(19.1, 27.7, "storeroom", 1)
# public
lab(-8.5, 29.0, "corridor")
lab(10.1, 21.0, "corridor")
lab(13.0, 18.0, "corridor")

DOORS = []
def door(s, t, w, kind):
    DOORS.append({"at": xy(s, t), "width": w, "kind": kind})
door(0.2, 26.0, 1.0, "entrance")     # U0 hall <- spine
door(-10.4, 28.2, 1.0, "entrance")   # U0 dining <- B0 hall
door(-3.2, 24.5, 1.0, "entrance")    # U1 hall <- spine
door(-1.3, 24.5, 1.0, "entrance")    # U4 hall <- spine
door(9.66, 27.6, 1.0, "entrance")    # U4 hall <- D
door(15.74, 18.0, 1.0, "entrance")   # U3 hall <- T
door(-6.64, 29.5, 1.0, "room")       # stair0 <- B0
door(-4.3, 26.05, 1.0, "room")       # stair0 <- spine
door(10.86, 21.0, 1.0, "room")       # stair1 <- D
door(12.0, 19.7, 1.0, "room")        # stair1 <- T
# U0 room doors
door(-11.8, 31.0, 0.8, "room")
door(-4.6, 34.8, 0.8, "room")
door(-1.9, 27.0, 0.7, "room")
door(-2.8, 28.0, 0.7, "room")
door(-2.5, 31.18, 0.9, "room")
# U1
door(-3.2, 20.2, 0.8, "room")
door(-5.5, 20.2, 0.8, "room")
door(-4.4, 18.0, 0.8, "room")
door(-8.5, 20.2, 0.8, "room")
door(-4.4, 23.4, 0.8, "room")
door(-4.4, 21.2, 0.8, "room")
# U2
door(-1.3, 20.4, 0.9, "room")
door(-0.6, 22.4, 0.8, "room")
door(3.2, 22.4, 0.8, "room")
door(4.4, 25.7, 0.7, "room")
# U4
door(6.0, 20.6, 0.8, "room")
door(8.5, 24.6, 0.7, "room")
door(8.5, 26.6, 0.8, "room")
door(7.6, 27.6, 0.8, "room")
# U3
door(17.0, 19.0, 0.9, "room")
door(16.9, 21.6, 0.8, "room")
door(19.1, 21.6, 0.8, "room")
door(18.1, 25.5, 0.7, "room")
door(18.1, 27.7, 0.7, "room")

json.dump({"facade": FAC, "walls": walls, "labels": LAB, "doors": DOORS},
          open('/home/agent/work/layout.json', 'w'))
json.dump({"facade": FAC, "walls": walls, "labels": [], "doors": []},
          open('/home/agent/work/walls_only.json', 'w'))
print("walls:", len(walls), "labels:", len(LAB), "doors:", len(DOORS))
