"""Plan definition in local (u,v) coordinates + wall/door/label generation."""
from frame import *
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union
import itertools, json

# ---- facade centrelines (nominal) ----
UL, UR = 0.15, 42.19
VL, VH_MID, VH_END = 0.15, 11.50, 12.78

# ---- parameters ----
P = dict(b1=14.00, vB=4.65, b2=28.05, vC=4.40)

# ---- stair collars (centreline rectangles) + thick bottom walls ----
def collar_walls():
    W = []
    # stair A  bbox u[6.07,8.44] v[8.34,12.57]
    W.append(([[5.97, 8.24], [8.50, 8.24], [8.50, 12.63], [5.97, 12.63], [5.97, 8.24]], 0.24))
    W.append(([[5.97, 8.16], [8.62, 8.16]], 0.40))          # bottom, absorbs shaft 0
    # stair B  bbox u[20.01,22.32] v[7.06,11.32]
    W.append(([[19.93, 6.96], [22.40, 6.96], [22.40, 11.40], [19.93, 11.40], [19.93, 6.96]], 0.24))
    W.append(([[19.85, 6.95], [22.48, 6.95]], 0.45))        # bottom, absorbs shafts 3,4,6
    # stair C  bbox u[33.88,36.29] v[8.32,12.55]
    W.append(([[33.82, 8.24], [36.37, 8.24], [36.37, 12.63], [33.82, 12.63], [33.82, 8.24]], 0.24))
    W.append(([[33.78, 8.12], [36.39, 8.12]], 0.40))        # bottom, absorbs shaft 9
    # isolated ducts, solid blocks (shaft 1 near stair A, shaft 7 near stair C)
    W.append(([[7.30, 7.09], [7.90, 7.09]], 0.34))
    W.append(([[34.49, 7.08], [35.04, 7.08]], 0.34))
    return W

# ---- cells: (u0,v0,u1,v1, unit, type, room-id) ----
def cells(P):
    b1, vB, b2, vC = P['b1'], P['vB'], P['b2'], P['vC']
    C = []
    a = C.append
    # unit 0
    a((UL, VL, 5.97, 4.65, 0, 'living', '0liv'))
    a((UL, 4.65, 3.55, 8.35, 0, 'bedroom', '0b1'))
    a((UL, 8.35, 3.55, VH_END, 0, 'bedroom', '0b2'))
    a((3.55, 4.65, 5.97, 7.05, 0, 'kitchen', '0kit'))
    a((3.55, 7.05, 5.97, 10.35, 0, 'corridor', '0hall'))
    a((3.55, 10.35, 5.97, VH_END, 0, 'bathroom', '0bath'))
    # unit 1
    a((5.97, VL, 8.57, 4.35, 1, 'bedroom', '1b3'))
    a((8.57, VL, 11.25, 4.35, 1, 'bedroom', '1b1'))
    a((11.25, VL, b1, 4.35, 1, 'bedroom', '1b2'))
    a((5.97, 4.35, b1, 5.55, 1, 'corridor', '1hall'))
    a((5.97, 5.55, 8.57, 8.16, 1, 'bathroom', '1bath'))
    a((8.57, 5.55, 10.65, 7.96, 1, 'kitchen', '1kit'))
    a((10.65, 5.55, b1, 7.96, 1, 'living', '1liv'))
    a((8.57, 7.96, b1, VH_END, 1, 'living', '1liv'))
    # unit 2
    a((b1, VL, 16.95, vB, 2, 'bedroom', '2b1'))
    a((16.95, VL, 19.91, vB, 2, 'bedroom', '2b2'))
    a((b1, vB, 17.55, VH_MID, 2, 'living', '2liv'))
    a((17.55, vB, 19.91, 6.85, 2, 'living', '2liv'))
    a((19.91, vB, 22.42, 6.95, 2, 'kitchen', '2kit'))
    a((17.55, 6.85, 19.91, 8.95, 2, 'bathroom', '2bath'))
    a((17.55, 8.95, 19.91, VH_MID, 2, 'corridor', '2hall'))
    # unit 3
    a((19.91, VL, 23.55, vB, 3, 'bedroom', '3b2'))
    a((23.55, VL, b2, vB, 3, 'living', '3liv'))
    a((22.42, vB, b2, 5.75, 3, 'corridor', '3gang'))
    a((22.42, 5.75, 24.65, 8.35, 3, 'kitchen', '3kit'))
    a((24.65, 5.75, b2, 7.85, 3, 'bathroom', '3bath'))
    a((22.42, 8.35, 24.65, VH_MID, 3, 'corridor', '3hall'))
    a((24.65, 7.85, b2, VH_MID, 3, 'bedroom', '3b1'))
    # unit 4
    a((b2, VL, 33.78, vC, 4, 'living', '4liv'))
    a((b2, vC, 30.95, 6.30, 4, 'bathroom', '4bath'))
    a((30.95, vC, 33.78, 6.30, 4, 'kitchen', '4kit'))
    a((b2, 6.30, 33.78, 7.50, 4, 'corridor', '4gang'))
    a((b2, 7.50, 30.95, VH_MID, 4, 'bedroom', '4b1'))
    a((30.95, 7.50, 33.78, VH_MID, 4, 'bedroom', '4b2'))
    a((33.78, vC, 36.39, 5.90, 4, 'storeroom', '4st'))
    a((33.78, 5.90, 36.39, 8.12, 4, 'corridor', '4gang'))
    # unit 5
    a((33.78, VL, 36.95, vC, 5, 'bedroom', '5b3'))
    a((36.95, VL, UR, vC, 5, 'living', '5liv'))
    a((36.39, vC, 38.05, 7.90, 5, 'kitchen', '5kit'))
    a((36.39, 7.90, 38.05, 10.90, 5, 'bathroom', '5bath'))
    a((38.05, vC, 39.15, 10.90, 5, 'corridor', '5gang'))
    a((36.39, 10.90, 39.15, VH_END, 5, 'corridor', '5gang'))
    a((39.15, vC, UR, 8.50, 5, 'bedroom', '5b1'))
    a((39.15, 8.50, UR, VH_END, 5, 'bedroom', '5b2'))
    return C

