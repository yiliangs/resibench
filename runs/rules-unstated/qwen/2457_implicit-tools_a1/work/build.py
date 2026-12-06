import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from geom import OUTLINE, CORES, fwd_poly, fwd, inv, THETA

FAC = 0.40
O = fwd_poly(OUTLINE)
CORE = [fwd_poly(c) for c in CORES]
INNER = O.buffer(-FAC)

# ---- parameters (rotated frame) ----
P = dict(
    w=6.09,          # NW/SW demising height in west flank
    cor_s=8.84, cor_n=10.34, cor_w=13.30, cor_e=24.50,
    hallw=14.76,     # SW hall west wall centreline
    corew=16.06, coree=21.78,
    bed_s=2.90,      # SW bedroom south wall
    liv_e=11.46,     # NW living east wall
    kit_s=11.64,     # NW kitchen south wall
    bedw=14.46,      # NW bedroom west wall
    nx=18.90,        # symmetry axis
    bathdiv=12.24,   # NW bath/storage divider
    blk_n=8.80,      # NW west block north wall
    hall_s=-0.26,    # SW hall south wall
    kit_n=0.54,      # SW kitchen north wall / bath south wall
    logn=-2.65,     # loggia north wall centreline
    t_dem=0.20, t_int=0.15, t_core=0.20, t_shaft=0.10,
)

def mirror(pt):
    return [round(2*P['nx']-pt[0], 4), pt[1]]

WALLS = []   # (path, thickness)
LABELS = []  # (point, type, unit)
DOORS = []   # (point, width, kind)

def wall(path, t):
    WALLS.append(([[round(x,4), round(y,4)] for x,y in path], t))

def mwall(path, t):
    wall(path, t)
    wall([mirror(p) for p in path], t)

def label(pt, typ, unit=None):
    LABELS.append(([round(pt[0],4), round(pt[1],4)], typ, unit))

def mlabel(pt, typ, u0, u1):
    label(pt, typ, u0)
    label(mirror(pt), typ, u1)

def door(pt, w, kind):
    DOORS.append(([round(pt[0],4), round(pt[1],4)], w, kind))

def mdoor(pt, w, kind):
    door(pt, w, kind)
    door(mirror(pt), w, kind)

