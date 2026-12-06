import json, math, sys
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import floor, frame, render

F = 0.3          # facade
TD = 0.2         # demising / core wall
TI = 0.1         # internal partition

# tunables
VB = 21.43       # unit1 / unit3 boundary (v)
VC3 = 29.62      # corridor C3 south edge (v)
UV0E = 11.00     # V0 east edge
VV0S = 9.15      # V0 south edge
UL2W = -0.85     # L2 west edge (facade)

walls = []
labels = []
doors = []


def W(pts, t):
    walls.append(frame.wall_uv(pts, t))


def L(u, v, typ, unit=None):
    labels.append(frame.label_uv(u, v, typ, unit))


def D(u, v, width, kind):
    doors.append(frame.door_uv(u, v, width, kind))


def core_ring(idx, t):
    c = floor.CORES[idx]
    outer = c.buffer(t / 2.0, join_style=2)
    ring = LineString(outer.exterior.coords)
    clipped = ring.intersection(floor.OUTLINE.buffer(-0.18, join_style=2))
    parts = clipped.geoms if clipped.geom_type == 'MultiLineString' else [clipped]
    for p in parts:
        if p.length < 0.05:
            continue
        walls.append({'path': [frame.r2(q) for q in p.coords], 'thickness': t})


# ---------------- cores ----------------
core_ring(0, TD)   # staircase 1 (north)
core_ring(2, TD)   # staircase 2 (south)
core_ring(1, 0.12)  # shaft

# ---------------- public: V0 (vestibule south of stair 2) ----------------
W([(4.61, VV0S), (4.61, 13.99)], TD)
W([(4.61, VV0S), (UV0E, VV0S)], TD)
W([(UV0E, VV0S), (UV0E, 11.55)], TD)
W([(0.91, 11.77), (4.61, 11.77)], TD)
L(7.0, 10.6, 'corridor')
D(7.0, 11.55, 1.0, 'room')          # V0 -> stair 2
D(5.28, VV0S, 0.95, 'entrance')       # V0 -> unit 0

# ---------------- public: L2 (landing west of stair 2) ----------------
W([(-0.85, 14.09), (10.96, 14.09)], TD)
L(1.5, 12.9, 'corridor')
D(4.61, 12.9, 1.0, 'room')          # L2 -> stair 2
D(3.6, 14.09, 1.0, 'entrance')      # L2 -> unit 1

# ---------------- public: C3 (corridor south of stair 1) ----------------
W([(0.41, VC3), (10.02, VC3)], TD)
W([(0.41, VC3), (0.41, 33.30)], TD)
L(5.0, 30.2, 'corridor')
D(7.0, 30.82, 1.0, 'room')          # C3 -> stair 1
D(2.3, VC3, 1.0, 'entrance')        # C3 -> unit 3

# ---------------- public: L1 (landing west of stair 1) ----------------
W([(-3.84, 30.92), (0.41, 30.92)], TD)
W([(-5.05, 33.30), (0.41, 33.30)], TD)
L(-2.0, 32.0, 'corridor')
D(0.41, 32.0, 1.0, 'room')          # L1 -> stair 1
D(-2.0, 33.30, 1.0, 'entrance')     # L1 -> unit 2

# ---------------- unit 0 (south, 4.5) ----------------
W([(3.40, 0.30), (3.40, 5.00)], TI)
W([(0.30, 5.00), (5.91, 5.00)], TI)
W([(4.61, 6.30), (4.61, VV0S)], TI)
W([(0.91, 6.30), (4.61, 6.30)], TI)
W([(0.91, 7.90), (4.61, 7.90)], TI)
W([(5.91, 0.30), (5.91, VV0S)], TI)
W([(5.91, 4.40), (12.91, 4.40)], 0.0)
W([(5.91, 6.25), (7.81, 6.25)], TI)
W([(5.91, 7.55), (7.81, 7.55)], TI)
W([(7.81, 6.25), (7.81, VV0S)], TI)
L(1.8, 2.5, 'bedroom', 0)
L(4.6, 2.5, 'bedroom', 0)
L(5.25, 7.5, 'corridor', 0)
L(2.5, 7.2, 'bathroom', 0)
L(2.5, 9.8, 'bedroom', 0)
L(6.8, 6.9, 'storeroom', 0)
L(6.8, 8.3, 'bathroom', 0)
L(10.5, 5.5, 'living', 0)
L(10.0, 3.3, 'kitchen', 0)
D(2.0, 5.00, 0.8, 'room')
D(4.0, 5.00, 0.8, 'room')
D(4.61, 7.2, 0.8, 'room')
D(4.61, 8.50, 0.9, 'room')
D(5.91, 5.5, 0.9, 'room')
D(5.91, 6.9, 0.8, 'room')
D(5.91, 8.3, 0.8, 'room')

