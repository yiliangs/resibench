import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
p0 = np.array([0.0, 10.67]); p1 = np.array([58.49, 0.0])
ANG = math.atan2(*(p1 - p0)[::-1])
c, s = math.cos(-ANG), math.sin(-ANG)
R = np.array([[c, -s], [s, c]])
def rot(p): return tuple(R @ np.array(p))
def unrot(p): return tuple(R.T @ np.array(p))
ROUT = Polygon([rot(p) for p in D['outline']])
CORES = [Polygon([rot(q) for q in co['polygon']]) for co in D['cores']]
CORES_REAL = [Polygon(co['polygon']) for co in D['cores']]
CORE_UNION = unary_union(CORES)

FAC = 0.25

def facade_end(u, top):
    line = LineString([(u, -5), (u, 30)])
    inter = ROUT.boundary.intersection(line)
    vs = []
    geoms = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for g in geoms:
        if g.geom_type == 'Point': vs.append(g.y)
        elif g.geom_type == 'LineString': vs += [p[1] for p in g.coords]
    if not vs: raise ValueError(u)
    return (u, max(vs) - 0.12) if top else (u, min(vs) + 0.12)

WALLS = []   # (path_rot, thickness, tag)
LABELS = []  # (u, v, type, unit)
DOORS = []   # (u, v, width, kind, tag)

def V(u, v0, v1, t, tag=''):
    WALLS.append(([(u, v0), (u, v1)], t, tag))
def H(v, u0, u1, t, tag=''):
    WALLS.append(([(u0, v), (u1, v)], t, tag))
def Vf(u, vto, t, top, tag=''):
    e = facade_end(u, top)
    if top: WALLS.append(([(u, vto), e], t, tag))
    else: WALLS.append(([(u, e[1]), (u, vto)], t, tag))
def lab(u, v, ty, un=None): LABELS.append((u, v, ty, un))
def door(u, v, w, k, tag=''): DOORS.append((u, v, w, k, tag))

# ---------------- global ----------------
# demising walls
V(7.56, 10.5, 19.8, 0.2, 'D1')      # unit1 | unit0 / W core / corridor  (ends trimmed later)
V(17.45, 10.8, 18.2, 0.2, 'D2')     # unit0 | unit2
V(25.61, 10.8, 18.399, 0.2, 'D3')   # unit2 | unit3 / M core
V(38.03, 10.8, 18.2, 0.2, 'D4')     # unit3 | unit4
V(48.11, 10.5, 19.8, 0.2, 'D5')     # unit4 / E core | unit5
# trim D1/D5 to facade
WALLS[0] = ([(7.56, facade_end(7.56, False)[1]), facade_end(7.56, True)], 0.2, 'D1')
WALLS[4] = ([(48.11, facade_end(48.11, False)[1]), facade_end(48.11, True)], 0.2, 'D5')

# corridor bottom wall between cores
H(18.2, 11.90, 25.61, 0.15, 'C1')
H(18.2, 29.98, 43.72, 0.15, 'C2')

# W core ring (left side is D1)
H(15.028, 7.56, 11.90, 0.15, 'Wb')
V(11.90, 15.028, 18.33, 0.15, 'Wr')
H(18.175, 7.56, 9.06, 0.10, 'Wt_elev')
H(18.33, 9.06, 11.90, 0.10, 'Wt_stair')
V(9.06, 18.175, 18.33, 0.10, 'Wt_step')
# M core ring (left side is D3)
H(15.075, 25.61, 29.44, 0.15, 'Mb1')
H(15.15, 29.44, 29.98, 0.15, 'Mb2')
V(29.98, 15.075, 18.349, 0.15, 'Mr')
H(18.349, 25.61, 28.503, 0.10, 'Mt_stair')
H(18.20, 28.503, 29.98, 0.10, 'Mt_elev')
V(28.503, 18.20, 18.349, 0.10, 'Mt_step')
# E core ring (right side is D5)
H(15.049, 43.72, 47.54, 0.15, 'Eb1')
H(15.128, 47.54, 48.11, 0.15, 'Eb2')
V(43.72, 15.049, 18.325, 0.15, 'El')
H(18.325, 43.72, 46.601, 0.10, 'Et_stair')
H(18.175, 46.601, 48.11, 0.10, 'Et_elev')
V(46.601, 18.175, 18.325, 0.10, 'Et_step')

