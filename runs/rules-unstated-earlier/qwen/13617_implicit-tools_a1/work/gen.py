import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from geom import to_uv, to_xy, DATA, C, S

outline = Polygon([to_uv(p) for p in DATA['outline']])
cores = [Polygon([to_uv(p) for p in c['polygon']]) for c in DATA['cores']]
# core bounds
CB = [ (min(p[0] for p in c.exterior.coords), max(p[0] for p in c.exterior.coords),
          min(p[1] for p in c.exterior.coords), max(p[1] for p in c.exterior.coords)) for c in cores ]
# order cores by u: C(left), A(mid), B(right)
CB.sort(key=lambda b:b[0])
Cc, Ac, Bc = CB  # each (u0,u1,v0,v1)

F = 0.25          # facade
TD = 0.15         # demising / stair wall
TI = 0.10         # internal
COR0, COR1 = 24.60, 25.70   # corridor spine v
VL = 19.50 + F    # lower inner face approx
VU = 31.655 - F   # upper inner face approx

def vspan(u):
    line = LineString([(u, -5), (u, 60)])
    inter = outline.boundary.intersection(line)
    vs = sorted(p.y for p in (inter.geoms if hasattr(inter,'geoms') else [inter]))
    return vs[0], vs[-1]

walls = []   # (path_uv, thickness)
labels = []  # (point_uv, type, unit or None)
doors = []   # (point_uv, width, kind)

def wall(pts, t=TI):
    walls.append((pts, t))

def label(u, v, typ, unit=None):
    labels.append(((u, v), typ, unit))

def door(u, v, w=0.85, kind='room'):
    doors.append(((u, v), w, kind))

def stair_walls(cb, left=True, right=True, top=True):
    u0,u1,v0,v1 = cb
    o = TD/2
    vb, vt = vspan((u0+u1)/2)[0], v1
    if left:
        wall([(u0-o, vb-0.1), (u0-o, v1+o)], TD)
    if right:
        wall([(u1+o, vb-0.1), (u1+o, v1+o)], TD)
    if top:
        wall([(u0-o, v1+o), (u1+o, v1+o)], TD)

# demising boundaries
d01 = Cc[0]            # -2.961 (stair C left face) ; unit0|unit1 above stair
d12 = 6.6
d23 = Ac[0]            # 13.787 stair A left face ; unit2|unit3 above stair
d34 = 23.3
d45 = Bc[1]            # 32.920 stair B right face ; unit4|unit5 above stair

# full-height demising walls (extend to outline)
for u in [d12, d34]:
    vb, vt = vspan(u)
    wall([(u, vb-0.1), (u, vt+0.1)], TD)
# demising above stairs only (below is stair wall)
for u, cb in [(d01, Cc), (d23, Ac), (d45, Bc)]:
    vt = vspan(u)[1]
    wall([(u, cb[3]), (u, vt+0.1)], TD)

# stair walls
stair_walls(Cc)   # serves unit0(left),unit1(right)
stair_walls(Ac)   # unit2(left),unit3(right)
stair_walls(Bc)   # unit4(left),unit5(right)

KEPT_BAYS = [(9.131, 13.277)]
KEPT_NOTCH = []
def in_ranges(u, rs):
    return any(a-1e-6 <= u <= b+1e-6 for a, b in rs)

def unit_layout(a, b, entrance, upper, lower, unit, stair_cb, over=None):
    """a,b usable u band; entrance 'left'/'right' (stair side); upper/lower lists
    of (type,width); over = optional over-stair bedroom (u0,u1) added separately."""
    hw = 1.3
    if entrance == 'left':
        hu0, hu1 = a, a+hw
        lo0, lo1 = hu1, b
        sx = stair_cb[1]+TD/2
    else:
        hu0, hu1 = b-hw, b
        lo0, lo1 = a, hu0
        sx = stair_cb[0]-TD/2
    # corridor spine: upper wall full band, lower wall only over lower rooms (hall open)
    wall([(a, COR1), (b, COR1)], TI)
    wall([(lo0, COR0), (lo1, COR0)], TI)
    hx = hu1 if entrance=='left' else hu0
    wall([(hx, 19.40), (hx, COR0)], TI)
    door(sx, (stair_cb[2]+COR0)/2, 1.0, 'entrance')
    # lower rooms
    tot = sum(w for _, w in lower); x = lo0
    for typ, w in lower:
        x1 = x+(lo1-lo0)*w/tot
        if x1 < lo1-1e-6:
            bot = vspan(x1)[0]-0.1 if in_ranges(x1, KEPT_NOTCH) else 19.40
            wall([(x1, bot), (x1, COR0)], TI)
        label((x+x1)/2, (VL+COR0)/2, typ, unit)
        door((x+x1)/2, COR0, 0.85, 'room')
        x = x1
    # upper rooms
    tot = sum(w for _, w in upper); x = a
    for typ, w in upper:
        x1 = x+(b-a)*w/tot
        if x1 < b-1e-6:
            top = vspan(x1)[1]+0.1 if in_ranges(x1, KEPT_BAYS) else min(vspan(x1)[1], 31.70)
            wall([(x1, COR1), (x1, top)], TI)
        label((x+x1)/2, (COR1+VU)/2, typ, unit)
        door((x+x1)/2, COR1, 0.85, 'room')
        x = x1
    label((a+b)/2, (COR0+COR1)/2, 'corridor', unit)
    # over-stair bedroom
    if over:
        ou0, ou1 = over
        face = ou1 if entrance=='left' else ou0
        wall([(face, stair_cb[3]), (face, vspan(face)[1]+0.1)], TI)
        label((ou0+ou1)/2, (stair_cb[3]+VU)/2, 'bedroom', unit)
        door(face, (COR0+COR1)/2, 0.85, 'room')

