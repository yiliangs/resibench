import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, split
from geom import OUTLINE, CORES, to_uv, to_xy, CA, SA, INPUT

FAC = 0.3
W = []; L = []; D = []
def wall(pts, t): W.append((pts, t))
def lab(u, v, ty, un=None): L.append(((u, v), ty, un))
def door(u, v, w, k): D.append(((u, v), w, k))

# ---------------- public corridor ----------------
lab(6.2, 15.2, 'corridor')
lab(9.0, 17.5, 'corridor')
lab(7.6, 16.2, 'corridor')
wall([(5.6, 13.49), (5.6, 18.14)], 0.2)
wall([(6.8, 13.49), (6.8, 15.48)], 0.15)
wall([(6.8, 15.48), (8.56, 15.48)], 0.15)
wall([(8.56, 15.48), (8.56, 16.01)], 0.15)
wall([(6.8, 16.94), (8.59, 16.94)], 0.15)
wall([(8.59, 16.01), (8.59, 16.94)], 0.15)
wall([(9.79, 16.01), (13.11, 16.01)], 0.2)
wall([(13.11, 16.01), (13.11, 18.14)], 0.2)
wall([(5.6, 18.14), (13.11, 18.14)], 0.2)
wall([(6.9, 14.09), (8.39, 14.09)], 0.15)
wall([(6.9, 14.09), (6.9, 15.48)], 0.15)
wall([(8.39, 14.09), (8.39, 15.48)], 0.15)
wall([(8.56, 13.49), (13.11, 13.49)], 0.2)
wall([(13.11, 13.49), (13.11, 16.01)], 0.2)
wall([(8.56, 13.49), (8.56, 16.94)], 0.15)

# ---------------- unit 0 (2.5 rooms) ----------------
wall([(5.6, 2.0), (5.6, 16.94)], 0.2)
wall([(0.0, 16.94), (5.6, 16.94)], 0.2)
wall([(0.0, 7.8), (5.6, 7.8)], 0.12)
wall([(0.0, 10.6), (4.4, 10.6)], 0.12)
wall([(4.4, 7.8), (4.4, 12.6)], 0.12)
wall([(0.0, 12.6), (5.6, 12.6)], 0.12)
lab(3.4, 5.0, 'bedroom', 0)
lab(3.0, 9.2, 'kitchen', 0)
lab(5.0, 10.0, 'corridor', 0)
lab(3.0, 11.6, 'bathroom', 0)
lab(2.6, 14.8, 'living', 0)
door(5.6, 14.8, 0.95, 'entrance')
door(5.0, 12.6, 0.85, 'room')
door(4.4, 9.2, 0.85, 'room')
door(4.4, 11.6, 0.8, 'room')
door(5.0, 7.8, 0.85, 'room')