def build(P):
    WALLS.clear(); LABELS.clear(); DOORS.clear()
    nx = P['nx']; w = P['w']
    td, ti, tc, ts = P['t_dem'], P['t_int'], P['t_core'], P['t_shaft']
    hw = P['hallw']; cw = P['corew']; ce = P['coree']
    hwm = 2*nx-hw
    # ---- public corridor ----
    wall([[P['cor_w'], P['cor_n']], [P['cor_e'], P['cor_n']]], td)          # north
    wall([[P['cor_w'], P['cor_s']], [18.96, P['cor_s']]], td)              # south A
    wall([[20.15, P['cor_s']], [P['cor_e'], P['cor_s']]], td)              # south B
    wall([[18.96, 8.55], [20.15, 8.55]], td)                               # elevator face
    wall([[18.96, 8.55], [18.96, P['cor_s']]], ts)
    wall([[20.15, 8.55], [20.15, P['cor_s']]], ts)
    mwall([[P['cor_w'], P['cor_s']], [P['cor_w'], P['cor_n']]], td)        # end walls
    door([17.95, P['cor_s']], 1.0, 'room')                                 # stair
    door([19.55, 8.55], 0.9, 'room')                                       # elevator
    label([16.0, 9.6], 'corridor')
    # ---- core walls ----
    wall([[cw, 3.07], [cw, P['cor_s']]], tc)                               # core west
    wall([[ce, 3.07], [ce, P['cor_s']]], tc)                               # core east
    wall([[cw, 2.97], [ce, 2.97]], tc)                                     # core south
    # ---- NW / NE demising in top bar ----
    wall([[nx, P['cor_n']], [nx, 14.60]], td)
    # ---- SW / SE demising ----
    wall([[nx, 3.07], [nx, -5.80]], td)
    # ---- NW/SW demising west flank + hall west wall ----
    mwall([[9.60, w], [hw, w]], td)
    mwall([[hw, P['logn']], [hw, P['cor_s']]], td)
    # ---- NW top bar rooms ----
    mwall([[P['liv_e'], P['blk_n']], [P['liv_e'], P['kit_s']]], ti)        # living east (lower)
    mwall([[P['liv_e'], P['kit_s']], [P['liv_e'], 14.50]], 0.0)            # open kitchen
    mwall([[P['liv_e'], P['kit_s']], [P['bedw'], P['kit_s']]], ti)         # kitchen south
    mwall([[P['bedw'], P['cor_n']], [P['bedw'], 14.50]], ti)               # bedroom west
    mwall([[9.60, P['blk_n']], [P['cor_w'], P['blk_n']]], ti)              # west block north
    mwall([[P['bathdiv'], w], [P['bathdiv'], P['blk_n']]], ti)             # bath/storage divider
    mlabel([8.9, 11.6], 'living', 0, 1)
    mlabel([12.9, 13.0], 'kitchen', 0, 1)
    mlabel([12.3, 10.0], 'corridor', 0, 1)
    mlabel([16.6, 12.4], 'bedroom', 0, 1)
    mlabel([10.9, 7.6], 'bathroom', 0, 1)
    mlabel([13.4, 7.6], 'storeroom', 0, 1)
    mdoor([P['cor_w'], 9.70], 1.0, 'entrance')
    mdoor([P['liv_e'], 10.20], 0.85, 'room')        # living-hall
    mdoor([P['bedw'], 10.95], 0.85, 'room')         # hall-bedroom
    mdoor([11.90, P['blk_n']], 0.80, 'room')        # hall-bath
    mdoor([12.75, P['blk_n']], 0.75, 'room')        # hall-storage
    # ---- SW rooms ----
    mwall([[9.60, P['bed_s']], [hw, P['bed_s']]], ti)                      # bedroom south
    mwall([[hw, P['hall_s']], [cw, P['hall_s']]], ti)                      # hall south
    mwall([[cw, P['logn']], [cw, 2.97]], tc)                               # bath/kitchen west
    mwall([[cw, P['kit_n']], [18.35, P['kit_n']]], ti)                     # bath south
    mwall([[18.35, P['kit_n']], [18.35, 2.97]], ts)                        # bath east (shaft 8)
    mwall([[18.30, 1.14], [nx, 1.14]], ts)                                 # shaft south
    wall([[12.80, P['logn']], [25.00, P['logn']]], FAC)                    # loggia north
    mlabel([12.2, 5.0], 'bedroom', 2, 3)
    mlabel([11.8, 0.3], 'living', 2, 3)
    mlabel([15.35, 6.0], 'corridor', 2, 3)
    mlabel([17.2, 1.8], 'bathroom', 2, 3)
    mlabel([17.4, -1.2], 'kitchen', 2, 3)
    mlabel([15.35, -1.6], 'storeroom', 2, 3)
    mlabel([16.0, -4.2], 'balcony', 2, 3)
    mdoor([15.41, P['cor_s']], 1.0, 'entrance')
    mdoor([hw, 4.80], 0.85, 'room')      # hall-bedroom
    mdoor([hw, 1.50], 0.85, 'room')      # hall-living
    mdoor([cw, 1.80], 0.80, 'room')      # hall-bath
    mdoor([cw, -0.10], 0.85, 'room')     # hall-kitchen
    mdoor([hw, -1.50], 0.75, 'room')     # living-storage
    mdoor([13.90, P['logn']], 0.90, 'room')  # living-loggia
    return WALLS, LABELS, DOORS

def wall_poly(path, t):
    if t == 0:
        return None
    ls = LineString(path)
    closed = np.allclose(path[0], path[-1])
    if closed:
        return ls.buffer(t/2, join_style=2)
    return ls.buffer(t/2, cap_style=2, join_style=2)

def evaluate(verbose=True):
    build(P)
    bands = [wall_poly(p, t) for p, t in WALLS if t > 0]
    band_u = unary_union([b for b in bands if b is not None])
    core_u = unary_union(CORE)
    free = INNER.difference(band_u.union(core_u))
    zero = [LineString(p) for p, t in WALLS if t == 0]
    if zero:
        merged = unary_union([free.boundary] + zero)
        faces = [g for g in polygonize(merged) if g.representative_point().within(free)]
    else:
        faces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    # assign labels
    res = []
    unlab = []
    for f in faces:
        hit = None
        for pt, typ, u in LABELS:
            if f.contains(Point(pt)):
                hit = (typ, u); break
        if hit:
            res.append((hit[0], hit[1], f.area, f))
        else:
            unlab.append(f)
    net = {}
    for typ, u, a, f in res:
        if u is not None and typ != 'balcony':
            net[u] = net.get(u, 0) + a
    labelled = sum(a for _, _, a, _ in res)
    unused = sum(f.area for f in unlab)
    cover = (labelled + band_u.area + core_u.area + (O.area - INNER.area)) / O.area
    if verbose:
        print('faces', len(faces), 'labelled', len(res), 'unlabelled', len(unlab))
        for typ, u, a, f in sorted(res, key=lambda r: (str(r[1]), r[0])):
            print(f'  unit {str(u):4} {typ:10} {a:7.2f}')
        print('NET', {k: round(v, 2) for k, v in sorted(net.items())})
        print('unused', round(unused, 2), 'coverage', round(cover*100, 2), '%')
        for f in sorted(unlab, key=lambda g: -g.area)[:12]:
            print('   unlab', round(f.area, 3), [round(v, 2) for v in f.bounds])
    return res, unlab, net, cover

if __name__ == '__main__':
    evaluate()