# ---------------- unit 1 (middle lower, 3.5) ----------------
W([(3.0, 14.19), (3.0, VB)], TI)
W([(4.2, 14.19), (4.2, VB)], TI)
W([(-0.85, 15.5), (3.0, 15.5)], TI)
W([(-1.04, 17.3), (3.0, 17.3)], TI)
W([(4.2, 18.0), (7.4, 18.0)], 0.0)
W([(7.4, 18.0), (10.96, 18.0)], TI)
W([(7.4, 18.0), (7.4, VB)], TI)
W([(-1.04, VB), (10.96, VB)], TD)
L(3.6, 17.5, 'corridor', 1)
L(1.0, 14.8, 'storeroom', 1)
L(1.0, 16.4, 'bathroom', 1)
L(1.0, 19.5, 'bedroom', 1)
L(7.5, 16.0, 'living', 1)
L(5.5, 19.8, 'kitchen', 1)
L(9.2, 19.8, 'bedroom', 1)
D(3.0, 14.8, 0.8, 'room')
D(3.0, 16.4, 0.8, 'room')
D(3.0, 19.0, 0.8, 'room')
D(4.2, 16.0, 0.9, 'room')
D(9.0, 18.0, 0.8, 'room')

# ---------------- unit 3 (middle upper, 4.5) ----------------
W([(1.6, VB), (1.6, VC3)], TI)
W([(3.0, VB), (3.0, VC3)], TI)
W([(-1.94, 24.88), (1.6, 24.88)], TI)
W([(-3.72, 27.2), (1.6, 27.2)], TI)
W([(-3.84, VC3), (0.41, VC3)], TD)
W([(3.0, 25.5), (10.05, 25.5)], TI)
W([(6.0, VB), (6.0, 25.5)], TI)
W([(3.0, 23.5), (6.0, 23.5)], TI)
L(2.3, 28.5, 'corridor', 3)
L(-1.5, 28.5, 'kitchen', 3)
L(-1.5, 30.2, 'storeroom', 3)
L(-1.5, 26.0, 'bedroom', 3)
L(-0.5, 23.0, 'bedroom', 3)
L(7.0, 27.5, 'living', 3)
L(8.0, 23.5, 'bedroom', 3)
L(4.5, 24.5, 'bathroom', 3)
L(4.5, 22.5, 'bathroom', 3)
D(1.6, 28.4, 0.9, 'room')
D(1.6, 26.0, 0.8, 'room')
D(1.6, 23.0, 0.8, 'room')
D(3.0, 27.5, 0.9, 'room')
D(3.0, 24.5, 0.8, 'room')
D(3.0, 22.5, 0.8, 'room')
D(-1.5, VC3, 0.8, 'room')
D(8.0, 25.5, 0.8, 'room')

# ---------------- unit 2 (north, 3.5) ----------------
W([(-2.7, 33.30), (-2.7, 37.0)], TI)
W([(-1.3, 33.30), (-1.3, 37.0)], TI)
W([(-5.05, 37.0), (6.80, 37.0)], TI)
W([(-0.5, 37.0), (-0.5, 40.39)], TI)
W([(3.5, 37.0), (3.5, 40.39)], TI)
W([(5.3, 37.0), (5.3, 40.39)], TI)
L(-2.0, 35.0, 'corridor', 2)
L(-4.0, 35.0, 'kitchen', 2)
L(2.5, 35.0, 'living', 2)
L(-3.0, 38.8, 'bedroom', 2)
L(1.5, 38.8, 'bedroom', 2)
L(4.4, 38.8, 'bathroom', 2)
L(6.0, 38.8, 'storeroom', 2)
D(-2.7, 35.0, 0.8, 'room')
D(-1.3, 35.0, 0.9, 'room')
D(-2.0, 37.0, 0.8, 'room')
D(1.5, 37.0, 0.8, 'room')
D(4.4, 37.0, 0.8, 'room')
D(6.0, 37.0, 0.8, 'room')

def finish_walls(ws, facade):
    """extend ends that run into the facade band, clip everything to the outline"""
    inner = floor.usable(facade)
    out = []
    for w in ws:
        pts = [tuple(p) for p in w['path']]
        closed = pts[0] == pts[-1]
        if not closed and len(pts) >= 2:
            for end in (0, -1):
                a, b = (pts[0], pts[1]) if end == 0 else (pts[-1], pts[-2])
                dx, dy = a[0] - b[0], a[1] - b[1]
                n = math.hypot(dx, dy)
                if n == 0:
                    continue
                dx, dy = dx / n, dy / n
                probe = Point(a[0] + dx * 0.3, a[1] + dy * 0.3)
                ext = 0.6 if not inner.contains(probe) else 0.08
                pts[end] = (a[0] + dx * ext, a[1] + dy * ext)
        ls = LineString(pts)
        clipped = ls.intersection(floor.OUTLINE.buffer(-0.18, join_style=2))
        parts = clipped.geoms if clipped.geom_type == 'MultiLineString' else [clipped]
        for p in parts:
            if p.geom_type != 'LineString' or p.length < 0.02:
                continue
            out.append({'path': [frame.r2(q) for q in p.coords], 'thickness': w['thickness']})
    return out


walls = finish_walls(walls, F)
layout = {'facade': F, 'walls': walls, 'labels': labels, 'doors': doors}

if __name__ == '__main__':
    fs, assigned, ua, probs = floor.evaluate(layout)
    print()
    msgs = floor.connectivity(layout, fs, assigned)
    render.render(layout, fs, assigned, '/home/agent/work/layout.png', scale=20)
    json.dump(layout, open('/home/agent/work/layout.json', 'w'))
    print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