# ---------------- unit 2 (3.5 rooms) ----------------
wall([(5.6, 13.49), (6.8, 13.49)], 0.2)
wall([(6.8, 13.49), (6.8, 14.09)], 0.15)
wall([(8.39, 13.49), (8.56, 13.49)], 0.15)
wall([(9.4, 2.0), (9.4, 7.6)], 0.12)        # bedA | living
wall([(5.6, 7.6), (9.4, 7.6)], 0.12)        # bedA | hall/kitchen
wall([(7.4, 7.6), (7.4, 10.6)], 0.12)       # hall | kitchen
wall([(9.4, 7.6), (9.4, 10.6)], 0.12)       # kitchen | hall pocket
wall([(5.6, 10.6), (9.4, 10.6)], 0.12)      # hall/kitchen | north hall
wall([(7.4, 10.6), (7.4, 12.6)], 0.12)      # bath | north hall
wall([(5.6, 12.6), (7.4, 12.6)], 0.12)      # bath | entry hall
wall([(10.8, 8.6), (10.8, 13.49)], 0.12)    # hall/storage | bedB
wall([(9.4, 8.6), (14.5, 8.6)], 0.12)       # living | bedB/hall
wall([(9.4, 10.6), (10.8, 10.6)], 0.12)     # hall pocket | storage
wall([(9.4, 10.6), (9.4, 13.49)], 0.12)     # north hall | storage
# shaft2 ring
wall([(6.18, 11.24), (7.14, 11.24)], 0.15)
wall([(6.18, 11.39), (7.14, 11.39)], 0.15)
wall([(6.18, 11.24), (6.18, 11.39)], 0.15)
wall([(7.14, 11.24), (7.14, 11.39)], 0.15)
# shaft4 ring (u9.03-9.17 v6.14-6.55) inside bedroomA
wall([(9.03, 6.14), (9.17, 6.14)], 0.15)
wall([(9.03, 6.55), (9.17, 6.55)], 0.15)
wall([(9.03, 6.14), (9.03, 6.55)], 0.15)
wall([(9.17, 6.14), (9.17, 6.55)], 0.15)
lab(7.5, 4.8, 'bedroom', 2)
lab(11.8, 5.5, 'living', 2)
lab(12.4, 11.0, 'bedroom', 2)
lab(8.4, 9.0, 'kitchen', 2)
lab(6.2, 11.0, 'bathroom', 2)
lab(10.1, 12.0, 'storeroom', 2)
lab(8.4, 12.0, 'corridor', 2)
lab(6.4, 9.0, 'corridor', 2)
lab(10.1, 9.6, 'corridor', 2)
door(6.2, 13.49, 0.95, 'entrance')
door(6.5, 7.6, 0.85, 'room')      # hall west -> bedA
door(7.4, 9.0, 0.85, 'room')      # hall west -> kitchen
door(9.4, 9.6, 0.9, 'room')       # kitchen -> hall pocket -> living
door(10.0, 8.6, 0.9, 'room')      # hall pocket -> living
door(10.8, 11.0, 0.85, 'room')    # storage -> bedB
door(6.5, 10.6, 0.8, 'room')      # hall west -> bath
door(10.1, 10.6, 0.8, 'room')     # storage -> hall pocket
door(9.4, 12.0, 0.8, 'room')      # north hall -> storage