# corridor label
lab(20.0, 18.95, 'corridor')

# stair + lift doors onto corridor
door(10.5, 18.33, 1.0, 'room', 'stairW')
door(8.35, 18.175, 0.9, 'room', 'liftW')
door(27.0, 18.349, 1.0, 'room', 'stairM')
door(29.23, 18.20, 0.9, 'room', 'liftM')
door(45.0, 18.325, 1.0, 'room', 'stairE')
door(47.3, 18.175, 0.9, 'room', 'liftE')

# core pocket storerooms (doors in ring bottom walls)
door(8.7, 15.028, 0.8, 'room', 'redW')
door(28.85, 15.075, 0.8, 'room', 'redM')
door(46.95, 15.049, 0.8, 'room', 'redE')

# ---------------- UNIT 0 (1.5) ----------------
# living u[7.66,13.5] v[bot,14.953]; hall u[11.975,13.5] v[15.103,18.125]
# kitchen u[13.6,17.35] v[14.25,16.0]; bath u[13.6,17.35] v[16.1,18.125]
# loggia u[13.6,17.35] v[bot,14.15]
H(15.028, 11.90, 13.55, 0.15, 'u0_liv_top')   # extends W ring bottom to living/hall wall
V(13.55, 10.6, 18.2, 0.10, 'u0_spine')
WALLS[-1] = ([(13.55, facade_end(13.55, False)[1]), (13.55, 18.2)], 0.10, 'u0_spine')
H(13.97, 13.55, 17.45, 0.20, 'u0_log')
H(16.30, 13.55, 17.45, 0.10, 'u0_kb')
lab(10.0, 12.8, 'living', 0)
lab(12.7, 16.6, 'corridor', 0)
lab(15.5, 15.1, 'kitchen', 0)
lab(15.5, 17.1, 'bathroom', 0)
lab(15.5, 12.3, 'balcony', 0)
lab(8.7, 15.9, 'storeroom', 0)
door(12.7, 18.2, 0.9, 'entrance', 'e0')
door(12.7, 15.028, 0.8, 'room', 'u0_hl')
door(13.55, 15.5, 0.8, 'room', 'u0_hk')
door(13.55, 17.0, 0.8, 'room', 'u0_hb')
door(13.55, 12.3, 0.9, 'room', 'u0_ll')
door(15.5, 13.97, 0.8, 'room', 'u0_kl')

# ---------------- UNIT 2 (1.5) ----------------
V(22.05, 10.8, 18.2, 0.10, 'u2_spine')
WALLS[-1] = ([(22.05, facade_end(22.05, False)[1]), (22.05, 18.2)], 0.10, 'u2_spine')
H(15.55, 17.45, 22.05, 0.10, 'u2_liv_top')
H(16.85, 20.05, 22.05, 0.10, 'u2_st_top')
V(20.05, 15.55, 16.85, 0.10, 'u2_st_left')
H(13.64, 22.05, 25.61, 0.20, 'u2_log')
H(15.95, 22.05, 25.61, 0.10, 'u2_kb')
lab(19.7, 13.0, 'living', 2)
lab(18.6, 17.5, 'corridor', 2)
lab(21.0, 16.2, 'storeroom', 2)
lab(23.8, 14.7, 'kitchen', 2)
lab(23.8, 17.0, 'bathroom', 2)
lab(23.8, 12.2, 'balcony', 2)
door(18.5, 18.2, 0.9, 'entrance', 'e2')
door(18.5, 15.55, 0.8, 'room', 'u2_hl')
door(20.05, 16.2, 0.7, 'room', 'u2_hs')
door(22.05, 17.5, 0.8, 'room', 'u2_hb')
door(22.05, 14.5, 0.8, 'room', 'u2_lk')
door(22.05, 12.2, 0.9, 'room', 'u2_ll')
door(23.8, 13.64, 0.8, 'room', 'u2_kl')

