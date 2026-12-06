import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import outline, cores, to_uv, to_xy, INP

FAC = 0.3
# parameters (uv frame)
b1 = 14.12         # unit1 / unit3 demising
b2 = 28.25         # unit4 / unit5 demising
s1L, s1R, s1B = 6.072, 8.44, 8.34     # stair1
s2L, s2R, s2B = 20.008, 22.32, 7.06   # stair2
s3L, s3R, s3B = 33.877, 36.28, 8.32   # stair3
uR = 42.04
vBot = 0.0
split1 = 0.3       # unit0 living ext / unit1 bed3
split2 = 4.0       # unit3 dining / unit4 bath

walls = []   # (path_uv, thickness)
doors = []   # (at_uv, width, kind)
labels = []  # (at_uv, type, unit|None)

def W(path, t):
    walls.append((path, t))

def D(at, w, k):
    doors.append((at, w, k))

def L(at, t, u=None):
    labels.append((at, t, u))

def seg(u0, v0, u1, v1, t):
    W([[u0, v0], [u1, v1]], t)

# ---------------- demising + core walls ----------------
# stair1 (side walls offset outward so core stays clear)
seg(5.997, s1B, 5.997, 12.75, 0.15)                 # left (unit0)
W([[8.514, 8.354], [8.500, 11.47], [8.484, 12.75]], 0.15)  # right (unit1)
seg(s1L, s1B, s1R, s1B, 0.10)                    # bottom
# stair2
seg(19.933, 7.061, 19.933, 11.5, 0.15)
seg(22.395, 7.07, 22.395, 11.5, 0.15)
seg(s2L, s2B, s2R, s2B, 0.10)
# stair3
W([[33.802, 8.32], [33.839, 11.524], [33.857, 12.75]], 0.15)
W([[36.339, 8.326], [36.367, 12.75]], 0.15)
seg(s3L, s3B, s3R, s3B, 0.10)

# unit0 / unit1
seg(s1L, vBot, s1L, s1B, 0.20)
# unit1 / unit3
seg(b1, vBot, b1, 11.5, 0.20)
# unit3 / unit4
seg(s2L, split2, s2L, 6.55, 0.20)
seg(19.82, 6.55, s2L, 6.55, 0.10)
seg(19.82, 6.55, 19.82, s2B, 0.10)
seg(s2R, vBot, s2R, split2, 0.20)
seg(s2L, split2, s2R, split2, 0.20)
# unit4 / unit5
seg(b2, vBot, b2, 11.5, 0.20)
# unit5 / unit2
seg(s3R, vBot, s3R, s3B, 0.20)

# ---------------- unit 0 (67, 3.5) ----------------
seg(0.0, 4.4, s1L, 4.4, 0.10)
seg(4.3, 4.4, 4.3, 7.6, 0.10)
seg(0.0, 7.6, s1L, 7.6, 0.10)
seg(2.2, 7.6, 2.2, 9.9, 0.10)
seg(0.0, 9.9, s1L, 9.9, 0.10)
W([[0.0, 2.6], [2.3, 2.6], [2.3, 4.4]], 0.0)
L([4.2, 1.6], 'living', 0)
L([1.2, 3.5], 'kitchen', 0)
L([2.2, 6.0], 'bedroom', 0)
L([5.2, 6.0], 'bathroom', 0)
L([4.2, 8.7], 'corridor', 0)
L([1.2, 8.7], 'storeroom', 0)
L([3.0, 11.2], 'bedroom', 0)
D([5.997, 9.3], 0.95, 'entrance')
D([4.5, 7.6], 0.85, 'room')
D([3.2, 7.6], 0.85, 'room')
D([5.2, 7.6], 0.75, 'room')
D([2.2, 8.7], 0.75, 'room')
D([4.0, 9.9], 0.85, 'room')

# ---------------- unit 1 (74, 4.5) ----------------
seg(s1R, vBot, s1R, s1B, 0.10)        # strip / main
seg(s1L, 5.5, s1R, 5.5, 0.10)         # bed3 / store2
seg(s1L, 6.9, s1R, 6.9, 0.10)         # store2 / duct store
seg(8.44, 3.8, b1, 3.8, 0.10)         # living / hall+bed1
seg(10.55, 3.8, 10.55, 11.5, 0.10)    # hall / beds
seg(10.55, 7.5, b1, 7.5, 0.10)
seg(8.44, 9.3, 10.55, 9.3, 0.10)      # hall / bath
seg(12.0, 0.0, 12.0, 3.8, 0.0)        # open kitchen
seg(12.0, 2.6, b1, 2.6, 0.0)          # open dining
L([10.2, 1.9], 'living', 1)
L([13.1, 1.3], 'kitchen', 1)
L([13.1, 3.2], 'dining', 1)
L([7.2, 3.0], 'bedroom', 1)
L([7.2, 6.2], 'storeroom', 1)
L([6.3, 7.5], 'storeroom', 1)
L([9.3, 6.4], 'corridor', 1)
L([9.3, 10.4], 'bathroom', 1)
L([12.2, 5.6], 'bedroom', 1)
L([12.2, 9.4], 'bedroom', 1)
D([8.512, 8.8], 0.95, 'entrance')
D([9.3, 3.8], 0.85, 'room')
D([10.55, 5.5], 0.85, 'room')
D([10.55, 8.8], 0.85, 'room')
D([9.3, 9.3], 0.75, 'room')
D([8.44, 7.6], 0.75, 'room')
D([8.44, 6.2], 0.75, 'room')
D([8.44, 3.0], 0.85, 'room')

