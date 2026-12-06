"""Build the floor layout in the local (u,v) frame, emit world-coordinate JSON."""
import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from geom import D, OUT, CORES
from frame import to_local, to_world

SHIFT = np.array([9.63, -4.90])

def uv(p):
    return to_local(p) - SHIFT

def w(p):
    return to_world(np.asarray(p, dtype=float) + SHIFT)

OUT_UV = Polygon(uv(np.array(OUT.exterior.coords)))

def _pts(inter, idx):
    pts = []
    if inter.is_empty:
        return pts
    for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
        if g.geom_type == 'Point':
            pts.append(g.coords[0][idx])
        else:
            pts += [c[idx] for c in g.coords]
    return pts

def edge_u(v, side):
    p = _pts(OUT_UV.boundary.intersection(LineString([(-5, v), (20, v)])), 0)
    return max(p) if side == 'e' else min(p)

def edge_v(u, side):
    p = _pts(OUT_UV.boundary.intersection(LineString([(u, -5), (u, 32)])), 1)
    return max(p) if side == 'n' else min(p)

# ------------------------------------------------------------------ params
P = dict(
    F=0.35, TW=0.10, TD=0.20, TT=0.35,
    UW=1.06, UE=8.60, VS=0.35,
    CS_U0=1.05, CS_U1=5.00, CS_V0=11.67, CS_V1=16.05,
    SH_U1=1.71, SH_V0=16.42, SH_V1=17.23,
    P_V0=13.50, P_V1=15.25, LEG_U1=6.20,
    COR_U0=4.80, COR_U1=6.15,
    BATH_V0=3.00, BATH_V1=5.00, BEDA_V0=8.30,
    LIV_V1=6.50, SERV_V1=8.20, WC_U1=7.35,
    U1ROW=4.30, U1BATH_V1=18.00, U1KIN_V1=20.30, U1HALL_V1=17.20,
    LOG_V0=23.90,
)