# open-plan separators (zero thickness), given as explicit segments
def open_edges(P):
    b1, vB, b2, vC = P['b1'], P['vB'], P['b2'], P['vC']
    return [
        (3.55, 4.65, 5.97, 4.65),      # u0 living | kitchen
        (10.65, 5.55, 10.65, 7.96),    # u1 kitchen | living
        (8.57, 7.96, 10.65, 7.96),     # u1 kitchen | living
        (19.91, vB, 19.91, 6.85),      # u2 living | kitchen
        (22.42, 8.35, 24.65, 8.35),    # u3 hall | kitchen
        (30.95, vC, 33.78, vC),        # u4 kitchen | living
        (36.95, vC, 38.05, vC),        # u5 kitchen | living
    ]

def build_walls(P):
    C = cells(P)
    rects = [(box(u0, v0, u1, v1), un, rid) for u0, v0, u1, v1, un, ty, rid in C]
    oe = [box(min(x0, x1) - 1e-6, min(y0, y1) - 1e-6, max(x0, x1) + 1e-6, max(y0, y1) + 1e-6)
          for x0, y0, x1, y1 in open_edges(P)]
    segs = {}
    for (r1, u1, id1), (r2, u2, id2) in itertools.combinations(rects, 2):
        if id1 == id2:
            continue
        inter = r1.boundary.intersection(r2.boundary)
        if inter.is_empty or inter.length < 0.02:
            continue
        parts = [inter] if inter.geom_type == 'LineString' else list(inter.geoms)
        for g in parts:
            if g.geom_type != 'LineString' or g.length < 0.02:
                continue
            (x0, y0), (x1, y1) = list(g.coords)[0], list(g.coords)[-1]
            if u1 != u2:
                th = 0.20
            elif any(b.contains(g) for b in oe):
                th = 0.0
            else:
                th = 0.12
            key = (round(min(x0, x1), 3), round(min(y0, y1), 3),
                   round(max(x0, x1), 3), round(max(y0, y1), 3), th)
            segs[key] = th
    walls = []
    for (x0, y0, x1, y1, th) in sorted(segs):
        walls.append(([[x0, y0], [x1, y1]], th))
    walls += collar_walls()
    return walls