# ---------------- unit 3 (67, 3.5) ----------------
seg(b1, 4.0, s2L, 4.0, 0.10)
seg(18.2, 4.0, 18.2, 7.2, 0.10)
seg(b1, 7.2, s2L, 7.2, 0.10)
seg(16.0, 7.2, 16.0, 9.0, 0.10)
seg(b1, 9.0, s2L, 9.0, 0.10)
seg(s2L, 0.0, s2L, split2, 0.0)       # open dining/kitchen
seg(s2L, 2.2, s2R, 2.2, 0.0)
L([17.0, 2.0], 'living', 3)
L([21.2, 1.1], 'kitchen', 3)
L([21.2, 3.1], 'dining', 3)
L([16.0, 5.6], 'bedroom', 3)
L([19.1, 5.6], 'bathroom', 3)
L([18.0, 8.1], 'corridor', 3)
L([15.0, 8.1], 'storeroom', 3)
L([17.0, 10.2], 'bedroom', 3)
D([19.933, 8.0], 0.95, 'entrance')
D([18.0, 7.2], 0.85, 'room')
D([17.0, 7.2], 0.85, 'room')
D([19.2, 7.2], 0.75, 'room')
D([16.0, 8.1], 0.75, 'room')
D([17.0, 9.0], 0.85, 'room')

# ---------------- unit 4 (66, 3.5) ----------------
seg(22.5, 4.0, 22.5, 7.06, 0.10)      # bath / hall
seg(22.32, 4.0, 22.5, 4.0, 0.10)      # bath / living seal
seg(22.32, 7.06, 22.5, 7.06, 0.10)
seg(22.32, 4.3, b2, 4.3, 0.10)        # living / hall+bed1
seg(23.8, 4.3, 23.8, 11.5, 0.10)      # hall / beds
seg(23.8, 7.6, b2, 7.6, 0.10)
W([[26.0, 0.0], [26.0, 2.4], [b2, 2.4]], 0.0)   # open kitchen
L([24.2, 2.2], 'living', 4)
L([27.1, 1.2], 'kitchen', 4)
L([21.2, 5.4], 'bathroom', 4)
L([23.0, 8.8], 'corridor', 4)
L([25.9, 5.9], 'bedroom', 4)
L([25.9, 9.5], 'bedroom', 4)
D([22.395, 8.0], 0.95, 'entrance')
D([23.0, 4.3], 0.85, 'room')
D([22.5, 5.5], 0.75, 'room')
D([23.8, 6.0], 0.85, 'room')
D([23.8, 9.0], 0.85, 'room')

# ---------------- unit 5 (74, 4.5) ----------------
seg(b2, 4.6, 33.0, 4.6, 0.10)         # living / bed3+bath
seg(31.4, 4.6, 31.4, 8.32, 0.10)      # bed3 / bath+hall
seg(31.4, 7.4, 33.0, 7.4, 0.10)       # bath / hall ext
seg(31.6, 8.32, 31.6, 11.5, 0.10)     # bed2 / hall
seg(28.1, 8.32, 31.6, 8.32, 0.10)
seg(33.0, 0.0, 33.0, 2.6, 0.0)        # open kitchen
seg(33.0, 2.6, 33.0, 7.4, 0.10)       # living|bath / bed1
seg(33.0, 2.6, 36.28, 2.6, 0.10)      # kitchen / bed1
seg(33.0, 6.6, 36.28, 6.6, 0.10)      # bed1 / duct store+hall
seg(33.877, 6.6, 33.877, 8.32, 0.10)  # hall ext / duct store
L([30.5, 2.4], 'living', 5)
L([34.6, 1.3], 'kitchen', 5)
L([34.6, 4.6], 'bedroom', 5)
L([29.7, 6.4], 'bedroom', 5)
L([32.6, 5.9], 'bathroom', 5)
L([32.7, 9.8], 'corridor', 5)
L([29.8, 9.8], 'bedroom', 5)
L([34.3, 7.6], 'storeroom', 5)
D([33.813, 9.3], 0.95, 'entrance')
D([32.6, 7.4], 0.75, 'room')
D([31.4, 7.8], 0.85, 'room')
D([31.6, 9.5], 0.85, 'room')
D([33.877, 7.8], 0.75, 'room')
D([33.0, 3.8], 0.85, 'room')

