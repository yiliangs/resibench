import json, math
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union
from geom import DATA, to_uv, to_xy, outline_uv, cores_uv, C, S

FAC = 0.2
T_DEM = 0.15
T_INT = 0.10
T_CORE = 0.15
COR_S = 19.2
COR_N = 21.12
JOG_S = 17.85

elev_b = sorted([g.bounds for t, g in cores_uv if t == 'elevator'])
stair_b = sorted([g.bounds for t, g in cores_uv if t == 'staircase'])

walls, labels, doors = [], [], []
def W(p, t=T_INT): walls.append((p, t))
def L(at, typ, unit=None): labels.append((at, typ, unit))
def D(at, w, kind, d): doors.append((at, w, kind, d))

for t, g in cores_uv:
    W(list(g.buffer(T_CORE/2, join_style=2, cap_style=2).exterior.coords), T_CORE)
# seal stair side gaps against facade bump (close thin passages over stair tops)
for (mnx, mny, mxx, mxy) in stair_b:
    W([(mnx-T_CORE/2, mxy-0.1), (mnx-T_CORE/2, 26.6)], T_CORE)
    W([(mxx+T_CORE/2, mxy-0.1), (mxx+T_CORE/2, 26.6)], T_CORE)
    W([(mnx-T_CORE/2, mxy+T_CORE/2), (mxx+T_CORE/2, mxy+T_CORE/2)], T_CORE)

jogs = [(b[0]-T_CORE/2-1.3, b[2]+T_CORE/2+1.3) for b in elev_b]
cur = -4.6
for a, b in jogs:
    if a > cur: W([(cur, COR_S), (a, COR_S)], T_DEM)
    cur = b
if cur < 44.1: W([(cur, COR_S), (44.1, COR_S)], T_DEM)
for a, b in jogs:
    W([(a, JOG_S), (b, JOG_S)], T_DEM)
    W([(a, 16.7), (a, COR_S-T_DEM/2)], T_DEM)
    W([(b, 16.7), (b, COR_S-T_DEM/2)], T_DEM)
s1L, s3R = stair_b[0][0], stair_b[2][2]
NE_R = 38.56
# stair access notches (public corridor) beside stair2 west and stair3 west
s2L = stair_b[1][0]; s3L = stair_b[2][0]
n2a, n2b, ntop = s2L-1.3, s2L, 22.6
n3a, n3b = s3L-1.3, s3L
for a, b in [(n2a, n2b), (n3a, n3b)]:
    W([(a, COR_N), (a, ntop)], T_DEM)
    W([(a, ntop), (b, ntop)], T_DEM)
W([(s1L, COR_N), (n2a, COR_N)], T_DEM)
W([(n2b, COR_N), (n3a, COR_N)], T_DEM)
W([(n3b, COR_N), (s3R, COR_N)], T_DEM)
W([(NE_R, COR_N), (44.1, COR_N)], T_DEM)
W([(NE_R, COR_N), (NE_R, 26.4)], T_DEM)
L((10.0, 20.2), 'corridor')
# doors from corridor / lobbies into staircases
D((stair_b[0][0]-T_CORE/2, 22.3), 1.0, 'room', (0, 1))
D((s2L-T_CORE/2, 21.7), 1.0, 'room', (0, 1))
D((s3R+T_CORE/2, 21.7), 1.0, 'room', (0, 1))

SB = [-4.6, 8.58, 18.82, 30.08, 42.6, 44.1]
for u in SB[1:-1]:
    W([(u, 13.4), (u, COR_S)], T_DEM)

def south(u0, u1, unit, hx, liv=3.4, kit=2.2, bathw=2.0, hv=16.8, bs=14.8, bdu=None, bath_from_bed=False):
    W([(u0+liv, 13.4), (u0+liv, COR_S)], T_INT)
    L((u0+liv/2, 16.4), 'living', unit)
    W([(u0+liv+kit, hv), (u1, hv)], T_INT)
    W([(u0+liv, hv), (u0+liv+kit, hv)], 0.0)
    L((hx, 18.5), 'corridor', unit)
    W([(u0+liv+kit, 13.4), (u0+liv+kit, hv)], T_INT)
    L((u0+liv+kit/2, 15.6), 'kitchen', unit)
    bR = u1-bathw
    W([(bR, 13.4), (bR, hv)], T_INT)
    L(((u0+liv+kit+bR)/2, 15.6), 'bedroom', unit)
    W([(bR, bs), (u1, bs)], T_INT)
    L(((bR+u1)/2, (bs+hv)/2), 'bathroom', unit)
    L(((bR+u1)/2, (13.78+bs)/2), 'storeroom', unit)
    for (a, bb) in jogs:
        if bb > u0+0.2 and a < u1-0.2:
            sa, sb = max(a, u0), min(bb, u1)
            L(((sa+sb)/2, 17.25), 'corridor', unit)
            if a > u0+0.3:
                D((a, 17.2), 0.8, 'room', (0, 1))
            if bb < u1-0.3:
                D((bb, 17.2), 0.8, 'room', (0, 1))
                L(((bb+u1)/2, 18.2), 'corridor', unit)
    D((u0+liv, 18.4), 0.9, 'room', (0, 1))
    D((bdu if bdu is not None else (u0+liv+kit+bR)/2, hv), 0.8, 'room', (1, 0))
    if bath_from_bed:
        D((bR, (bs+hv)/2), 0.8, 'room', (0, 1))
    else:
        D(((bR+u1)/2, hv), 0.8, 'room', (1, 0))
    D(((bR+u1)/2, bs), 0.8, 'room', (1, 0))
    D((hx, COR_S), 1.0, 'entrance', (1, 0))