# ---- doors: (u, v, orientation 'h'|'v', width, kind) ----
def doors(P):
    b1, vB, b2, vC = P['b1'], P['vB'], P['b2'], P['vC']
    D = [
        # unit 0
        (5.97, 9.00, 'v', 0.95, 'entrance'),
        (3.55, 9.40, 'v', 0.85, 'room'),
        (3.55, 7.70, 'v', 0.85, 'room'),
        (4.70, 10.35, 'h', 0.80, 'room'),
        (4.70, 7.05, 'h', 0.85, 'room'),
        # unit 1
        (8.50, 9.60, 'v', 0.95, 'entrance'),
        (12.00, 5.55, 'h', 0.85, 'room'),
        (9.90, 4.35, 'h', 0.85, 'room'),
        (12.60, 4.35, 'h', 0.85, 'room'),
        (7.20, 4.35, 'h', 0.85, 'room'),
        (7.20, 5.55, 'h', 0.80, 'room'),
        (9.60, 5.55, 'h', 0.85, 'room'),
        # unit 2
        (19.93, 10.00, 'v', 0.95, 'entrance'),
        (17.55, 10.00, 'v', 0.85, 'room'),
        (18.70, 8.95, 'h', 0.80, 'room'),
        (15.50, vB, 'h', 0.85, 'room'),
        (18.40, vB, 'h', 0.85, 'room'),
        # unit 3
        (22.40, 9.50, 'v', 0.95, 'entrance'),
        (24.65, 9.50, 'v', 0.85, 'room'),
        (23.50, 5.75, 'h', 0.85, 'room'),
        (26.00, 5.75, 'h', 0.80, 'room'),
        (22.90, vB, 'h', 0.85, 'room'),
        (26.00, vB, 'h', 0.85, 'room'),
        # unit 4
        (34.50, 8.12, 'h', 0.95, 'entrance'),
        (35.00, 5.90, 'h', 0.80, 'room'),
        (29.50, 7.50, 'h', 0.85, 'room'),
        (32.40, 7.50, 'h', 0.85, 'room'),
        (32.40, 6.30, 'h', 0.85, 'room'),
        (29.50, 6.30, 'h', 0.80, 'room'),
        # unit 5
        (36.37, 11.60, 'v', 0.95, 'entrance'),
        (39.15, 11.60, 'v', 0.85, 'room'),
        (39.15, 6.50, 'v', 0.85, 'room'),
        (38.05, 9.40, 'v', 0.80, 'room'),
        (38.05, 5.70, 'v', 0.85, 'room'),
        (36.95, 2.50, 'v', 0.85, 'room'),
    ]
    return D

# ---- labels: (u, v, unit, type) ----
def labels(P):
    b1, vB, b2, vC = P['b1'], P['vB'], P['b2'], P['vC']
    L = [
        (2.80, 2.40, 0, 'living'), (1.70, 6.50, 0, 'bedroom'), (1.70, 10.50, 0, 'bedroom'),
        (4.80, 5.80, 0, 'kitchen'), (4.80, 8.70, 0, 'corridor'), (4.80, 11.50, 0, 'bathroom'),
        (7.20, 2.30, 1, 'bedroom'), (9.90, 2.30, 1, 'bedroom'), (12.60, 2.30, 1, 'bedroom'),
        (10.00, 4.95, 1, 'corridor'), (7.00, 6.60, 1, 'bathroom'), (9.60, 6.70, 1, 'kitchen'),
        (12.00, 9.50, 1, 'living'),
        (15.50, 2.40, 2, 'bedroom'), (18.40, 2.40, 2, 'bedroom'), (15.80, 8.00, 2, 'living'),
        (21.20, 5.70, 2, 'kitchen'), (18.70, 7.90, 2, 'bathroom'), (18.70, 10.20, 2, 'corridor'),
        (21.70, 2.40, 3, 'bedroom'), (25.80, 2.40, 3, 'living'), (25.00, 5.05, 3, 'corridor'),
        (23.50, 7.00, 3, 'kitchen'), (26.30, 6.70, 3, 'bathroom'), (23.50, 9.90, 3, 'corridor'),
        (26.30, 9.60, 3, 'bedroom'),
        (30.80, 2.40, 4, 'living'), (29.40, 5.40, 4, 'bathroom'), (32.30, 5.40, 4, 'kitchen'),
        (30.80, 6.90, 4, 'corridor'), (29.40, 9.50, 4, 'bedroom'), (32.30, 9.50, 4, 'bedroom'),
        (35.00, 5.20, 4, 'storeroom'),
        (35.30, 2.40, 5, 'bedroom'), (39.50, 2.40, 5, 'living'), (37.20, 6.20, 5, 'kitchen'),
        (37.20, 9.40, 5, 'bathroom'), (38.60, 10.00, 5, 'corridor'),
        (40.60, 6.50, 5, 'bedroom'), (40.60, 10.50, 5, 'bedroom'),
    ]
    return L
