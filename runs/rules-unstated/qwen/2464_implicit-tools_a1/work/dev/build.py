import json, math, sys
import numpy as np

data = json.loads(open('/home/agent/work/dev/input.json').read())
TH = math.radians(24.52)
R = np.array([[math.cos(TH), math.sin(TH)], [-math.sin(TH), math.cos(TH)]])
OFF = np.array([9.61, -5.91])
def to_global(p):
    q = R.T @ (np.array(p) + OFF)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

# ---- tunable parameters ----
P = dict(
    FAC=0.30,
    xLG=6.20,     # dining/living divide & south loggia east edge
    yHN=16.30,    # NW hall strip north wall (bedrooms south face)
    yCD=10.60,    # west bedroom C/D divide
    xBE=4.95,     # west bedroom/hall wall
)
if len(sys.argv) > 1:
    P.update(json.loads(sys.argv[1]))
FAC = P['FAC']
XD = 9.335
xCW = 6.35
xCE = 2*XD - xCW
tC = 0.25
yCN = 14.71
yLS = 6.90
yLN = 8.97
tL = 0.20
xBE = P["xBE"]; tB = 0.18
yCD = P['yCD']
yHN = P['yHN']
xA = 3.65; xB = 5.95; yBA = 17.85; tI = 0.18
xK = 3.40; xLG = P["xLG"]; yST = 3.00; tS = 0.18
xWG = 0.00; tW = 0.20
yN = 20.60    # north facade centreline (overshoot)
yS0 = 0.00    # strip south facade centreline (overshoot)

walls = []; labels = []; doors = []
def W(path, t): walls.append((path, t))
def _pt(p):
    if len(p)==1 and isinstance(p[0], (tuple, list)): p = p[0]
    return [float(p[0]), float(p[1])]
def L(p, ty, u=None): labels.append((_pt(p), ty, u))
def D(p, w, k): doors.append((_pt(p), w, k))

# ===== UNIT 0 (west) =====
# core enclosure
W([[xCW, yLN], [xCW, yCN]], tC)
W([[-0.10, yCN], [xCE, yCN]], tC)
W([[xCE, yCN], [xCE, yLN]], tC)
# lobby
W([[xCW, yLS], [xCW, yLN]], tL)
W([[xCE, yLS], [xCE, yLN]], tL)
W([[xCW, yLS], [xCE, yLS]], tL)
W([[xCW, yLN-0.07], [xCE, yLN-0.07]], 0.14)   # lobby north wall at core face
L([XD, 7.9], 'corridor', None)
D([XD, yLN-0.07], 1.10, 'room')               # stair door
# demising
W([[XD, yCN], [XD, yN]], 0.25)
W([[XD, yLS], [XD, yS0]], 0.25)
# west column
W([[xBE, yLS], [xBE, yCN]], tB)
W([[-0.10, yLS], [xCW, yLS]], tI)
W([[-0.10, yCD], [xBE, yCD]], tI)
D([5.6, yCN], 0.90, 'room')
L([2.5, (yCD+yCN)/2], 'bedroom', 0)
L([2.5, (yLS+yCD)/2], 'bedroom', 0)
L([5.6, 11.0], 'corridor', 0)
D([xBE, (yCD+yCN)/2], 0.85, 'room')
D([xBE, (yLS+yCD)/2], 0.85, 'room')
D([xCW, 7.8], 1.00, 'entrance')
# NW hall strip + bedrooms + baths
W([[-0.10, yHN], [XD, yHN]], tI)
W([[xA, yHN], [xA, yN]], tI)
W([[xB, yHN], [xB, yN]], tI)
W([[xA, yBA], [xB, yBA]], tI)
L([1.8, 18.3], 'bedroom', 0)
L([7.6, 18.3], 'bedroom', 0)
L([4.8, 19.2], 'bathroom', 0)
L([4.8, (yHN+yBA)/2], 'bathroom', 0)
L([4.5, (yCN+yHN)/2], 'corridor', 0)
D([1.8, yHN], 0.85, 'room')
D([7.6, yHN], 0.85, 'room')
D([4.8, yHN], 0.80, 'room')
D([xA, 19.0], 0.80, 'room')   # bedroom A en-suite -> bath A
# south zone
W([[xK, 2.90], [xK, yLS]], tS)
W([[xLG, yS0], [xLG, yLS]], tS)
W([[xK, yST], [xLG, yST]], tS)
L([1.8, 5.1], 'kitchen', 0)
L([(xK+xLG)/2, 5.1], 'dining', 0)
L([(xLG+XD)/2, 4.0], 'living', 0)
L([(xK+xLG)/2, 1.7], 'balcony', 0)
D([xK, 5.1], 0.90, 'room')
D([xLG, 5.1], 1.20, 'room')
D([(xK+xLG)/2, yST], 0.90, 'room')
D([5.6, yLS], 1.10, 'room')
# wing loggia
W([[xWG, 14.56], [xWG, 20.28]], tW)
L([-1.4, 17.4], 'balcony', 0)
D([xWG, (yCN+yHN)/2], 0.90, 'room')

# ===== UNIT 1 (mirror) =====
def mir(p): return [2*XD - p[0], p[1]]
n0 = len(walls)
for path, t in walls[:n0]:
    W([mir(p) for p in path], t)
for p, ty, u in labels[:len(labels)]:
    if u == 0: L(mir(p), ty, 1)
for p, w, k in doors[:len(doors)]:
    if abs(p[0]-XD) < 1e-6: continue
    if abs(p[0]-xCW) < 1e-6 and k == 'entrance': D(mir(p), w, k); continue
    if abs(p[0]-xCW) < 1e-6 or abs(p[0]-xCE) < 1e-6: continue
    if abs(p[1]-(yLN-0.07)) < 1e-6: continue
    D(mir(p), w, k)

out = {"facade": FAC,
       "walls": [{"path": [to_global(p) for p in path], "thickness": t} for path, t in walls],
       "labels": [{"at": to_global(p), "type": ty, **({"unit": u} if u is not None else {})} for p, ty, u in labels],
       "doors": [{"at": to_global(p), "width": w, "kind": k} for p, w, k in doors]}
json.dump(out, open('/home/agent/work/dev/layout_local.json', 'w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors), 'P', P)