south(SB[0], SB[1], 0, 6.0, bdu=6.0)
south(SB[1], SB[2], 1, 14.65, liv=2.6, bdu=15.5)
south(SB[2], SB[3], 3, 25.0, bdu=26.0)
south(SB[3], SB[4], 4, 33.2, liv=2.6, kit=1.1, bdu=33.79, bath_from_bed=True)
L(((SB[4]+44.0)/2, 16.4), 'balcony', 4)
D((SB[4], 15.8), 0.9, 'room', (0, 1))

NB = [(stair_b[0][2], stair_b[1][0]), (stair_b[1][2], stair_b[2][0])]
def north(u0, u1, unit, liv=4.6, kit=2.3, hv=23.0, stw=1.7, bw=2.6, bt=22.2):
    u0i, u1i = u0+T_CORE/2, u1-T_CORE/2
    vS, vN = COR_N+T_DEM/2, 26.37-FAC
    W([(u0i+liv, vS-0.2), (u0i+liv, 26.5)], T_INT)
    L((u0i+liv/2, (vS+vN)/2), 'living', unit)
    W([(u0i+liv+kit, hv), (u1i, hv)], T_INT)
    W([(u0i+liv, hv), (u0i+liv+kit, hv)], 0.0)
    L((u0i+liv+kit/2, (hv+vN)/2), 'kitchen', unit)
    W([(u0i+liv+kit, hv), (u0i+liv+kit, 26.5)], T_INT)
    bR = u1i-stw
    W([(bR, hv), (bR, 26.5)], T_INT)
    L(((u0i+liv+kit+bR)/2, (hv+vN)/2), 'bedroom', unit)
    L(((bR+u1i)/2, (hv+vN)/2), 'storeroom', unit)
    ba = u0i+liv
    W([(ba, vS-0.2), (ba, hv)], T_INT)
    W([(ba+bw, vS-0.2), (ba+bw, hv)], T_INT)
    L((ba+bw/2, (vS+hv)/2), 'bathroom', unit)
    hx = ba+bw+1.0
    L((hx, (vS+hv)/2), 'corridor', unit)
    D((u0i+liv, 24.0), 0.9, 'room', (0, 1))
    D(((u0i+liv+kit+bR)/2, hv), 0.8, 'room', (1, 0))
    D(((bR+u1i)/2, hv), 0.8, 'room', (1, 0))
    D((ba+bw, (vS+hv)/2), 0.8, 'room', (0, 1))
    D((hx, COR_N), 1.0, 'entrance', (1, 0))

north(NB[0][0], NB[0][1], 2)
north(NB[1][0], NB[1][1], 5)

def build():
    bands = [LineString(p).buffer(t/2, cap_style=2, join_style=2) for p, t in walls if t > 0]
    solid = unary_union(bands + [g for _, g in cores_uv])
    free = outline_uv.buffer(-FAC, join_style=2).difference(solid)
    polys = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    return [p for p in polys if p.area > 0.05]

def report():
    polys = build()
    print('spaces', len(polys))
    ua, seen, upolys = {}, set(), {}
    for at, typ, unit in labels:
        hit = [p for p in polys if p.covers(Point(at))]
        if not hit:
            print('MISS', at, typ, unit); continue
        p = hit[0]; seen.add(id(p))
        if unit is not None and typ != 'balcony':
            upolys.setdefault(unit, {})[id(p)] = p.area
    for u, d in upolys.items():
        ua[u] = sum(d.values())
    for u in sorted(ua):
        tgt = DATA['programme'][u]['net_area']
        print('unit', u, round(ua[u], 2), 'tgt', tgt, 'd', round(ua[u]-tgt, 2))
    for p in polys:
        if id(p) not in seen:
            print('UNLAB', round(p.area, 2), [round(v, 2) for v in p.bounds])

if __name__ == '__main__':
    report()
