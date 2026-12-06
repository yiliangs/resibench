import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from geom import OUT, CORES, DATA

TH = math.radians(58.85)
R = np.array([[math.cos(TH), math.sin(TH)], [-math.sin(TH), math.cos(TH)]])
RINV = R.T

def xy(s, t):
    p = RINV @ np.array([s, t])
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

FACADE = 0.38

# ---------------- parameters ----------------
P = dict(
    facade=0.38,
    t_part=0.12,     # partitions inside units
    t_dem=0.20,      # demising between units
    t_core=0.20,     # walls against cores
    t_corr=0.15,     # public corridor walls
    s0=9.9,          # unit0 left wall / corridor left end
    corr_top=-1.455, # wall centre (corridor clear top = -1.53)
    corr_bot=-2.935, # wall centre (corridor clear bottom = -2.86)
    u0_hall=12.0,    # living | hall+kitchen divider
    u0_bath=15.6,    # living | bath+storage divider
    u0_kit=1.0,      # hall | kitchen
    u0_st=0.7,       # bath | storage
    u1_left=8.2,     # bedroomB/kitchen | rest
    u1_bedA=0.2,     # bedroomA bottom
    u1_bathrow=-4.6, # bath/storage top
    u1_bath=10.2,    # bath | storage
    u1_live=12.4,    # storage | living
    split=-1.95,     # unit2 / unit3 divider on right of stair
    dem0=18.10,      # unit0 | unit2 demising centre
    dem1=18.10,      # unit1 | unit3 demising centre
    corr_w=1.33,     # public corridor clear width
    h_left=20.9,     # bar hall left wall
    h_right=22.2,    # bar hall right wall
    u2_liv=5.9,      # unit2 living bottom
    u2_bedL=5.0,     # unit2 left bedroom bottom
    u2_kit=3.09,     # unit2 kitchen bottom
    u2_bath=1.2,     # unit2 bath bottom
    u2_R=2.0,        # unit2 right bedrooms divider
    u3_row=-9.5,     # unit3 bottom bedrooms top
    u3_bath=-5.5,    # unit3 bath bottom
    u3_st=-7.29,     # unit3 storage bottom
    u3_liv=-5.4,     # unit3 living top (bedA bottom)
)