# Unit 0 (2.5): left of stair C, entrance right
unit_layout(-9.7, d01, 'right',
            [('living', 4.0), ('bedroom', 2.9)],
            [('kitchen', 2.2), ('bathroom', 1.5), ('storeroom', 1.2)],
            0, Cc)
# Unit 1 (4.5): right of stair C, entrance left; over-stair bedroom
unit_layout(Cc[1], d12, 'left',
            [('living', 3.6), ('bedroom', 2.8), ('bedroom', 2.8)],
            [('kitchen', 2.6), ('bathroom', 2.0), ('storeroom', 1.4)],
            1, Cc, over=(d01, Cc[1]))
# Unit 2 (3.5): left of stair A, entrance right
unit_layout(d12, d23, 'right',
            [('living', 4.2), ('bedroom', 3.0)],
            [('bedroom', 3.0), ('kitchen', 2.4), ('bathroom', 1.8), ('storeroom', 1.2)],
            2, Ac)
# Unit 3 (4.5): right of stair A, entrance left; over-stair bedroom
unit_layout(Ac[1], d34, 'left',
            [('living', 3.6), ('bedroom', 2.8), ('bedroom', 2.8)],
            [('kitchen', 2.6), ('bathroom', 2.0), ('storeroom', 1.4)],
            3, Ac, over=(d23, Ac[1]))
# Unit 4 (4.5): left of stair B, entrance right; over-stair bedroom
unit_layout(d34, Bc[0], 'right',
            [('living', 3.6), ('bedroom', 2.8), ('bedroom', 2.8)],
            [('kitchen', 2.6), ('bathroom', 2.0), ('storeroom', 1.4)],
            4, Bc, over=(Bc[0], d45))
# Unit 5 (3.5): right of stair B, entrance left
unit_layout(d45, 39.4, 'left',
            [('living', 4.2), ('bedroom', 3.0)],
            [('bedroom', 3.0), ('kitchen', 2.4), ('bathroom', 1.8), ('storeroom', 1.2)],
            5, Bc)
# unit5 end balcony (gable end)
vb, vt = vspan(39.4)
wall([(39.4, vb-0.1), (39.4, vt+0.1)], TI)
label(40.3, 22.0, 'balcony', 5)
door(39.4, (COR0+COR1)/2, 0.8, 'room')

# ---- balconies: seal bays (top) and notches (bottom) ----
UR = [(-9.7, d01, 0), (d01, d12, 1), (d12, d23, 2), (d23, d34, 3), (d34, d45, 4), (d45, 40.6, 5)]
BAYS = [(-0.053, 4.094), (16.648, 20.793), (25.870, 30.016), (33.412, 38.539)]
NOTCH = [(3.061, 10.186), (19.778, 26.882)]

def balcony(u0, u1, vline, lab_v):
    for a, b, un in UR:
        lo, hi = max(u0, a), min(u1, b)
        if hi-lo < 0.4:
            continue
        wall([(lo, vline), (hi, vline)], TI)
        label((lo+hi)/2, lab_v, 'balcony', un)
        door((lo+hi)/2, vline, 0.8, 'room')

for u0, u1 in BAYS:
    balcony(u0, u1, 31.655, 32.60)
for u0, u1 in NOTCH:
    balcony(u0, u1, 19.50, 18.90)

# ---- build output & check ----
def r2(p):
    x, y = to_xy(p)
    return [round(x, 2), round(y, 2)]

def build():
    W = [{'path': [r2(p) for p in path], 'thickness': t} for path, t in walls]
    L = []
    for pt, typ, un in labels:
        d = {'at': r2(pt), 'type': typ}
        if un is not None:
            d['unit'] = un
        L.append(d)
    D = [{'at': r2(pt), 'width': w, 'kind': k} for pt, w, k in doors]
    return {'facade': F, 'walls': W, 'labels': L, 'doors': D}

def check():
    fac = outline.difference(outline.buffer(-F))
    bands = [fac]
    for path,t in walls:
        if t>0:
            bands.append(LineString(path).buffer(t/2, cap_style=2, join_style=2))
    bands += cores
    obs = unary_union(bands)
    spaces = outline.difference(obs)
    polys = list(spaces.geoms) if hasattr(spaces,'geoms') else [spaces]
    # assign labels
    net = {}
    assigned = [None]*len(polys)
    for i,poly in enumerate(polys):
        for pt,typ,un in labels:
            if poly.contains(Point(pt)):
                assigned[i]=(typ,un)
                if typ!='balcony' and un is not None:
                    net[un]=net.get(un,0)+poly.area
                break
    print('NET per unit:')
    targets={p['unit_index']:p['net_area'] for p in DATA['programme']}
    for u in sorted(targets):
        print(f'  unit{u}: {net.get(u,0):.1f}  target {targets[u]}  diff {net.get(u,0)-targets[u]:+.1f}')
    import sys
    if '-v' in sys.argv:
        for i,poly in enumerate(polys):
            if assigned[i]:
                typ,un=assigned[i]
                c=poly.representative_point()
                print(f'   u{un} {typ:9s} {poly.area:6.1f}  ({c.x:.1f},{c.y:.1f})')
    print('unlabeled spaces (unused):')
    for i,poly in enumerate(polys):
        if assigned[i] is None and poly.area>0.5:
            c=poly.representative_point()
            print(f'  area {poly.area:.1f} at ({c.x:.1f},{c.y:.1f})')
    return net, polys, assigned, obs

if __name__=='__main__':
    check()
    json.dump(build(), open('/home/agent/work/layout.json','w'))
    print('wrote layout.json')