def build(P):
    F, TW, TD, TT = P['F'], P['TW'], P['TD'], P['TT']
    UW, UE, VS = P['UW'], P['UE'], P['VS']
    CS_U0, CS_U1, CS_V0, CS_V1 = P['CS_U0'], P['CS_U1'], P['CS_V0'], P['CS_V1']
    SH_U1, SH_V0, SH_V1 = P['SH_U1'], P['SH_V0'], P['SH_V1']
    P_V0, P_V1, LEG_U1 = P['P_V0'], P['P_V1'], P['LEG_U1']
    COR_U0, COR_U1 = P['COR_U0'], P['COR_U1']
    BATH_V0, BATH_V1, BEDA_V0 = P['BATH_V0'], P['BATH_V1'], P['BEDA_V0']
    LIV_V1, SERV_V1, WC_U1 = P['LIV_V1'], P['SERV_V1'], P['WC_U1']
    U1ROW, U1BATH_V1, U1KIN_V1, U1HALL_V1 = P['U1ROW'], P['U1BATH_V1'], P['U1KIN_V1'], P['U1HALL_V1']
    LOG_V0 = P['LOG_V0']

    W, L, DR = [], [], []
    def wall(pts, t=TW):
        W.append({'path': [[round(float(a), 3), round(float(b), 3)] for a, b in pts], 'thickness': t})
    def lab(u, v, t, un=None):
        d = {'at': [u, v], 'type': t}
        if un is not None: d['unit'] = un
        L.append(d)
    def door(u, v, wd=0.9, k='room'):
        DR.append({'at': [u, v], 'width': wd, 'kind': k})
    def ew(v, u0, t=TW, inset=0.12):
        wall([(u0, v), (edge_u(v, 'e') - inset, v)], t)
    def ww(v, u1, t=TW, inset=0.12):
        wall([(edge_u(v, 'w') + inset, v), (u1, v)], t)

    # ============================================================ UNIT 0
    wall([(edge_u(CS_V0, 'w') + 0.10, CS_V0), (LEG_U1, CS_V0)], TD)   # core south + entrance wall
    door(5.60, CS_V0, 0.90, 'entrance')
    wall([(CS_U1, CS_V0), (CS_U1, CS_V1)], TD)           # core east face
    door(CS_U1, 13.90, 1.00, 'room')                     # stair -> public hall
    wall([(LEG_U1, CS_V0), (LEG_U1, P_V0)], TD)          # public leg | bedroom C notch
    ew(P_V0, LEG_U1, TD)                                 # public hall south wall
    wall([(COR_U1, CS_V0), (LEG_U1, CS_V0)], TW)         # bedroom C | public leg (short)
    wall([(COR_U0, BATH_V0), (COR_U0, CS_V0)], TW)       # west row east wall
    wall([(COR_U1, BATH_V1), (COR_U1, CS_V0)], TW)       # corridor east wall
    ww(BEDA_V0, COR_U0)                                  # bedroom A | bedroom B
    ww(BATH_V1, COR_U0)                                  # bedroom B | bath
    ww(BATH_V0, COR_U0)                                  # bath | kitchen
    wall([(COR_U0, VS - 0.15), (COR_U0, BATH_V0)], 0.0)  # kitchen open to living
    wall([(COR_U0, BATH_V1), (COR_U1, BATH_V1)], 0.0)    # corridor open to living
    wall([(COR_U1, LIV_V1), (8.80, LIV_V1)], TW)         # living | wc/reduit
    wall([(COR_U1, SERV_V1), (8.80, SERV_V1)], TW)       # wc/reduit | bedroom C
    wall([(WC_U1, LIV_V1), (WC_U1, SERV_V1)], TW)        # wc | reduit
    wall([(8.95 - TT / 2, 3.90), (8.95 - TT / 2, 9.00)], TT)   # terrace exterior wall
    door(8.95 - TT / 2, 5.40, 1.00, 'room')              # living -> terrace

    lab(2.9, 10.0, 'bedroom', 0)
    lab(2.9, 6.6, 'bedroom', 0)
    lab(2.9, 4.0, 'bathroom', 0)
    lab(2.9, 1.7, 'kitchen', 0)
    lab(6.9, 1.7, 'living', 0)
    lab(5.45, 8.5, 'corridor', 0)
    lab(6.7, 7.35, 'bathroom', 0)
    lab(8.0, 7.35, 'storeroom', 0)
    lab(7.3, 10.0, 'bedroom', 0)
    lab(10.3, 6.5, 'balcony', 0)
    door(COR_U0, 10.0, 0.85)      # bedroom A
    door(COR_U0, 6.6, 0.85)       # bedroom B
    door(COR_U0, 4.0, 0.80)       # bath (from living)
    door(COR_U1, 10.0, 0.85)      # bedroom C
    door(COR_U1, 7.35, 0.80)      # wc
    door(8.0, LIV_V1, 0.80)       # reduit (from living)

    # ============================================================ UNIT 1
    wall([(edge_u(CS_V1, 'w') + 0.10, CS_V1), (CS_U1, CS_V1)], TD)   # core north face
    ew(P_V1, CS_U1, TD)                                  # public hall north (entrance)
    door(6.50, P_V1, 0.95, 'entrance')
    wall([(U1ROW, CS_V1), (U1ROW, U1BATH_V1)], TW)       # bath | hall
    wall([(U1ROW, U1BATH_V1), (U1ROW, U1KIN_V1)], 0.0)   # kitchen open to living
    wall([(U1ROW, U1KIN_V1), (U1ROW, LOG_V0)], TW)       # bedroom | living
    ww(U1BATH_V1, U1ROW)
    ww(U1KIN_V1, U1ROW)
    wall([(U1ROW, U1HALL_V1), (8.77, U1HALL_V1)], TW)    # hall | living
    wall([(1.00, SH_V0), (SH_U1, SH_V0), (SH_U1, SH_V1), (1.00, SH_V1)], TW)  # shaft
    wall([(edge_u(LOG_V0, 'w') + 0.12, LOG_V0), (8.89, LOG_V0)], TW)          # loggia wall
    door(6.30, LOG_V0, 1.00, 'room')                     # living -> loggia

    lab(6.6, 16.6, 'corridor', 1)
    lab(2.9, 17.4, 'bathroom', 1)
    lab(2.6, 19.1, 'kitchen', 1)
    lab(2.6, 22.0, 'bedroom', 1)
    lab(6.4, 20.5, 'living', 1)
    lab(4.5, 24.8, 'balcony', 1)
    door(U1ROW, 16.6, 0.80)       # bath from hall
    door(U1ROW, 22.0, 0.85)       # bedroom from living
    door(6.50, U1HALL_V1, 0.95)   # hall -> living

    # ============================================================ PUBLIC
    lab(7.0, 14.3, 'corridor')
    return W, L, DR

def emit(path='/home/agent/work/layout.json', P=P):
    W, L, DR = build(P)
    out = {'facade': P['F'], 'walls': [], 'labels': [], 'doors': []}
    for wl in W:
        p = w(np.array(wl['path'], dtype=float))
        out['walls'].append({'path': [[round(float(x), 2), round(float(y), 2)] for x, y in p],
                             'thickness': wl['thickness']})
    for lb in L:
        q = w(np.array(lb['at'], dtype=float))
        d = {'at': [round(float(q[0]), 2), round(float(q[1]), 2)], 'type': lb['type']}
        if 'unit' in lb: d['unit'] = lb['unit']
        out['labels'].append(d)
    for dr in DR:
        q = w(np.array(dr['at'], dtype=float))
        out['doors'].append({'at': [round(float(q[0]), 2), round(float(q[1]), 2)],
                             'width': dr['width'], 'kind': dr['kind']})
    json.dump(out, open(path, 'w'), indent=1)
    return out

if __name__ == '__main__':
    o = emit()
    print('walls', len(o['walls']), 'labels', len(o['labels']), 'doors', len(o['doors']))
