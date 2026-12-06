import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiLineString
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from geom import D, OUT, ROUT, CORES, rot, unrot, C, S

F = 0.2          # facade
T_DEM = 0.15     # demising / unit-corridor
T_CORE = 0.15    # core walls
T_PART = 0.1     # internal partitions

def clip(g):
    return g.intersection(ROUT)

P = dict(F=0.3, a=3.6, m=12.75, cw=1.25, b=39.01, wtop=18.4, wbot=17.15, connw=1.37, e=0.0)

def regions(P=P):
    F = P['F']; a = P['a']; m = P['m']; cw = P['cw']; b = P['b']
    wtop = P['wtop']; wbot = P['wbot']; connw = P['connw']
    mt = m + cw           # main corridor top = u1 south
    cx0 = 15.9 - connw    # connector west
    westArm  = box(a, wbot, 10.08, wtop)
    stairArm = box(10.08, wbot, 15.9, 18.39)
    stairNotch = box(10.08, 18.39, 12.22, 18.78)
    connector = box(cx0, mt, 15.9, wbot)
    main     = box(cx0, m, 31.19, mt)
    jog      = box(29.94, 10.8, 31.19, m)
    horiz    = box(29.94, 10.8, 33.41, 12.05)
    landing  = box(31.41, 12.05, 33.41, 13.98)
    hub      = box(33.41, 12.05, 36.8, 16.53)
    eastbranch = box(36.8, 12.05, 40.8, 13.4)
    corr = unary_union([westArm, stairArm, stairNotch, connector, main, jog, horiz, landing, hub, eastbranch])
    u0 = unary_union([box(a, 0, cx0, wbot), box(cx0, 0, 15.9 + P['e'], m)])
    u4 = unary_union([box(-2, 9.5, a, 26), box(a, wtop, 10.08, 26)])
    u1 = unary_union([box(15.9, mt, 31.19, 26), box(14.53, 18.39, 15.9, 26)])
    u2 = unary_union([box(15.9 + P['e'], 0, 29.94, m), box(29.94, 0, 36.8, 10.8), box(36.8, 0, b, 16.53)])
    u3 = unary_union([box(b, 0, 51, 26), box(36.8, 19.0, b, 26)])
    regs = {'corridor': corr, 'u0': u0, 'u1': u1, 'u2': u2, 'u3': u3, 'u4': u4}
    cores = unary_union([g for t, g in CORES])
    out = {}
    for k, g in regs.items():
        g = clip(g).difference(cores)
        if k != 'corridor':
            g = g.difference(corr)
        out[k] = g
    return out

def shared(a, b):
    if a is None or b is None or a.is_empty or b.is_empty:
        return []
    inter = a.boundary.intersection(b.boundary)
    segs = []
    if inter is None or inter.is_empty:
        return segs
    if isinstance(inter, LineString):
        segs = [inter]
    elif isinstance(inter, MultiLineString):
        segs = list(inter.geoms)
    else:
        for g in getattr(inter, 'geoms', []):
            if isinstance(g, LineString):
                segs.append(g)
    return [s for s in segs if s.length > 0.05]

def auto_walls(regs):
    walls = []
    keys = list(regs)
    for i in range(len(keys)):
        for j in range(i+1, len(keys)):
            for s in shared(regs[keys[i]], regs[keys[j]]):
                walls.append((list(s.coords), T_DEM, f'{keys[i]}|{keys[j]}'))
    # core walls
    for t, g in CORES:
        for k, r in regs.items():
            for s in shared(r, g):
                # stair/elevator open to corridor; shafts always walled; cores walled against units
                if t in ('staircase', 'elevator') and k == 'corridor':
                    continue
                walls.append((list(s.coords), T_CORE, f'{k}|{t}'))
    return walls

def extra_walls(P=P):
    mt = P['m'] + P['cw']
    return [
        ([(31.19, mt), (31.19, 18.17)], T_CORE, 'u1|seal'),
        ([(36.8, 16.53), (38.99, 16.53)], T_CORE, 'u2|stairB'),
        ([(39.01, 16.53), (39.01, 19.0)], T_CORE, 'u3|stairB'),
        ([(36.8, 19.0), (38.99, 19.0)], T_CORE, 'u3|stairBn'),
    ]

def facade_band(P=P):
    return ROUT.difference(ROUT.buffer(-P['F']))

def _lines(g):
    if g.is_empty:
        return []
    if isinstance(g, LineString):
        return [g]
    out = []
    for gg in getattr(g, 'geoms', []):
        out += _lines(gg)
    return out

def perimeter_walls(regs):
    walls = []
    fac = ROUT.boundary.buffer(0.03)
    open_cores = unary_union([g for t, g in CORES if t in ('staircase', 'elevator')]).boundary.buffer(0.03)
    for k, reg in regs.items():
        keep = reg.boundary.difference(fac)
        if k == 'corridor':
            keep = keep.difference(open_cores)
        for seg in _lines(keep):
            if seg.length > 0.06:
                walls.append((list(seg.coords), T_DEM, f'{k}|perim'))
    return walls

def net_region(reg, walls, P=P):
    cuts = [LineString(c).buffer(t/2, cap_style=2, join_style=2) for c, t, tag in walls if t > 0]
    g = reg.difference(unary_union(cuts)) if cuts else reg
    g = g.difference(facade_band(P))
    return g

def shells(P=P):
    regs = regions(P)
    walls = auto_walls(regs) + extra_walls(P)
    return {k: net_region(r, walls, P).area for k, r in regs.items() if k != 'corridor'}

def simulate(regs, walls, labels):
    # per-unit net by erosion; faces for rendering
    nets = {}
    for k, r in regs.items():
        if k == 'corridor':
            continue
        nets[k] = net_region(r, walls).area
    inner = ROUT.buffer(-F)
    cuts = [LineString(c).buffer(t/2, cap_style=2, join_style=2) for c, t, tag in walls if t > 0]
    cores = unary_union([g for t, g in CORES])
    free = inner.difference(unary_union(cuts)).difference(cores)
    parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
    faces = [p for p in parts if p.area > 0.3]
    res = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = [f for f in faces if f.contains(pt)]
        f = max(hit, key=lambda p: p.area) if hit else None
        res.append((lab, f, f.area if f else 0))
    return faces, res, nets

if __name__ == '__main__':
    regs = regions()
    for k, g in regs.items():
        print(k, 'gross', round(g.area, 1))
    walls = auto_walls(regs) + extra_walls()
    print('auto walls', len(walls))
    # unit-level net (no internal partitions yet): label each unit at a point
    testlabels = [
        {'at': (8, 14), 'type': 'living', 'unit': 0},
        {'at': (22, 17), 'type': 'living', 'unit': 1},
        {'at': (24, 9), 'type': 'living', 'unit': 2},
        {'at': (44, 12), 'type': 'living', 'unit': 3},
        {'at': (1, 20), 'type': 'living', 'unit': 4},
        {'at': (20, 13.4), 'type': 'corridor'},
    ]
    faces, res, nets = simulate(regs, walls, testlabels)
    for k in sorted(nets):
        print(k, 'net(no partitions)', round(nets[k], 1))
    print('total faces', len(faces))