def build(P):
    W = []  # (path in st, thickness)
    def w(pts, th):
        W.append((pts, th))
    s0 = P['s0']
    tp, td, tc, tk = P['t_part'], P['t_dem'], P['t_core'], P['t_corr']
    d0, d1 = P['dem0'], P['dem1']
    ct = -1.53 + tk / 2          # corridor clear top stays at landing top edge
    cb = -2.86 - tk / 2          # corridor clear bottom stays at landing bottom edge
    st_top = -0.15 + tc / 2
    st_bot = -3.44 - tc / 2
    st_right = 21.88 + tc / 2
    P['ct'], P['cb'], P['st_top'], P['st_bot'], P['st_right'] = ct, cb, st_top, st_bot, st_right
    # corridor / core walls
    w([(s0, ct), (18.30, ct)], tk)                 # corridor top, unit0 bottom, landing top
    w([(s0, cb), (18.30, cb)], tk)                 # corridor bottom, unit1 top, landing bottom, shaft top
    w([(s0, cb), (s0, 3.40)], td)                  # unit1 left column right / unit0 left / corridor end
    w([(d0, ct), (d0, 3.30)], td)                  # unit0 | unit2
    w([(d1, cb), (d1, -7.05)], td)                 # unit1 | unit3
    w([(17.83, -2.86), (17.83, st_bot)], 0.10)     # shaft enclosure left
    w([(17.96, -1.53), (18.15, -0.16), (18.30, st_top)], 0.16)  # stair left wedge vs unit0
    w([(d0, st_top), (st_right, st_top)], tc)      # unit2 | stair top
    w([(17.82, st_bot), (st_right, st_bot)], tc)   # unit3 | stair bottom (also closes shaft)
    w([(st_right, st_bot), (st_right, st_top)], tc)  # stair right (full height)
    w([(st_right, P['split']), (26.50, P['split'])], td)  # unit2 | unit3
    # unit 0
    w([(P['u0_hall'], ct), (P['u0_hall'], 3.40)], tp)
    w([(P['u0_bath'], ct), (P['u0_bath'], 3.20)], tp)
    w([(s0, P['u0_kit']), (P['u0_hall'], P['u0_kit'])], tp)
    w([(P['u0_bath'], P['u0_st']), (d0, P['u0_st'])], tp)
    # unit 1
    w([(P['u1_left'], -7.80), (P['u1_left'], P['u1_bedA'])], tp)
    w([(5.0, P['u1_bedA']), (s0, P['u1_bedA'])], tp)
    w([(5.0, cb), (P['u1_left'], cb)], tp)
    w([(P['u1_left'], P['u1_bathrow']), (P['u1_live'], P['u1_bathrow'])], tp)
    w([(P['u1_bath'], -6.90), (P['u1_bath'], P['u1_bathrow'])], tp)
    w([(P['u1_live'], -6.90), (P['u1_live'], P['u1_bathrow'])], tp)
    w([(P['u1_left'], cb), (s0, cb)], 0.0)          # hall open to living
    # unit 2
    hl, hr = P['h_left'], P['h_right']
    w([(hl, st_top), (hl, 9.20)], tp)
    w([(hr, P['split']), (hr, P['u2_liv'])], tp)
    w([(hl, P['u2_liv']), (27.60, P['u2_liv'])], tp)
    w([(17.82, P['u2_bedL']), (hl, P['u2_bedL'])], tp)
    w([(17.82, P['u2_kit']), (hl, P['u2_kit'])], tp)
    w([(d0, P['u2_bath']), (hl, P['u2_bath'])], tp)
    w([(hr, P['u2_R']), (26.50, P['u2_R'])], tp)
    # unit 3
    w([(hl, st_bot), (hl, P['u3_row'])], tp)
    w([(hr, P['split']), (hr, -12.80)], tp)
    w([(17.82, P['u3_row']), (27.60, P['u3_row'])], tp)
    w([(d1, P['u3_bath']), (hl, P['u3_bath'])], tp)
    w([(17.82, P['u3_st']), (hl, P['u3_st'])], tp)
    w([(hr, P['u3_liv']), (26.50, P['u3_liv'])], tp)

    L = []  # labels (st, type, unit)
    def lab(s, t, ty, u=None):
        L.append(((s, t), ty, u))
    lab(12.0, -2.20, 'corridor')
    # unit 0
    lab(10.9, -0.30, 'corridor', 0)
    lab(10.9, 2.20, 'kitchen', 0)
    lab(13.8, 1.00, 'living', 0)
    lab(16.7, -0.40, 'bathroom', 0)
    lab(16.7, 1.90, 'storeroom', 0)
    # unit 1
    lab(7.8, 1.80, 'bedroom', 1)
    lab(6.9, -1.40, 'kitchen', 1)
    lab(9.0, -1.40, 'corridor', 1)
    lab(6.7, -5.30, 'bedroom', 1)
    lab(9.2, -5.70, 'bathroom', 1)
    lab(11.3, -5.70, 'storeroom', 1)
    lab(15.0, -4.80, 'living', 1)
    # unit 2
    lab(21.55, 3.00, 'corridor', 2)
    lab(19.5, 0.50, 'storeroom', 2)
    lab(19.5, 2.10, 'bathroom', 2)
    lab(19.5, 4.00, 'kitchen', 2)
    lab(19.5, 7.00, 'bedroom', 2)
    lab(24.0, 7.50, 'living', 2)
    lab(24.3, 4.00, 'bedroom', 2)
    lab(24.3, 0.00, 'bedroom', 2)
    # unit 3
    lab(21.55, -6.50, 'corridor', 3)
    lab(19.5, -4.50, 'bathroom', 3)
    lab(19.5, -6.40, 'storeroom', 3)
    lab(19.5, -8.40, 'kitchen', 3)
    lab(20.0, -11.00, 'bedroom', 3)
    lab(24.3, -11.00, 'bedroom', 3)
    lab(24.3, -7.50, 'living', 3)
    lab(24.3, -3.70, 'bedroom', 3)

    D = []  # doors (st, width, kind)
    def door(s, t, wd, k):
        D.append(((s, t), wd, k))
    door(10.9, ct, 0.90, 'entrance')   # unit0
    door(11.0, cb, 0.90, 'entrance')   # unit1
    door(21.4, st_top, 0.90, 'entrance')  # unit2
    door(21.4, st_bot, 0.90, 'entrance')  # unit3
    # unit0 rooms
    door(P['u0_hall'], -0.30, 0.80, 'room')
    door(11.0, P['u0_kit'], 0.80, 'room')
    door(P['u0_bath'], -0.30, 0.80, 'room')
    door(P['u0_bath'], 1.90, 0.70, 'room')
    # unit1 rooms
    door(P['u1_left'], -3.80, 0.80, 'room')
    door(9.2, P['u1_bathrow'], 0.70, 'room')
    door(11.3, P['u1_bathrow'], 0.70, 'room')
    door(P['u1_left'], -1.20, 0.80, 'room')
    door(9.0, P['u1_bedA'], 0.80, 'room')
    # unit2 rooms
    door(hl, 0.50, 0.70, 'room')
    door(hl, 2.10, 0.80, 'room')
    door(hl, 4.00, 0.80, 'room')
    door(hl, 5.45, 0.80, 'room')
    door(21.5, P['u2_liv'], 0.90, 'room')
    door(hr, 4.00, 0.80, 'room')
    door(hr, 0.50, 0.80, 'room')
    # unit3 rooms
    door(hl, -4.50, 0.80, 'room')
    door(hl, -6.40, 0.70, 'room')
    door(hl, -8.40, 0.80, 'room')
    door(hr, -4.00, 0.80, 'room')
    door(hr, -7.50, 0.90, 'room')
    door(21.5, P['u3_row'], 0.80, 'room')
    door(hr, -10.50, 0.80, 'room')

    walls = [{'path': [xy(*p) for p in pts], 'thickness': th} for pts, th in W]
    labels = []
    for (s, t), ty, u in L:
        d = {'at': xy(s, t), 'type': ty}
        if u is not None:
            d['unit'] = u
        labels.append(d)
    doors = [{'at': xy(s, t), 'width': wd, 'kind': k} for (s, t), wd, k in D]
    return {'facade': P['facade'], 'walls': walls, 'labels': labels, 'doors': doors}, W, L, D