# ---------------- UNIT 3 (2.5) ----------------
H(15.075, 29.98, 32.05, 0.15, 'u3_liv_top')
H(14.925, 32.05, 35.55, 0.15, 'u3_bed_top')
V(32.05, 10.8, 16.80, 0.10, 'u3_spine')
WALLS[-1] = ([(32.05, facade_end(32.05, False)[1]), (32.05, 16.80)], 0.10, 'u3_spine')
V(35.55, 10.8, 16.80, 0.10, 'u3_br')
WALLS[-1] = ([(35.55, facade_end(35.55, False)[1]), (35.55, 16.80)], 0.10, 'u3_br')
H(16.80, 32.05, 38.03, 0.10, 'u3_hallband')
H(13.91, 35.55, 38.03, 0.20, 'u3_log')
V(34.55, 14.925, 16.80, 0.10, 'u3_bs')
# second loggia off living (M strip corner)
V(27.65, 10.6, 12.48, 0.20, 'u3_log2r')
WALLS[-1] = ([(27.65, facade_end(27.65, False)[1]), (27.65, 12.48)], 0.20, 'u3_log2r')
H(12.48, 25.61, 27.65, 0.20, 'u3_log2t')
lab(28.6, 12.8, 'living', 3)
lab(31.0, 16.6, 'corridor', 3)
lab(33.8, 12.8, 'bedroom', 3)
lab(33.3, 15.9, 'bathroom', 3)
lab(35.05, 15.9, 'storeroom', 3)
lab(36.8, 15.4, 'kitchen', 3)
lab(36.8, 12.3, 'balcony', 3)
lab(26.6, 11.5, 'balcony', 3)
lab(28.85, 15.9, 'storeroom', 3)
door(31.0, 18.2, 0.9, 'entrance', 'e3')
door(31.0, 15.075, 0.8, 'room', 'u3_hl')
door(32.05, 13.0, 0.8, 'room', 'u3_lb')
door(32.05, 16.0, 0.8, 'room', 'u3_hb')
door(34.55, 15.9, 0.7, 'room', 'u3_bst')
door(36.7, 16.80, 0.8, 'room', 'u3_hk')
door(36.7, 13.91, 0.9, 'room', 'u3_kl')
door(27.65, 11.5, 0.9, 'room', 'u3_ll2')

# ---------------- UNIT 4 (1.5) ----------------
H(15.049, 41.95, 43.72, 0.15, 'u4_liv_top')
V(41.95, 10.8, 18.2, 0.10, 'u4_spine')
WALLS[-1] = ([(41.95, facade_end(41.95, False)[1]), (41.95, 18.2)], 0.10, 'u4_spine')
H(14.33, 38.03, 41.95, 0.20, 'u4_log')
H(16.50, 38.03, 41.95, 0.10, 'u4_kb')
lab(45.5, 12.8, 'living', 4)
lab(42.8, 16.6, 'corridor', 4)
lab(40.0, 14.9, 'kitchen', 4)
lab(40.0, 17.1, 'bathroom', 4)
lab(40.0, 12.2, 'balcony', 4)
lab(46.95, 15.9, 'storeroom', 4)
door(42.8, 18.2, 0.9, 'entrance', 'e4')
door(42.8, 15.049, 0.8, 'room', 'u4_hl')
door(41.95, 15.5, 0.8, 'room', 'u4_hk')
door(41.95, 17.0, 0.8, 'room', 'u4_hb')
door(41.95, 12.2, 0.9, 'room', 'u4_ll')
door(40.0, 14.33, 0.8, 'room', 'u4_kl')

