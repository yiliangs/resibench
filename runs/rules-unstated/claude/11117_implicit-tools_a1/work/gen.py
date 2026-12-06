import json, math
from frame import toG, toL, d

F = 0.38
DW = 0.3   # demising
PW = 0.12  # partition
LW = 0.2   # loggia glazing wall
BUMPS = [(0.36, 5.15), (9.8, 13.1), (23.09, 32.97), (43.01, 46.26), (50.91, 55.7)]
VE = 0.19          # east facade centre
def VW(u):         # west facade centre at u
    for a, b in BUMPS:
        if a < u < b:
            return 15.11
    return 14.41

def P(x):  # x in [0,1] parameter of segment 1 → also given param
    return x

# --------- segment 1 in local coords ----------
X = 5.5     # unit0 | unit1 (D4)
B = 17.85   # unit1 | unit2 (D5)
D1u, D2u = 13.73, 19.66
walls = []   # (pts, t)
labels = []  # (pt, type, unit)
doors = []   # (pt, width, kind)
def W(pts, t):
    if t == 0:
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        L = ((x1-x0)**2 + (y1-y0)**2) ** 0.5
        e = 0.04
        pts = [(x0-(x1-x0)/L*e, y0-(y1-y0)/L*e), (x1+(x1-x0)/L*e, y1+(y1-y0)/L*e)]
    walls.append((pts, t))
def Lb(p, ty, un): labels.append((p, ty, un))
def Dr(p, w, k='room'): doors.append((p, w, k))

# demising / core
W([(D1u, VE), (D1u, 7.5)], DW)
W([(X, 7.5), (D2u, 7.5), (D2u, VE)], DW)
W([(X, 7.5), (X, VW(X))], DW)
W([(B, 7.5), (B, VW(B))], DW)
# public landing
Lb((16.7, 6.5), 'corridor', None)
Dr((D1u, 6.5), 1.0, 'entrance')   # unit 0
Dr((D2u, 6.5), 1.0, 'entrance')   # unit 2
Dr((15.0, 7.5), 1.0, 'entrance')  # unit 1

# ---- unit 0 (end, 4.5) ----
U = 0
W([(3.2, 4.18), (D1u, 4.18)], PW)              # bedroom band
W([(0.19, 4.18), (3.2, 4.18)], 0)
for uu in (3.2, 6.4, 9.7):
    W([(uu, VE), (uu, 4.18)], PW)
Lb((1.7, 2.2), 'kitchen', U)
Lb((4.8, 2.2), 'bedroom', U)
Lb((8.0, 2.2), 'bedroom', U)
Lb((11.6, 2.2), 'bedroom', U)
# middle band
W([(4.54, 5.46), (12.0, 5.46)], PW)       # corridor top
W([(4.54, 5.46), (4.54, 7.5)], PW)        # shower left
W([(4.54, 7.5), (X, 7.5)], PW)            # shower top
W([(6.94, 5.46), (6.94, 7.5)], PW)
W([(10.6, 5.46), (10.6, 7.5)], PW)
W([(12.0, 5.46), (12.0, 7.5)], PW)
Lb((5.7, 6.4), 'bathroom', U)
Lb((8.8, 6.4), 'bathroom', U)
Lb((11.3, 6.4), 'storeroom', U)
Lb((12.8, 6.4), 'corridor', U)
Dr((5.7, 5.46), 0.8); Dr((8.8, 5.46), 0.8); Dr((12.0, 6.4), 0.7)
Dr((5.3, 4.18), 0.8); Dr((8.0, 4.18), 0.8); Dr((11.6, 4.18), 0.8)
# dining | living open, dining | corridor open
W([(0.19, 7.5), (4.54, 7.5)], 0)
W([(4.54, 4.18), (4.54, 5.46)], 0)
Lb((2.3, 5.8), 'dining', U)
# loggia SW corner
LG0 = 11.4
W([(0.19, LG0), (3.46, LG0), (3.46, VW(3.46))], LW)
Lb((1.8, 12.7), 'balcony', U)
Lb((3.0, 9.0), 'living', U)
Dr((3.46, 12.4), 1.2)

