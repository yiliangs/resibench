import json, math, itertools
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]
m = (0.53-1.52)/(21.24-7.72)
deg = math.degrees(math.atan(-m))
FACADE = 0.35

def rot(g): return affinity.rotate(g, deg, origin=(0,0))
def unrot(g): return affinity.rotate(g, -deg, origin=(0,0))

O = rot(outline)
C = [rot(c) for c in cores]
inner = O.buffer(-FACADE, join_style=2)
stair = C[2]; shaft = C[1]; elev = C[0]
sc = list(stair.exterior.coords)
south_i = next(i for i in range(len(sc)-1)
               if abs(sc[i][1]-9.65) < 0.02 and abs(sc[i+1][1]-9.65) < 0.02)

def edge_pts(poly, i, off, ext):
    coords = list(poly.exterior.coords)
    a, b = coords[i], coords[i+1]
    dx, dy = b[0]-a[0], b[1]-a[1]
    ln = math.hypot(dx, dy); ux, uy = dx/ln, dy/ln
    nx, ny = uy, -ux
    mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
    if poly.contains(Point(mx+0.01*nx, my+0.01*ny)): nx, ny = -nx, -ny
    return ([a[0]-ux*ext+nx*off, a[1]-uy*ext+ny*off],
            [b[0]+ux*ext+nx*off, b[1]+uy*ext+ny*off])

def build(xs=11.5, yL0=9.14, xL1=16.9, yL1=10.0):
    W = []
    def wall(path, t): W.append((path, t))
    # stair south wall, thin so it clears the shaft top
    wall(edge_pts(stair, south_i, 0.085, 0.15), 0.17)
    # shaft ring: west, south, east edges only (north faces stair across 1mm)
    shc = list(shaft.exterior.coords)
    for i in range(4):
        a, b = shc[i], shc[i+1]
        if abs(a[1]-9.476) < 0.02 and abs(b[1]-9.476) < 0.02:  # north edge
            continue
        wall(edge_pts(shaft, i, 0.1, 0.1), 0.2)
    wall([[9.365, 2.2], [9.365, 13.1]], 0.2)
    wall([[13.675, 2.2], [13.675, 13.4]], 0.2)
    wall([[9.365, 7.69], [13.675, 7.69]], 0.2)
    wall([[xs, 2.2], [xs, 7.69]], 0.2)
    wall([[9.47, 11.545], [11.12, 11.545]], 0.17)
    wall([[11.03, 11.46], [11.03, 13.25]], 0.16)
    # unit 0
    wall([[-0.6, 7.0], [9.365, 7.0]], 0.12)
    wall([[6.46, 2.2], [6.46, 7.0]], 0.12)
    wall([[6.46, 5.0], [9.365, 5.0]], 0.12)
    wall([[4.65, 7.0], [4.65, 12.4]], 0.12)
    wall([[4.65, 8.56], [9.365, 8.56]], 0.12)
    wall([[-0.6, yL0], [4.65, yL0]], 0.12)
    wall([[9.365, 5.84], [xs, 5.84]], 0.12)
    # unit 1
    wall([[13.675, 7.0], [23.3, 7.0]], 0.12)
    wall([[16.6, 2.2], [16.6, 7.0]], 0.12)
    wall([[13.675, 5.0], [16.6, 5.0]], 0.12)
    wall([[18.3, 7.0], [18.3, 8.56]], 0.12)          # C' lower only
    wall([[13.675, 8.56], [18.3, 8.56]], 0.12)       # hall1|bed2_1
    wall([[xL1, 8.56], [xL1, 12.4]], 0.12)           # bed2_1|bed1_1/loggia
    wall([[xL1, yL1], [23.3, yL1]], 0.12)            # loggia1 south
    wall([[xs, 5.84], [13.675, 5.84]], 0.12)
    return W

def evaluate(W, verbose=False):
    bands = [LineString(p).buffer(t/2, cap_style=2, join_style=2) for p, t in W if t > 0]
    solid = unary_union(bands + C)
    free = inner.difference(solid)
    parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    parts = [p for p in parts if p.area > 0.02]
    return parts

def labels(xs, yL0, xL1, yL1):
    return [
        ((3.2, 4.6), 'living', 0),
        ((7.9, 3.6), 'kitchen', 0),
        ((7.9, 6.0), 'storeroom', 0),
        ((2.4, (7.06+yL0-0.06)/2), 'bedroom', 0),
        ((7.1, 10.4), 'bedroom', 0),
        ((7.1, 7.8), 'corridor', 0),
        ((2.4, (yL0+0.06+12.2)/2), 'balcony', 0),
        (((9.465+xs-0.1)/2, 6.7), 'corridor', 0),
        (((9.465+xs-0.1)/2, 4.0), 'bathroom', 0),
        ((15.1, 3.6), 'kitchen', 1),
        ((15.1, 6.0), 'storeroom', 1),
        ((19.9, 4.6), 'living', 1),
        (((13.775+xL1-0.06)/2, 10.4), 'bedroom', 1),
        ((20.6, 8.2), 'bedroom', 1),
        ((16.0, 7.8), 'corridor', 1),
        ((20.6, (yL1+0.06+12.2)/2), 'balcony', 1),
        (((xs+0.1+13.575)/2, 6.7), 'corridor', 1),
        (((xs+0.1+13.575)/2, 4.0), 'bathroom', 1),
        ((10.2, 8.6), 'corridor', None),
    ]