# ---------------- UNIT 1 (3.5) left end ----------------
# local: x from left facade inner (-1.55), y bottom
U1L = -1.55
V(2.25, 11.0, 16.35, 0.10, 'u1_b1r')
WALLS[-1] = ([(2.25, facade_end(2.25, False)[1]), (2.25, 16.35)], 0.10, 'u1_b1r')
H(16.35, -1.7, 3.27, 0.10, 'u1_liv_bot')
V(3.27, 16.35, 22.9, 0.10, 'u1_lk')
WALLS[-1] = ([(3.27, 16.35), facade_end(3.27, True)], 0.10, 'u1_lk')
H(14.65, 2.25, 7.56, 0.10, 'u1_b2_top')
V(5.65, 11.0, 14.65, 0.10, 'u1_b2b')
WALLS[-1] = ([(5.65, facade_end(5.65, False)[1]), (5.65, 14.65)], 0.10, 'u1_b2b')
V(5.85, 16.35, 18.55, 0.10, 'u1_kwc')
WALLS[-1] = ([(5.85, 16.35), facade_end(5.85, True)], 0.10, 'u1_kwc')
H(16.35, 3.27, 5.85, 0.10, 'u1_hk_top')
H(19.65, 5.85, 7.56, 0.10, 'u1_st_bot')
lab(0.8, 19.5, 'living', 1)
lab(0.3, 13.0, 'bedroom', 1)
lab(4.0, 12.8, 'bedroom', 1)
lab(6.6, 12.8, 'bathroom', 1)
lab(4.5, 15.5, 'corridor', 1)
lab(4.5, 19.8, 'kitchen', 1)
lab(6.7, 20.2, 'storeroom', 1)
door(7.56, 18.9, 1.0, 'entrance', 'e1')
door(2.25, 15.5, 0.8, 'room', 'u1_hb1')
door(4.0, 14.65, 0.8, 'room', 'u1_hb2')
door(6.5, 14.65, 0.8, 'room', 'u1_hba')
door(2.8, 16.35, 0.8, 'room', 'u1_hl')
door(4.5, 16.35, 0.8, 'room', 'u1_hk')
door(6.7, 19.65, 0.7, 'room', 'u1_hst')

# ---------------- UNIT 5 (3.5) right end (mirror of unit1) ----------------
# mirror about u = 27.835  (maps -1.55 -> 57.22 ; 7.56 -> 48.11)
MIR = 27.835
def mir_u(u): return 2 * MIR - u
n0 = len(WALLS)
# rebuild unit1 walls mirrored
u1walls = [w for w in WALLS if w[2].startswith('u1_')]
for path, t, tag in u1walls:
    mp = [(mir_u(a), b) for a, b in path]
    # re-trim facade ends
    np_ = []
    for (a, b) in mp:
        np_.append((a, b))
    WALLS.append((np_, t, tag.replace('u1_', 'u5_')))
# fix vertical walls that hit facade: recompute ends
for i in range(n0, len(WALLS)):
    path, t, tag = WALLS[i]
    if len(path) == 2 and abs(path[0][0] - path[1][0]) < 1e-9:
        u = path[0][0]
        vs = sorted([path[0][1], path[1][1]])
        # bottom-touching if original min was below 12
        if vs[0] < 12.0:
            WALLS[i] = ([(u, facade_end(u, False)[1]), (u, vs[1])], t, tag)
        if vs[1] > 20.0:
            WALLS[i] = ([(u, vs[0]), facade_end(u, True)], t, tag)
u1labs = [l for l in LABELS if l[3] == 1]
for (u, v, ty, un) in u1labs:
    lab(mir_u(u), v, ty, 5)
u1doors = [d for d in DOORS if d[4].startswith('u1_') or d[4] == 'e1']
for (u, v, w, k, tag) in u1doors:
    door(mir_u(u), v, w, k, tag.replace('u1_', 'u5_').replace('e1', 'e5'))

# ================= auto demising walls around core pockets =================
def rot_wall_poly(path, t):
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)
def add_pocket_demising():
    interior = ROUT.buffer(-FAC, join_style=2)
    wu = unary_union([rot_wall_poly(p, t) for p, t, _ in WALLS])
    free = interior.difference(wu).difference(CORE_UNION)
    regs = [g for g in (free.geoms if hasattr(free, 'geoms') else [free]) if g.area > 1e-6]
    # find storeroom regions that touch cores (the pockets)
    pocket_regs = []
    for (u, v, ty, un) in LABELS:
        if ty != 'storeroom': continue
        p = Point(u, v)
        for r in regs:
            if r.contains(p):
                if any(r.distance(co) < 0.005 for co in CORES):
                    pocket_regs.append(r)
                break
    new_walls = []
    t = 0.10
    def extend(coords, e=0.07):
        coords = list(coords)
        if len(coords) < 2: return coords
        a, b = coords[0], coords[1]
        n = math.hypot(b[0]-a[0], b[1]-a[1])
        if n > 1e-6: coords[0] = (a[0]-(b[0]-a[0])/n*e, a[1]-(b[1]-a[1])/n*e)
        a, b = coords[-2], coords[-1]
        n = math.hypot(b[0]-a[0], b[1]-a[1])
        if n > 1e-6: coords[-1] = (b[0]+(b[0]-a[0])/n*e, b[1]+(b[1]-a[1])/n*e)
        return coords
    for r in pocket_regs:
        for co in CORES:
            if r.distance(co) >= 0.005: continue
            near = co.boundary.intersection(r.buffer(0.06))
            lines = near.geoms if hasattr(near, 'geoms') else [near]
            for g in lines:
                if g.geom_type == 'LineString' and g.length >= 0.03:
                    new_walls.append((extend(g.coords), t, 'pocket_dem'))
                elif g.geom_type == 'MultiLineString':
                    for gg in g.geoms:
                        if gg.length >= 0.03: new_walls.append((extend(gg.coords), t, 'pocket_dem'))
    WALLS.extend(new_walls)
    return len(new_walls)
