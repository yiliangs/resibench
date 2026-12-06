import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

P = json.load(open('/home/agent/work/input.json'))
a = math.atan2(0.8, 0.6)
C, S = math.cos(a), math.sin(a)
def W(p):  # local -> world
    u, v = p
    return [round(u*C - v*S, 2), round(u*S + v*C, 2)]
def L(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

F = 0.3
walls = []  # (path_local, t)
def w(t, *pts): walls.append(([tuple(p) for p in pts], t))
PW = 0.25; IW = 0.12; LW = 0.3
YS = -7.1   # into south facade band
# --- west half
w(PW, (6.28, 0.5), (12.86, 0.5), (12.86, 0.0), (20.85, 0.0), (20.85, 2.93))   # wall A + B
w(PW, (13.705, YS), (13.705, 0.0))
w(PW, (16.195, YS), (16.195, 0.0))
# SW unit
w(IW, (10.3, -7.1), (10.3, 0.5))
w(IW, (10.3, -3.3), (13.705, -3.3))
w(IW, (12.4, -3.3), (12.4, -1.0), (10.3, -1.0))
w(0, (6.2, -1.6), (10.3, -1.6))
# NW unit
w(IW, (9.4, 0.5), (9.4, 4.85))
w(0, (12.86, 0.5), (12.86, 2.93))
w(IW, (14.9, 0.0), (14.9, 2.93))
w(IW, (18.6, 0.0), (18.6, 2.93))
w(IW, (17.1, 2.93), (17.1, 1.5), (18.6, 1.5))
# M1
w(PW, (24.36, YS), (24.36, 4.9))
w(LW, (20.3, YS), (20.3, -3.4), (24.36, -3.4))
w(IW, (16.195, -3.4), (20.3, -3.4))
w(IW, (20.3, -3.4), (20.3, 0.0))
w(IW, (18.0, -3.4), (18.0, -1.2), (20.3, -1.2))
w(0, (20.3, -1.6), (24.36, -1.6))
# --- east half
w(PW, (28.4, YS), (28.4, 3.03))
w(PW, (28.4, 0.0), (35.7, 0.0), (35.7, 0.5), (42.28, 0.5))
w(PW, (32.425, YS), (32.425, 0.0))
w(PW, (34.965, YS), (34.965, 0.0))
# M2
w(LW, (28.4, -3.4), (24.36, -3.4))
w(IW, (30.6, -3.4), (32.425, -3.4))
w(IW, (28.4, -3.4), (30.6, -3.4))
w(IW, (30.6, -3.4), (30.6, -1.2), (28.4, -1.2))
w(0, (24.36, -1.6), (28.4, -1.6))
# SE
w(IW, (38.32, -7.1), (38.32, 0.5))
w(IW, (34.965, -3.3), (38.32, -3.3))
w(IW, (36.2, -3.3), (36.2, -1.0), (38.32, -1.0))
w(0, (38.32, -1.6), (42.28, -1.6))
# NE
w(IW, (30.6, 0.0), (30.6, 3.03))
w(IW, (30.6, 1.5), (32.1, 1.5), (32.1, 3.03))
w(IW, (33.8, 0.0), (33.8, 3.03))
w(0, (35.7, 0.5), (35.7, 3.03))
w(IW, (39.0, 0.5), (39.0, 4.98))

labels = []
def lab(p, t, u=None): labels.append((p, t, u))
SW, NW, M1, M2, SE, NE = 2, 1, 0, 3, 4, 5
lab((8.3, -4.5), 'living', SW); lab((8.3, -0.6), 'kitchen', SW)
lab((11.9, -5.0), 'bedroom', SW); lab((11.3, -2.1), 'bathroom', SW); lab((13.0, -0.6), 'corridor', SW)
lab((7.9, 2.5), 'bedroom', NW); lab((11.0, 2.5), 'living', NW); lab((13.9, 1.4), 'kitchen', NW)
lab((15.8, 1.0), 'corridor', NW); lab((17.85, 2.2), 'storeroom', NW); lab((19.7, 1.4), 'bathroom', NW)
lab((14.95, -1.0), 'corridor')
lab((18.3, -5.2), 'bedroom', M1); lab((17.1, -2.0), 'corridor', M1); lab((19.15, -2.3), 'bathroom', M1)
lab((22.3, -2.5), 'kitchen', M1); lab((22.6, 2.0), 'living', M1); lab((22.3, -5.2), 'balcony', M1)
lab((30.4, -5.2), 'bedroom', M2); lab((31.5, -2.0), 'corridor', M2); lab((29.5, -2.3), 'bathroom', M2)
lab((26.4, -2.5), 'kitchen', M2); lab((26.0, 2.0), 'living', M2); lab((26.4, -5.2), 'balcony', M2)
lab((33.7, -1.0), 'corridor')
lab((40.2, -4.5), 'living', SE); lab((40.2, -0.6), 'kitchen', SE)
lab((36.7, -5.0), 'bedroom', SE); lab((37.3, -2.1), 'bathroom', SE); lab((35.6, -0.8), 'corridor', SE)
lab((29.5, 1.4), 'bathroom', NE); lab((32.9, 0.9), 'corridor', NE); lab((31.35, 2.2), 'storeroom', NE)
lab((34.75, 1.4), 'kitchen', NE); lab((37.3, 2.6), 'living', NE); lab((40.5, 2.6), 'bedroom', NE)

doors = []
def d(p, wd, k='room'): doors.append((p, wd, k))
d((13.705, -0.9), 1.0, 'entrance'); d((15.5, 0.0), 0.9, 'entrance'); d((16.195, -0.9), 1.0, 'entrance')
d((32.425, -0.9), 1.0, 'entrance'); d((33.2, 0.0), 0.9, 'entrance'); d((34.965, -0.9), 1.0, 'entrance')
# SW
d((12.95, -3.3), 0.8); d((12.4, -2.15), 0.8); d((10.3, -0.3), 0.9)
# NW
d((9.4, 1.6), 0.8); d((14.9, 1.0), 0.9); d((17.85, 1.5), 0.7); d((18.6, 0.75), 0.8)
# M1
d((17.1, -3.4), 0.8); d((18.0, -2.3), 0.8); d((20.3, -0.65), 0.9); d((22.3, -3.4), 0.9)
# M2
d((31.5, -3.4), 0.8); d((30.6, -2.3), 0.8); d((28.4, -0.65), 0.9); d((26.4, -3.4), 0.9)
# SE
d((35.7, -3.3), 0.8); d((36.2, -2.15), 0.8); d((38.32, -0.3), 0.9)
# NE
d((30.6, 0.75), 0.8); d((31.35, 1.5), 0.7); d((33.8, 1.0), 0.9); d((39.0, 1.6), 0.8)

out = {"facade": F,
       "walls": [{"path": [W(p) for p in pts], "thickness": t} for pts, t in walls],
       "labels": [dict(at=W(p), type=t, **({"unit": u} if u is not None else {})) for p, t, u in labels],
       "doors": [{"at": W(p), "width": wd, "kind": k} for p, wd, k in doors]}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