# ---------------- unit 2 (65, 3.5) ----------------
seg(36.28, 4.4, uR, 4.4, 0.10)
seg(39.9, 4.4, 39.9, 7.6, 0.10)
seg(36.28, 7.6, uR, 7.6, 0.10)
seg(40.0, 7.6, 40.0, 9.9, 0.10)
seg(36.28, 9.9, uR, 9.9, 0.10)
W([[40.0, 4.4], [40.0, 2.6], [uR, 2.6]], 0.0)
L([38.2, 2.2], 'living', 2)
L([41.0, 3.5], 'kitchen', 2)
L([38.0, 6.0], 'bedroom', 2)
L([41.0, 6.0], 'bathroom', 2)
L([38.0, 8.7], 'corridor', 2)
L([41.0, 8.7], 'storeroom', 2)
L([39.0, 11.2], 'bedroom', 2)
D([36.346, 9.3], 0.95, 'entrance')
D([38.0, 7.6], 0.85, 'room')
D([41.0, 7.6], 0.75, 'room')
D([40.0, 8.7], 0.75, 'room')
D([38.0, 9.9], 0.85, 'room')

# ---------------- shaft enclosure rings ----------------
def ring(u0, v0, u1, v1, t=0.10, top_open=False):
    if top_open:
        W([[u0, v1], [u0, v0], [u1, v0], [u1, v1]], t)
    else:
        W([[u0, v0], [u1, v0], [u1, v1], [u0, v1], [u0, v0]], t)

ring(6.45, 7.96, 7.23, 8.34, top_open=True)    # sh1a
ring(7.29, 6.95, 7.90, 7.23)                   # sh1b
ring(21.56, 6.73, 22.48, 6.97)                 # sh2a
ring(19.86, 6.73, 20.78, 6.97)                 # sh2b
ring(20.76, 6.70, 21.57, 7.06, top_open=True)  # sh2c
ring(34.47, 6.94, 35.05, 7.23)                 # sh3a
ring(35.06, 7.95, 35.92, 8.32, top_open=True)  # sh3b

# ---------------- evaluation ----------------
facade_band = outline.difference(outline.buffer(-FAC))
core_union = unary_union([p for _, p in cores])

def wall_buf(t):
    return unary_union([LineString(p).buffer(t / 2, cap_style=2) for p, tt in walls if tt > 0 for t in [tt]])

wb = wall_buf(0)
half_buf = unary_union([LineString(p).buffer(tt / 2, cap_style=2) for p, tt in walls if tt > 0])
full_buf = unary_union([LineString(p).buffer(tt, cap_style=2) for p, tt in walls if tt > 0])

unit_boxes = {
    0: [box(0, 0, s1L, 13)],
    1: [box(s1R, 0, b1, 13), box(s1L, vBot, s1R, s1B)],
    3: [box(b1, 0, s2L, 13), box(s2L, 0, s2R, split2)],
    4: [box(s2R, 0, b2, 13), box(s2L, split2, 22.5, s2B), box(19.82, 6.55, s2L, s2B)],
    5: [box(b2, 0, s3L, 13), box(s3L, 0, s3R, s3B)],
    2: [box(s3R, 0, 42.4, 13)],
}
targets = {p['unit_index']: p['net_area'] for p in INP['programme']}
print('unit nets:')
tot = 0
unit_polys = {}
for u, boxes in unit_boxes.items():
    poly = unary_union(boxes).intersection(outline).difference(core_union)
    unit_polys[u] = poly
    net = poly.difference(facade_band).difference(half_buf).area
    tot += net
    print(f'  unit {u}: net {net:.2f}  target {targets[u]}  dev {net-targets[u]:+.2f}')
print('total net', round(tot, 2), 'target', sum(targets.values()))

# coverage
covered = unary_union(list(unit_polys.values()) + [core_union, facade_band, full_buf])
cov = covered.intersection(outline).area / outline.area
print('coverage', round(cov * 100, 2), '%')

# wall thickness limit
assert all(tt <= 0.45 for _, tt in walls) and FAC <= 0.45

# labels clear of walls/facade
for at, t, u in labels:
    p = Point(at)
    if not outline.contains(p):
        print('LABEL outside outline', at, t, u)
    if facade_band.contains(p) or half_buf.contains(p):
        print('LABEL in wall band', at, t, u)
    if core_union.contains(p):
        print('LABEL in core', at, t, u)

# doors on wall centrelines
for at, w, k in doors:
    p = Point(at)
    ok = any(LineString(path).distance(p) < 0.02 for path, tt in walls)
    if not ok:
        print('DOOR not on wall', at, k)

# shaft clearance: walls must not cover cores
for t, cp in cores:
    inter = cp.intersection(half_buf)
    if inter.area > 0.02:
        print('WALL covers core', t, round(inter.area, 4))

json.dump({'walls': walls, 'doors': doors, 'labels': labels}, open('/home/agent/work/design_uv.json', 'w'))