for _ in range(4):
    n = add_pocket_demising()
    if n == 0: break

# ================= build output =================
def r2(p): return [round(float(p[0]), 2), round(float(p[1]), 2)]
out_walls = []
for path, t, tag in WALLS:
    rp = [r2(unrot(p)) for p in path]
    out_walls.append({'path': rp, 'thickness': round(t, 2)})
out_labels = []
for (u, v, ty, un) in LABELS:
    d = {'at': r2(unrot((u, v))), 'type': ty}
    if un is not None: d['unit'] = un
    out_labels.append(d)
out_doors = []
for (u, v, w, k, tag) in DOORS:
    out_doors.append({'at': r2(unrot((u, v))), 'width': round(w, 2), 'kind': k})
LAY = {'facade': FAC, 'walls': out_walls, 'labels': out_labels, 'doors': out_doors}
json.dump(LAY, open('/home/agent/work/layout.json', 'w'), indent=1)

# ================= checker =================
def wall_poly(w):
    ls = LineString(w['path'])
    return ls.buffer(w['thickness'] / 2.0, cap_style=2, join_style=2)

def check(LAY, verbose=True):
    fac = LAY['facade']
    interior = OUT.buffer(-fac, join_style=2)
    wp = [wall_poly(w) for w in LAY['walls']]
    wu = unary_union(wp)
    free = interior.difference(wu).difference(unary_union(CORES_REAL))
    regs = [g for g in (free.geoms if hasattr(free, 'geoms') else [free]) if g.area > 1e-6]
    # assign labels
    assign = {}
    for li, l in enumerate(LAY['labels']):
        p = Point(l['at'])
        hit = [ri for ri, r in enumerate(regs) if r.contains(p)]
        if len(hit) != 1:
            print('LABEL PROBLEM', l, 'hits', len(hit))
        assign.setdefault(hit[0] if hit else -1, []).append(li)
    unused = []
    for ri, r in enumerate(regs):
        if ri not in assign:
            unused.append((ri, r.area, r.representative_point()))
    if verbose:
        print('regions:', len(regs), ' unused:', len(unused), 'unused area %.3f' % sum(a for _, a, _ in unused))
        for ri, a, rp in sorted(unused, key=lambda x: -x[1])[:12]:
            print('   unused %.3f at' % a, [round(x, 2) for x in rot((rp.x, rp.y))])
    # per unit areas
    nets = {}
    rooms = {}
    for ri, lis in assign.items():
        if ri < 0: continue
        if len(lis) > 1:
            print('MULTI-LABEL region', ri, [LAY['labels'][i] for i in lis])
        l = LAY['labels'][lis[0]]
        un = l.get('unit')
        a = regs[ri].area
        if un is not None:
            if l['type'] != 'balcony':
                nets[un] = nets.get(un, 0) + a
            rooms.setdefault(un, []).append((l['type'], round(a, 2)))
        else:
            nets.setdefault('pub', 0)
            nets['pub'] = nets.get('pub', 0) + a
    if verbose:
        for un in sorted([k for k in nets if k != 'pub']):
            tgt = D['programme'][un]['net_area']
            print('unit', un, 'net %.2f' % nets[un], 'target', tgt, 'diff %+.1f%%' % (100 * (nets[un] - tgt) / tgt), rooms[un])
        print('public corridor %.2f' % nets.get('pub', 0))
    # door graph
    def region_at(p):
        for ri, r in enumerate(regs):
            if r.contains(p): return ri
        return None
    graph = {ri: set() for ri in range(len(regs))}
    core_nodes = set()
    for di, d in enumerate(LAY['doors']):
        p = Point(d['at'])
        # find wall
        best = None
        for wi, w in enumerate(LAY['walls']):
            ls = LineString(w['path'])
            dist = ls.distance(p)
            if dist <= w['thickness'] / 2 + 0.03:
                if best is None or dist < best[0]: best = (dist, wi)
        if best is None:
            print('DOOR NOT ON WALL', d); continue
        wi = best[1]; w = LAY['walls'][wi]
        ls = LineString(w['path'])
        # local direction
        coords = list(ls.coords)
        seg = None
        for a, b in zip(coords[:-1], coords[1:]):
            if LineString([a, b]).distance(p) < 0.05: seg = (a, b); break
        if seg is None: seg = (coords[0], coords[1])
        dx, dy = seg[1][0] - seg[0][0], seg[1][1] - seg[0][1]
        n = math.hypot(dx, dy); nx, ny = -dy / n, dx / n
        off = w['thickness'] / 2 + 0.08
        pa = Point(d['at'][0] + nx * off, d['at'][1] + ny * off)
        pb = Point(d['at'][0] - nx * off, d['at'][1] - ny * off)
        ra, rb = region_at(pa), region_at(pb)
        ca = any(CORES_REAL[i].contains(pa) or CORES_REAL[i].distance(pa) < 0.02 for i in range(len(CORES_REAL)))
        cb = any(CORES_REAL[i].contains(pb) or CORES_REAL[i].distance(pb) < 0.02 for i in range(len(CORES_REAL)))
        if ra is None and not ca: print('DOOR side A dead', d)
        if rb is None and not cb: print('DOOR side B dead', d)
        if ra is not None and rb is not None:
            graph[ra].add(rb); graph[rb].add(ra)
        if ca and rb is not None: core_nodes.add(rb)
        if cb and ra is not None: core_nodes.add(ra)
    # reachability from each unit entrance
    for un in range(D['units']):
        ent = [di for di, d in enumerate(LAY['doors']) if d['kind'] == 'entrance']
        # find entrance door whose one side is a room of this unit
        start = None
        for di, d in enumerate(LAY['doors']):
            if d['kind'] != 'entrance': continue
            p = Point(d['at'])
            for wi, w in enumerate(LAY['walls']):
                ls = LineString(w['path'])
                if ls.distance(p) <= w['thickness'] / 2 + 0.03:
                    coords = list(ls.coords)
                    seg = None
                    for a, b in zip(coords[:-1], coords[1:]):
                        if LineString([a, b]).distance(p) < 0.05: seg = (a, b); break
                    if seg is None: continue
                    dx, dy = seg[1][0] - seg[0][0], seg[1][1] - seg[0][1]
                    n = math.hypot(dx, dy); nx, ny = -dy / n, dx / n
                    off = w['thickness'] / 2 + 0.08
                    for sgn in (1, -1):
                        pp = Point(d['at'][0] + sgn * nx * off, d['at'][1] + sgn * ny * off)
                        ri = region_at(pp)
                        if ri is not None and ri in assign:
                            l = LAY['labels'][assign[ri][0]]
                            if l.get('unit') == un: start = ri
                    break
        if start is None:
            print('UNIT', un, 'NO ENTRANCE FOUND'); continue
        seen = {start}; stack = [start]
        while stack:
            x = stack.pop()
            for y in graph[x]:
                if y not in seen: seen.add(y); stack.append(y)
        missing = []
        for ri, lis in assign.items():
            if ri < 0: continue
            l = LAY['labels'][lis[0]]
            if l.get('unit') == un and ri not in seen: missing.append(l['type'])
        if missing: print('UNIT', un, 'UNREACHABLE', missing)
        if start not in core_nodes:
            # check corridor reachable to core
            pass
    print('corridor regions touching cores via doors:', len(core_nodes))
    return regs, assign, nets

if __name__ == '__main__':
    check(LAY)
