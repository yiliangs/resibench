import json, math
from geom import *
from shapely.geometry import Polygon, LineString, Point

FAC = 0.3
WIN, EIN = 1.45, 10.85          # interior faces of long exterior walls
WW, EW = 1.395, 10.905          # their centrelines
EXT_T = 0.11
ST_T = 0.13
PART = 0.09
THICK_A = (7.95, 9.72, 0.34)
THICK_C = (3.95, 9.75, 0.40)

walls, labels, doors = [], [], []
def W(path, t):
    walls.append({'path': [list(p) for p in path], 'thickness': t})
def LB(u, v, ty, unit=None):
    d = {'at': [u, v], 'type': ty}
    if unit is not None:
        d['unit'] = unit
    labels.append(d)
def DR(u, v, w, kind):
    doors.append({'at': [u, v], 'width': w, 'kind': kind})

# ---------------- stair enclosure walls ----------------
for key, side, th in (('A', -1, THICK_A), ('A', 1, None),
                      ('B', -1, None), ('B', 1, None),
                      ('C', -1, None), ('C', 1, THICK_C)):
    for path, t in stair_wall(key, side, WW, EW, ST_T, th):
        W(path, t)

# ---------------- demising walls ----------------
def demising(vthin, vthick, u0, u1):
    W([(0.05, vthin), (u0+0.12, vthin)], 0.18)
    W([(u0-0.12, vthick), (u1+0.12, vthick)], 0.26)
    W([(u1-0.12, vthin), (12.9, vthin)], 0.18)

DEM12_T, DEM12_K = 20.979, 21.029
DEM35_T, DEM35_K = 41.94, 41.824
demising(DEM12_T, DEM12_K, 7.0, 9.45)
demising(DEM35_T, DEM35_K, 6.95, 9.45)

# ---------------- middle units ----------------
UW, UE = 5.05, 6.75
A_BED = 4.2
B_COR = 5.3
C_BATH = 2.5
S_LIV = 5.8
SHAFT_END = 8.15

def middle_unit(idx, key, side, th, shaft_v, shaft_t, dem_face):
    ve = nominal_face(key, side, 6.15, ST_T)
    other = dem_face
    sgn = -1 if side < 0 else 1
    def V(s):
        return ve + sgn*s
    Ltot = abs(other - ve)
    lo, hi = min(ve, other), max(ve, other)
    W([(UW, lo-0.12), (UW, hi+0.12)], PART)
    W([(UE, lo-0.12), (UE, hi+0.12)], PART)
    W([(WW, V(A_BED)), (UW, V(A_BED))], PART)
    W([(UW, V(B_COR)), (UE, V(B_COR))], PART)
    W([(UW, V(B_COR+C_BATH)), (UE, V(B_COR+C_BATH))], PART)
    W([(UE, V(S_LIV)), (EW, V(S_LIV))], PART)
    W([(UE-0.05, shaft_v), (SHAFT_END, shaft_v)], shaft_t)   # duct boxing in living room
    LB((WIN+UW)/2, V(A_BED/2), 'bedroom', idx)
    LB((WIN+UW)/2, V((A_BED+Ltot)/2), 'bedroom', idx)
    LB((UW+UE)/2, V(B_COR/2), 'corridor', idx)
    LB((UW+UE)/2, V(B_COR+C_BATH/2), 'bathroom', idx)
    LB((UW+UE)/2, V((B_COR+C_BATH+Ltot)/2), 'storeroom', idx)
    LB(9.3, V(S_LIV/2), 'living', idx)
    LB((UE+EIN)/2, V((S_LIV+Ltot)/2), 'kitchen', idx)
    DR(6.15, wall_centre(key, side, 6.15, ST_T, th), 1.0, 'entrance')
    DR(UW, V(2.1), 0.8, 'room')
    DR(UW, V(A_BED+0.55), 0.8, 'room')
    DR(UE, V(2.6), 0.9, 'room')
    DR((UW+UE)/2, V(B_COR), 0.8, 'room')
    DR(UE, V(B_COR+C_BATH+0.55), 0.7, 'room')
    DR(9.3, V(S_LIV), 0.9, 'room')
    DR(WW, V(2.1), 0.9, 'room')
    DR(WW, V(A_BED+2.0), 0.9, 'room')
    DR(EW, V(2.6), 1.2, 'room')
    DR(EW, V(Ltot-1.2), 0.9, 'room')
    LB(0.8, (lo+hi)/2, 'balcony', idx)
    LB(11.9, (lo+hi)/2, 'balcony', idx)
    return round(lo, 3), round(hi, 3), round(Ltot, 3)