# ---- unit 1 (2.5) ----
U = 1
LGU1 = 7.9   # loggia | living
W([(X, 9.9), (LGU1, 9.9)], LW)       # kitchen | loggia
W([(LGU1, 9.9), (10.24, 9.9)], 0)    # kitchen | living open
W([(10.24, 9.9), (B, 9.9)], PW)
W([(LGU1, 9.9), (LGU1, VW(LGU1))], LW)
W([(14.4, 9.9), (14.4, VW(14.4))], PW)
W([(10.24, 7.5), (10.24, 9.9)], PW)
W([(13.0, 7.5), (13.0, 9.9)], PW)
W([(16.44, 7.5), (16.44, 9.9)], PW)
Lb((7.8, 8.7), 'kitchen', U)
Lb((11.6, 8.7), 'bathroom', U)
Lb((14.7, 8.7), 'corridor', U)
Lb((17.1, 8.7), 'storeroom', U)
Lb((6.7, 12.0), 'balcony', U)
Lb((11.2, 12.0), 'living', U)
Lb((16.0, 12.0), 'bedroom', U)
Dr((13.0, 8.7), 0.8); Dr((16.44, 8.7), 0.7); Dr((13.7, 9.9), 0.9); Dr((15.4, 9.9), 0.8)
Dr((LGU1, 12.4), 1.2)

# ---- unit 2 (middle 4.5) ----
U = 2
PWL = 28.05
W([(D2u, 4.1), (PWL, 4.1)], PW)
W([(23.7, VE), (23.7, 4.1)], PW)
Lb((21.7, 2.2), 'bedroom', U)
Lb((25.8, 2.2), 'bedroom', U)
W([(21.26, 5.46), (21.26, 7.56)], PW)
W([(21.26, 5.46), (24.94, 5.46)], PW)
W([(24.94, 5.46), (24.94, 9.9)], PW)
W([(21.26, 7.56), (24.94, 7.56)], PW)
W([(D2u, 7.56), (21.26, 7.56)], 0)           # hall | dining
W([(21.6, 7.56), (21.6, 9.9)], 0)          # dining | kitchen
W([(26.46, 4.1), (26.46, 9.9)], PW)
W([(26.46, 7.0), (PWL, 7.0)], PW)
W([(B, 9.9), (20.0, 9.9)], LW)               # dining | loggia
W([(20.0, 9.9), (24.94, 9.9)], 0)            # living | dining/kitchen
W([(24.94, 9.9), (PWL, 9.9)], PW)
W([(20.0, 9.9), (20.0, VW(20.0))], LW)
W([(24.94, 9.9), (24.94, VW(24.94))], PW)
Lb((20.5, 5.5), 'corridor', U)
Lb((23.0, 6.5), 'bathroom', U)
Lb((27.2, 5.5), 'bathroom', U)
Lb((27.2, 8.4), 'storeroom', U)
Lb((19.5, 8.8), 'dining', U)
Lb((23.0, 8.8), 'kitchen', U)
Lb((22.6, 12.0), 'living', U)
Lb((19.0, 12.0), 'balcony', U)
Lb((26.4, 12.3), 'bedroom', U)
Dr((20.6, 4.1), 0.8); Dr((25.7, 4.1), 0.8); Dr((23.1, 5.46), 0.8)
Dr((26.46, 5.6), 0.7); Dr((26.46, 8.4), 0.7); Dr((25.7, 9.9), 0.8)
Dr((20.0, 12.0), 1.2); Dr((18.9, 9.9), 0.9)
# party wall
W([(PWL, VE), (PWL, VW(PWL))], DW)

# --------- mirror for segment 2 ----------
UMAP = {0: 4, 1: 3, 2: 5}
SPECIAL = {13.73: 42.33, 19.66: 36.44}
def mu(u):
    return SPECIAL.get(round(u, 2), round(56.09 - u, 2))
def mp(p):
    u, v = p
    if u == 0.19:
        return (55.9, v)
    if v in (14.41, 15.11):
        return (mu(u), VW(mu(u)))
    return (mu(u), v)
W2 = []
for pts, t in walls:
    if pts[0][0] == PWL and pts[-1][0] == PWL:
        continue
    W2.append(([mp(p) for p in pts], t))
walls += W2
labels += [(mp(p), ty, (UMAP[un] if un is not None else None)) for p, ty, un in labels]
doors += [(mp(p), w, k) for p, w, k in doors]

def g(p):
    x, y = toG(p)
    return [round(x, 2), round(y, 2)]
out = {"facade": F,
       "walls": [{"path": [g(p) for p in pts], "thickness": t} for pts, t in walls],
       "labels": [dict(at=g(p), type=ty, **({} if un is None else {"unit": un})) for p, ty, un in labels],
       "doors": [{"at": g(p), "width": w, "kind": k} for p, w, k in doors]}
json.dump(out, open('layout.json', 'w'))
json.dump({"walls": walls, "labels": labels, "doors": doors}, open('local.json', 'w'))
print(len(walls), len(labels), len(doors))
