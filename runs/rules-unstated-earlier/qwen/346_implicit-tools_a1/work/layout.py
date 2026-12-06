import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

OUTLINE = [[7.26, 0.58], [6.77, 0.27], [6.84, 0.16], [6.58, 0.0], [5.51, 1.7], [5.49, 1.69], [5.47, 1.74], [5.46, 1.73], [5.46, 1.75], [5.35, 1.91], [5.35, 1.92], [3.45, 5.02], [3.38, 5.13], [3.3, 5.26], [0.09, 10.5], [0.08, 10.49], [0.0, 10.62], [0.66, 11.04], [0.72, 10.95], [3.31, 12.57], [3.26, 12.66], [3.12, 12.89], [5.35, 14.29], [6.94, 15.28], [7.45, 15.6], [7.76, 15.8], [9.73, 17.02], [11.58, 18.19], [11.72, 17.97], [11.73, 17.95], [11.75, 17.92], [11.8, 17.84], [14.41, 19.47], [14.36, 19.55], [14.78, 19.82], [14.74, 19.88], [14.92, 19.99], [14.98, 20.03], [16.77, 17.18], [18.38, 14.61], [18.54, 14.72], [18.58, 14.65], [18.6, 14.66], [18.98, 14.04], [19.38, 13.4], [19.37, 13.4], [19.38, 13.39], [19.19, 13.27], [21.58, 9.45], [21.54, 9.42], [21.33, 9.29], [21.29, 9.35], [20.76, 9.02], [20.71, 9.11], [18.22, 7.55], [18.31, 7.4], [18.06, 7.24], [17.69, 7.83], [17.64, 7.9], [16.36, 7.09], [13.45, 5.27], [13.25, 5.15], [12.98, 4.98], [9.65, 2.89], [10.05, 2.25], [10.09, 2.2], [9.83, 2.04], [9.71, 2.23], [8.81, 1.67], [7.21, 0.66]]
CORE_EXT = [[9.06, 10.55], [6.49, 14.63], [8.53, 15.91], [11.08, 11.82]]
CORE_HOLE = [[8.22, 14.09], [9.33, 12.31], [9.42, 12.36], [8.3, 14.14]]

# rotation aligned with the core's long edges
L = math.hypot(2.04, 1.28)
C, S = 2.04 / L, 1.28 / L

def uv2xy(u, v):
    return (round(C * u - S * v, 2), round(S * u + C * v, 2))

def xy2uv(x, y):
    return (C * x + S * y, -S * x + C * y)

# ---- tunable parameters (rotated frame) ----
P = dict(
    facade=0.30,
    u_split=10.0,      # unit0 living/dining | rest
    u_coreL=13.277,
    u_coreR=15.675,
    v_coreB=4.122,
    v_coreT=8.943,
    v_hall=2.9,        # bottom of public corridor / hall band
    v_hallT=4.122,
    u_band=14.48,      # split of band below corridor between units
    u_bathR=12.2,      # unit0 bathroom right / hall branch
    v_bedB=0.7,        # top of unit0 bedroom B
    v_livD=1.0,        # living | dining (open)
    v_balc0=-1.6,      # unit0 balcony top
    u_balc0=9.41,      # unit0 balcony right
    u_kit0=8.3, v_kit0B=2.9, v_kit0T=5.1,
    u_hall1R=21.2,     # unit1 hall right end
    u_bed1=20.2,       # unit1 bedroom left
    v_serv1=0.4,       # unit1 service band bottom
    u_kit1R=18.2,      # unit1 kitchen | bath
    t_int=0.12, t_dem=0.15,
)