def score(params):
    xs, yL0, xL1, yL1 = params
    W = build(*params)
    parts = evaluate(W)
    L = labels(*params)
    areas = {}
    ok = True
    for at, typ, u in L:
        hit = [p.area for p in parts if p.contains(Point(at))]
        if len(hit) != 1:
            return None
        areas[(typ, u, at)] = hit[0]
    net0 = sum(a for (t, u, _), a in areas.items() if u == 0 and t != 'balcony')
    net1 = sum(a for (t, u, _), a in areas.items() if u == 1 and t != 'balcony')
    beds = [a for (t, u, _), a in areas.items() if t == 'bedroom']
    if min(beds) < 10.0: ok = False
    err = abs(net0-81) + abs(net1-80)
    return err, ok, net0, net1, min(beds)

PARAMS = (11.5, 9.3, 16.5, 9.88)
xs, yL0, xL1, yL1 = PARAMS
W = build(*PARAMS)
L = labels(*PARAMS)
D = [
    ((10.4, 7.69), 1.0, 'entrance'),
    ((9.365, 7.3), 0.9, 'room'),
    ((10.4, 5.84), 0.8, 'room'),
    ((5.5, 7.0), 0.9, 'room'),
    ((7.1, 8.56), 0.8, 'room'),
    ((4.65, 7.8), 0.8, 'room'),
    ((2.4, yL0), 0.8, 'room'),
    ((6.46, 3.7), 0.9, 'room'),
    ((7.9, 5.0), 0.8, 'room'),
    ((12.6, 7.69), 1.0, 'entrance'),
    ((13.675, 7.3), 0.9, 'room'),
    ((12.6, 5.84), 0.8, 'room'),
    ((17.4, 7.0), 0.9, 'room'),
    ((15.3, 8.56), 0.8, 'room'),
    ((18.3, 7.8), 0.8, 'room'),
    ((20.6, yL1), 0.8, 'room'),
    ((16.6, 3.7), 0.9, 'room'),
    ((15.2, 5.0), 0.8, 'room'),
    ((12.7, 9.56), 1.0, 'room'),
]

parts = evaluate(W)
print('n spaces', len(parts))
info = []
for at, typ, u in L:
    hit = [i for i, p in enumerate(parts) if p.contains(Point(at))]
    assert len(hit) == 1, (at, typ, u, hit)
    info.append((at, typ, u, hit[0], parts[hit[0]].area))
    print(f'{typ:10s} unit={u} area={parts[hit[0]].area:6.2f}')
net = {0: 0.0, 1: 0.0}
for at, typ, u, i, a in info:
    if u is not None and typ != 'balcony': net[u] += a
print('NET', {k: round(v, 2) for k, v in net.items()})
labeled = set(i for _, _, _, i, _ in info)
print('unlabeled', [(i, round(p.area, 3)) for i, p in enumerate(parts) if i not in labeled])
for p, t in W:
    b = LineString(p).buffer(t/2, cap_style=2, join_style=2)
    for c, cc in zip(DATA['cores'], C):
        if b.intersection(cc).area > 0.003:
            print('CORE INTRUSION', c['type'], round(b.intersection(cc).area, 4))
names = {i: (typ, u) for at, typ, u, i, a in info}
def space_of(pt):
    for i, p in enumerate(parts):
        if p.contains(pt): return i
for at, w, k in D:
    j = next((j for j, (p, t) in enumerate(W) if LineString(p).distance(Point(at)) < 0.02), None)
    assert j is not None, ('door off wall', at)
    p, t = W[j]; ls = LineString(p)
    d = ls.project(Point(at)); pt = ls.interpolate(d)
    pa = ls.interpolate(max(0, d-0.01)); pb = ls.interpolate(min(ls.length, d+0.01))
    tx, ty = pb.x-pa.x, pb.y-pa.y; ln = math.hypot(tx, ty)
    nx, ny = -ty/ln, tx/ln; off = t/2+0.05
    s1 = space_of(Point(pt.x+nx*off, pt.y+ny*off)); s2 = space_of(Point(pt.x-nx*off, pt.y-ny*off))
    print('door', at, k, names.get(s1), names.get(s2))

# export in original coordinates
def r2(v): return round(v, 2)
out = {'facade': FACADE, 'walls': [], 'labels': [], 'doors': []}
for p, t in W:
    q = unrot(LineString(p)).intersection(outline)
    if q.geom_type == 'MultiLineString':
        q = max(q.geoms, key=lambda g: g.length)
    out['walls'].append({'path': [[r2(x), r2(y)] for x, y in q.coords], 'thickness': t})
for at, typ, u in L:
    q = unrot(Point(at))
    lab = {'at': [r2(q.x), r2(q.y)], 'type': typ}
    if u is not None: lab['unit'] = u
    out['labels'].append(lab)
for at, w, k in D:
    q = unrot(Point(at))
    out['doors'].append({'at': [r2(q.x), r2(q.y)], 'width': w, 'kind': k})
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('written layout.json')