# ---------------- unit 1 (4.5 rooms) ----------------
wall([(13.11, 18.14), (14.5, 18.14)], 0.2)
wall([(6.0, 18.14), (6.0, 23.4)], 0.12)      # living | kitchen
wall([(8.3, 18.14), (8.3, 20.6)], 0.12)      # kitchen | hall NS
wall([(8.3, 20.6), (8.3, 21.0)], 0.0)        # hall NS | hall EW open
wall([(8.3, 21.0), (8.3, 22.2)], 0.12)      # hall NS | wc
wall([(8.3, 22.2), (8.3, 24.4)], 0.12)      # hall NS | bath
wall([(6.0, 24.4), (11.0, 24.4)], 0.12)      # hall | bedroom3
wall([(11.0, 18.14), (11.0, 26.9)], 0.12)    # east rooms
wall([(11.0, 22.2), (14.5, 22.2)], 0.12)     # bed1 | bed2
wall([(6.0, 20.6), (8.3, 20.6)], 0.12)      # kitchen | hall EW west
wall([(8.3, 21.0), (9.9, 21.0)], 0.12)      # hall NS | wc
wall([(8.3, 22.2), (9.9, 22.2)], 0.12)      # wc | bath
wall([(9.9, 20.6), (9.9, 22.2)], 0.12)      # hall EW | wc/east
wall([(10.0, 22.2), (10.0, 24.4)], 0.12)     # bath | hall upper
wall([(0.0, 23.4), (6.0, 23.4)], 0.0)        # living | dining open
wall([(6.0, 23.4), (6.0, 28.8)], 0.12)       # dining | bedroom3
wall([(6.0, 20.6), (6.0, 24.4)], 0.12)       # living/dining | hall west
# shaft1 ring (inside kitchen)
wall([(6.16, 19.57), (8.12, 19.57)], 0.15)
wall([(6.16, 19.79), (8.12, 19.79)], 0.15)
wall([(6.16, 19.57), (6.16, 19.79)], 0.15)
wall([(8.12, 19.57), (8.12, 19.79)], 0.15)
# shaft3 ring (inside bath)
wall([(9.17, 22.93), (9.34, 22.93)], 0.15)
wall([(9.17, 23.37), (9.34, 23.37)], 0.15)
wall([(9.17, 22.93), (9.17, 23.37)], 0.15)
wall([(9.34, 22.93), (9.34, 23.37)], 0.15)
lab(3.0, 20.5, 'living', 1)
lab(3.0, 25.0, 'dining', 1)
lab(9.1, 19.5, 'corridor', 1)     # hall NS
lab(10.4, 21.4, 'corridor', 1)    # hall EW / upper
lab(7.0, 22.5, 'corridor', 1)     # hall west
lab(7.1, 19.0, 'kitchen', 1)
lab(9.1, 21.6, 'bathroom', 1)     # wc
lab(12.5, 20.0, 'bedroom', 1)
lab(12.5, 24.5, 'bedroom', 1)
lab(8.5, 25.5, 'bedroom', 1)
lab(9.0, 23.5, 'bathroom', 1)
door(9.1, 18.14, 0.95, 'entrance')
door(6.0, 19.3, 0.9, 'room')      # living -> kitchen
door(8.3, 19.3, 0.85, 'room')     # kitchen -> hall NS
door(9.1, 21.0, 0.8, 'room')      # hall NS -> wc
door(11.0, 21.4, 0.85, 'room')    # hall EW -> bed1
door(11.0, 23.0, 0.85, 'room')    # hall upper -> bed2
door(7.5, 24.4, 0.85, 'room')     # hall -> bed3
door(10.0, 23.5, 0.8, 'room')     # hall upper -> bath
door(6.0, 22.0, 0.9, 'room')      # living -> hall west

def build():
    facade_band = OUTLINE.difference(OUTLINE.buffer(-FAC))
    wp = [LineString(pts).buffer(t/2, cap_style=2, join_style=2) for pts, t in W if t > 0]
    walls_u = unary_union(wp)
    cores_u = unary_union([c for _, c in CORES])
    occupied = facade_band.union(walls_u).union(cores_u)
    free = OUTLINE.difference(occupied)
    # split on zero-thickness walls for labeling
    for pts, t in W:
        if t == 0:
            free = free.difference(LineString(pts).buffer(0.004, cap_style=2))
    return free, occupied, walls_u, facade_band

def rooms(free):
    comps = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    out = []
    for c in comps:
        if c.area < 0.05: continue
        hit = None
        for (p, ty, un) in L:
            if c.contains(Point(p)): hit = (ty, un); break
        out.append((c, hit))
    return out

if __name__ == '__main__':
    free, occupied, walls_u, fb = build()
    rs = rooms(free)
    nets = {0: 0.0, 1: 0.0, 2: 0.0}
    for c, hit in sorted(rs, key=lambda x: -x[0].area):
        if hit is None:
            print(f'UNLABELED {c.area:6.2f}  {[round(v,2) for v in c.bounds]}')
        else:
            ty, un = hit
            print(f'{ty:10s} u{un} {c.area:6.2f}')
            if un is not None: nets[un] += c.area
    print('nets', {k: round(v, 2) for k, v in nets.items()})
    print('targets', {p['unit_index']: p['net_area'] for p in INPUT['programme']})
    cov = occupied.union(unary_union([c for c, h in rs if h])).intersection(OUTLINE).area
    print('coverage %', round(100*cov/OUTLINE.area, 2))
    for (p, ty, un) in L:
        if not free.contains(Point(p)):
            print('LABEL BAD:', ty, un, p)