def build(P):
    f = P['facade']
    uL, uR, vB, vT = P['u_coreL'], P['u_coreR'], P['v_coreB'], P['v_coreT']
    walls = []
    def W(pts, t):
        walls.append({"path": [uv2xy(u, v) for u, v in pts], "thickness": t})
    def Wxy(pts, t):
        walls.append({"path": [[round(x, 2), round(y, 2)] for x, y in pts], "thickness": t})
    ti, td = P['t_int'], P['t_dem']
    us = P['u_split']; ub = P['u_band']; ubr = P['u_bathR']
    vh = P['v_hall']; vb = P['v_bedB']; vld = P['v_livD']
    vc0 = P['v_balc0']; uc0 = P['u_balc0']
    uh1 = P['u_hall1R']; ubed1 = P['u_bed1']; vs1 = P['v_serv1']; uk1 = P['u_kit1R']

    # unit 0
    W([(us, -3.6), (us, 9.4)], ti)                      # living/dining | rest
    W([(us, vB), (uL, vB)], ti)                         # bedA | hall  (v=4.122)
    W([(us, vh), (ubr, vh)], ti)                        # hall | bath0
    W([(ubr, vb), (ubr, vh)], ti)                       # bath0 | hall branch
    W([(us, vb), (ub, vb)], ti)                         # bedB | bath/branch/store
    W([(uL, vb), (uL, vB)], td)                         # hall/branch | corridor/store
    Wxy([(9.06, 10.55), (6.49, 14.63)], td)              # bedA | core (exact edge)
    W([(ub, -2.7), (ub, vh)], td)                       # unit0 | unit1 demising
    W([(5.5, vc0), (uc0, vc0)], td)                     # dining | balcony0
    W([(uc0, -3.6), (uc0, vc0)], td)                    # balcony0 | dining tail
    # kitchen0 open to living
    W([(P['u_kit0'], P['v_kit0B']), (P['u_kit0'], P['v_kit0T'])], 0)
    W([(5.6, P['v_kit0T']), (P['u_kit0'], P['v_kit0T'])], 0)
    W([(5.6, P['v_kit0B']), (P['u_kit0'], P['v_kit0B'])], 0)
    W([(5.6, vld), (us, vld)], 0)                       # living | dining open
    # public corridor
    W([(uL, vh), (uR, vh)], td)                         # corridor | below
    W([(uR, vh), (uR, vB)], td)                         # hall1 | corridor
    Wxy([(11.08, 11.82), (8.53, 15.91)], td)            # living1 | core (exact edge)
    Wxy([(9.06, 10.55), (11.08, 11.82)], td)            # stair | corridor (exact edge)
    Wxy([(6.49, 14.63), (8.53, 15.91)], td)             # seal core top against facade
    # unit 1
    W([(uR, vB), (23.4, vB)], ti)                       # living1/bed1 | hall1
    W([(uR, vh), (23.4, vh)], ti)                       # hall1 | services
    W([(uk1, vs1), (uk1, vh)], ti)                      # kitchen1 | bath1
    W([(uh1, vh), (uh1, vB)], ti)                       # hall1 | store1
    W([(ubed1, vB), (ubed1, 9.4)], ti)                  # living1 | bed1
    W([(ub, vs1), (uk1, vs1)], 0)                       # kitchen1 | dining1 open
    W([(uk1, vs1), (ubed1, vs1)], ti)                   # bath1 | dining1
    W([(ubed1, -3.6), (ubed1, vh)], td)                 # dining1/bath1 | balcony1

    labels = [
        (9.0, 6.5, 'living', 0), (7.0, 4.0, 'kitchen', 0), (7.5, -0.5, 'dining', 0),
        (11.6, 6.5, 'bedroom', 0), (11.5, -1.0, 'bedroom', 0),
        (11.0, 1.8, 'bathroom', 0), (11.0, 3.5, 'corridor', 0),
        (13.9, 1.8, 'storeroom', 0), (7.5, -2.5, 'balcony', 0),
        (17.5, 6.5, 'living', 1), (21.6, 6.5, 'bedroom', 1),
        (16.3, 1.6, 'kitchen', 1), (19.2, 1.6, 'bathroom', 1),
        (22.1, 3.5, 'storeroom', 1), (17.0, -1.0, 'dining', 1),
        (17.5, 3.5, 'corridor', 1), (21.6, -1.2, 'balcony', 1),
        (14.476, 3.5, 'corridor', None),
    ]
    doors = [
        (uL, 3.5, 0.95, 'entrance'), (uR, 3.5, 0.95, 'entrance'),
        (14.476, vB, 0.9, 'room'),
        (us, 3.5, 0.85, 'room'), (11.5, vB, 0.85, 'room'),
        (ubr, 1.8, 0.8, 'room'), (12.7, vb, 0.85, 'room'),
        (uL, 1.8, 0.8, 'room'), (7.5, vc0, 0.8, 'room'),
        (17.5, vB, 0.85, 'room'), (20.7, vB, 0.85, 'room'),
        (16.5, vh, 0.8, 'room'), (19.2, vh, 0.8, 'room'),
        (uh1, 3.5, 0.8, 'room'), (ubed1, -1.0, 0.8, 'room'),
    ]
    return walls, labels, doors

def analyze(P, verbose=True):
    walls, labels, doors = build(P)
    f = P['facade']
    outline = Polygon(OUTLINE)
    inner = outline.buffer(-f, join_style=2)
    core = Polygon(CORE_EXT, [CORE_HOLE])
    wp = []
    for w in walls:
        t = w['thickness'] if w['thickness'] > 0 else 0.002
        wp.append(LineString(w['path']).buffer(t / 2, cap_style=2, join_style=2))
    wu = unary_union(wp)
    free = inner.difference(core).difference(wu)
    polys = list(free.geoms) if isinstance(free, (MultiPolygon,)) else [free]
    res = []
    used = set()
    for (u, v, t, un) in labels:
        pt = Point(uv2xy(u, v))
        hit = None
        for i, p in enumerate(polys):
            if p.contains(pt):
                hit = i; break
        if hit is None:
            res.append((t, un, 0.0, 'NO SPACE'))
        else:
            used.add(hit)
            res.append((t, un, polys[hit].area, ''))
    tot = {0: 0.0, 1: 0.0}
    for t, un, a, note in res:
        if un is not None and t != 'balcony':
            tot[un] += a
    unused = [p.area for i, p in enumerate(polys) if i not in used and p.area > 0.05]
    if verbose:
        for t, un, a, note in res:
            print(f"  {str(un):>4} {t:<10} {a:7.2f} {note}")
        print(f"  unit0 net {tot[0]:.2f} (target 82), unit1 net {tot[1]:.2f} (target 70)")
        print(f"  unused pieces: {[round(a,2) for a in unused]}")
        print(f"  facade band area {outline.area - inner.area:.2f}, core {core.area:.2f}, walls {wu.area:.2f}")
    return tot, res, unused

if __name__ == '__main__':
    analyze(P)