u1 = middle_unit(1, 'A', 1, None, 16.570, 0.18, DEM12_T-0.09)
u2 = middle_unit(2, 'B', -1, None, 25.4655, 0.18, DEM12_T+0.09)
u3 = middle_unit(3, 'B', 1, None, 37.4035, 0.20, DEM35_T-0.09)
u5 = middle_unit(5, 'C', -1, None, 46.293, 0.18, DEM35_T+0.09)

# ---------------- end units ----------------
CA, CB, CC = 5.6, 7.4, 9.2      # column walls
def end_unit(idx, key, side, th, stub, s_main, s_log):
    ve = nominal_face(key, side, 6.15, ST_T)
    far = 0.44 if side < 0 else 62.40
    sgn = -1 if side < 0 else 1
    def V(s):
        return ve + sgn*s
    Ltot = abs(far - ve)
    lo, hi = min(ve, far), max(ve, far)
    a = 0.15 if side < 0 else ve - 0.12       # far-end extension
    b = ve + 0.12 if side < 0 else 62.72      # entrance-end extension
    a, b = (a, b) if side < 0 else (b, a)
    W([(CA, b), (CA, V(s_main))], PART)
    W([(CB, a), (CB, b)], PART)
    W([(CC, V(s_main)), (CC, V(s_log))], PART)
    W([(WW, V(s_main)), (EW, V(s_main))], PART)
    W([(CB, V(s_log)), (EW, V(s_log))], PART)
    W(stub, 0.25)
    LB((WIN+CA)/2, V(s_main/2), 'bedroom', idx)
    LB((CA+CB)/2, V(s_main/2), 'corridor', idx)
    LB((CB+EIN)/2, V(s_main/2), 'kitchen', idx)
    LB(3.4, V((s_main+Ltot)/2), 'living', idx)
    LB((CB+CC)/2, V((s_main+s_log)/2), 'bathroom', idx)
    LB((CC+EIN)/2, V((s_main+s_log)/2), 'storeroom', idx)
    DR(6.50, wall_centre(key, side, 6.50, ST_T, th), 1.0, 'entrance')
    DR(CA, V(2.1), 0.8, 'room')                 # bedroom
    DR(CB, V(2.1), 0.9, 'room')                 # kitchen
    DR(6.50, V(s_main), 0.9, 'room')            # living
    DR(CB, V(s_main+1.2), 0.8, 'room')          # bathroom from living
    DR(10.0, V(s_main), 0.7, 'room')            # storeroom from kitchen
    DR(CB, V(s_log+0.8), 0.9, 'room')           # loggia from living
    DR(WW, V(2.1), 0.9, 'room')                 # west balcony / bedroom
    DR(WW, V(Ltot-1.6), 0.9, 'room')            # west balcony / living
    DR(EW, V(2.1), 1.2, 'room')                 # east balcony / kitchen
    LB(0.8, (lo+hi)/2, 'balcony', idx)
    LB(11.9, V(1.0), 'balcony', idx)
    return round(lo, 3), round(hi, 3), round(Ltot, 3), round(V(s_log), 3)

u0 = end_unit(0, 'A', -1, THICK_A, [(6.4635, 0.20), (6.4635, 1.25)], 4.20, 6.20)
u4 = end_unit(4, 'C', 1, THICK_C, [(6.4505, 61.60), (6.4505, 62.70)], 4.20, 7.05)

# ---------------- long exterior walls (east wall open at the end loggias) ----------------
W([(WW, 0.43), (WW, 62.37)], EXT_T)
W([(EW, u0[3]), (EW, u4[3])], EXT_T)

print('unit extents:', dict(u0=u0, u1=u1, u2=u2, u3=u3, u4=u4, u5=u5))

layout = {'facade': FAC,
          'walls': [{'path': [r2(G(*p)) for p in w['path']], 'thickness': w['thickness']} for w in walls],
          'labels': [dict(at=r2(G(*lb['at'])), type=lb['type'], **({'unit': lb['unit']} if 'unit' in lb else {})) for lb in labels],
          'doors': [dict(at=r2(G(*d['at'])), width=d['width'], kind=d['kind']) for d in doors]}
json.dump(layout, open('/home/agent/work/layout.json', 'w'))
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