# ---------------- analysis ----------------
def analyse(layout, W, L, D, verbose=True):
    FAC = layout['facade']
    interior = OUT.buffer(-FAC)
    bands = []
    for pts, th in W:
        if th <= 0:
            continue
        xypts = [xy(*p) for p in pts]
        ln = LineString(xypts)
        bands.append(ln.buffer(th / 2, cap_style=3, join_style=2))
    wallband = unary_union(bands)
    free = interior.difference(wallband)
    for c in CORES:
        free = free.difference(c)
    pieces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    for pts, th in W:
        if th > 0:
            continue
        ln = LineString([xy(*p) for p in pts])
        nxt = []
        for pc in pieces:
            if pc.intersects(ln):
                from shapely.ops import split
                try:
                    nxt.extend(split(pc, ln).geoms)
                except Exception:
                    nxt.append(pc)
            else:
                nxt.append(pc)
        pieces = nxt
    faces = [f for f in pieces if f.area > 1e-6]
    # assign labels
    info = []
    for i, f in enumerate(faces):
        lab = None
        for (s, t), ty, u in L:
            if f.contains(Point(xy(s, t))):
                lab = (ty, u)
                break
        win = f.boundary.intersection(interior.boundary.buffer(0.02)).length
        info.append(dict(i=i, face=f, area=f.area, label=lab, win=win))
    # doors -> adjacency
    def side(pt):
        p = Point(pt)
        for k, c in enumerate(CORES):
            if c.contains(p):
                return ('core', k)
        for it in info:
            if it['face'].contains(p):
                return ('face', it['i'])
        return None
    adj = {}
    door_report = []
    for (s, t), wd, k in D:
        # find wall direction at door point
        best = None
        for pts, th in W:
            ln = LineString([xy(*p) for p in pts])
            if ln.distance(Point(xy(s, t))) < 0.02:
                # local direction
                d = ln.project(Point(xy(s, t)))
                a = ln.interpolate(max(0, d - 0.05)); b = ln.interpolate(min(ln.length, d + 0.05))
                v = np.array([b.x - a.x, b.y - a.y]); v /= np.linalg.norm(v)
                best = (v, th)
                break
        if best is None:
            door_report.append((s, t, 'NO WALL', None, None)); continue
        v, th = best
        n = np.array([-v[1], v[0]])
        off = th / 2 + 0.03
        c = np.array(xy(s, t))
        s1 = side(c + n * off); s2 = side(c - n * off)
        door_report.append((s, t, k, s1, s2))
        if s1 and s2:
            adj.setdefault(s1, set()).add(s2)
            adj.setdefault(s2, set()).add(s1)
    # open (zero thickness) adjacency
    for pts, th in W:
        if th > 0:
            continue
        ln = LineString([xy(*p) for p in pts])
        for d in np.linspace(0.1, ln.length - 0.1, 15):
            p = ln.interpolate(d)
            a = ln.interpolate(max(0, d - 0.05)); b = ln.interpolate(min(ln.length, d + 0.05))
            v = np.array([b.x - a.x, b.y - a.y]); v /= np.linalg.norm(v)
            n = np.array([-v[1], v[0]])
            s1 = side(np.array([p.x, p.y]) + n * 0.03); s2 = side(np.array([p.x, p.y]) - n * 0.03)
            if s1 and s2:
                adj.setdefault(s1, set()).add(s2)
                adj.setdefault(s2, set()).add(s1)
    # open adjacency corridor<->core (no wall between)
    for it in info:
        if it['label'] == ('corridor', None):
            for k, c in enumerate(CORES):
                shared = it['face'].boundary.intersection(c.boundary.buffer(0.02)).difference(wallband.buffer(0.02)).length
                if shared > 0.3:
                    # check no wall covers it
                    adj.setdefault(('face', it['i']), set()).add(('core', k))
                    adj.setdefault(('core', k), set()).add(('face', it['i']))
    if verbose:
        print('--- faces ---')
        tot = {}
        for it in sorted(info, key=lambda x: (str(x['label']))):
            lb = it['label']
            print(f"face {it['i']:2d} area={it['area']:6.2f} win={it['win']:5.2f} label={lb}")
            if lb and lb[1] is not None:
                tot[lb[1]] = tot.get(lb[1], 0) + it['area']
        print('unit net areas:', {u: round(a, 2) for u, a in sorted(tot.items())})
        print('targets:', {p['unit_index']: p['net_area'] for p in DATA['programme']})
        unlab = [it['i'] for it in info if it['label'] is None]
        print('unlabelled faces:', [(i, round(info[i]['area'], 3)) for i in unlab])
        print('--- doors ---')
        for s, t, k, s1, s2 in door_report:
            print(f'({s},{t}) {k}: {s1} <-> {s2}')
        # connectivity per unit
        print('--- connectivity ---')
        for u in range(DATA['units']):
            nodes = set(('face', it['i']) for it in info if it['label'] and it['label'][1] == u)
            sub = {n: (adj.get(n, set()) & nodes) for n in nodes}
            seen = set(); stack = [next(iter(nodes))] if nodes else []
            while stack:
                x = stack.pop()
                if x in seen: continue
                seen.add(x)
                stack.extend(sub.get(x, set()) - seen)
            missing = [n for n in nodes if n not in seen]
            ent = [(s1, s2) for s, t, k, s1, s2 in door_report if k == 'entrance' and (s1 in nodes or s2 in nodes)]
            print(f'unit {u}: rooms={len(nodes)} unreachable={missing} entrance={ent}')
        corr = [it for it in info if it['label'] == ('corridor', None)]
        for it in corr:
            print('public corridor reaches:', adj.get(('face', it['i']), set()))
    return info, adj, door_report

if __name__ == '__main__':
    layout, W, L, D = build(P)
    json.dump(layout, open('layout.json', 'w'), indent=1)
    analyse(layout, W, L, D)
