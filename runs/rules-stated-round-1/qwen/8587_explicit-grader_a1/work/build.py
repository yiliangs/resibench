import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
poly = Polygon(inp['outline'])
pts = inp['outline']
edges = []
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    edges.append((L, ang))
edges.sort(reverse=True)
theta = math.radians(edges[0][1]-180)
U = (math.cos(theta), math.sin(theta)); N = (-math.sin(theta), math.cos(theta))
def xy(s, n): return (round(s*U[0]+n*N[0], 2), round(s*U[1]+n*N[1], 2))
def sn(p): return (p[0]*U[0]+p[1]*U[1], p[0]*N[0]+p[1]*N[1])

FAC = 0.3
cores = []
for c in inp['cores']:
    cp = c['polygon'] if isinstance(c['polygon'], list) else c['polygon']['exterior']
    cs = [sn(p) for p in cp]
    cores.append({'type': c['type'], 'poly': Polygon(cp),
                  's0': min(x[0] for x in cs), 's1': max(x[0] for x in cs),
                  'n0': min(x[1] for x in cs), 'n1': max(x[1] for x in cs)})
stairs = sorted([c for c in cores if c['type']=='staircase'], key=lambda c: c['s0'])
lifts  = sorted([c for c in cores if c['type']=='elevator'], key=lambda c: c['s0'])

walls = []   # (path_sn, thickness)
doors = []   # (at_sn, width, kind, dir_sn)
labels = []  # (at_sn, type, unit)

def wall(path, t): walls.append((path, t))
def door(at, w, kind, d): doors.append((at, w, kind, d))
def label(at, t, u=None): labels.append((at, t, u))

NS = 13.88          # south facade inner face (approx)
nL = 21.325         # living/bedroom south wall centre
nH = 19.9           # hall south wall centre
NORTH = 26.35        # extend walls into north facade

# stair walls
for st in stairs:
    wall([(st['s0']-0.09, 20.9), (st['s0']-0.09, NORTH)], 0.2)
    wall([(st['s1']+0.09, 13.62), (st['s1']+0.09, NORTH)], 0.2)
    wall([(st['s0']-0.2, st['n0']-0.10), (st['s1']+0.2, st['n0']-0.10)], 0.22)
# lift walls (U shape, north side covered by stair south wall)
for lf in lifts:
    wall([(lf['s0']-0.09, lf['n1']+0.22), (lf['s0']-0.09, lf['n0']-0.09),
          (lf['s1']+0.09, lf['n0']-0.09), (lf['s1']+0.09, lf['n1']+0.22)], 0.2)

# unit boundary centre lines
sW0 = -3.95
sE0 = stairs[0]['s0']-0.09      # stair A west wall
sW1 = stairs[0]['s1']+0.09      # stair A east wall
sM12 = 11.5
sE2 = stairs[1]['s0']-0.09
sW3 = stairs[1]['s1']+0.09
sM34 = 27.7
sE4 = stairs[2]['s0']-0.09
sW5 = stairs[2]['s1']+0.09
sE5 = 43.85

wall([(sM12, 13.62), (sM12, NORTH)], 0.3)
wall([(sM34, 13.62), (sM34, NORTH)], 0.3)

# units: (s0, s1, entrance_side, target, wl, wk, wb, nb)
units = [
    dict(s0=sW0, s1=sE0, side='E', target=61, wl=3.2, wk=2.8, wb=1.8, nb=14.5),
    dict(s0=sW1, s1=sM12, side='W', target=51, wl=3.6, wk=2.8, wb=1.8, nb=17.2),
    dict(s0=sM12, s1=sE2, side='E', target=62, wl=3.6, wk=2.8, wb=1.8, nb=15.95),
    dict(s0=sW3, s1=sM34, side='W', target=53, wl=3.6, wk=2.8, wb=1.8, nb=17.1),
    dict(s0=sM34, s1=sE4, side='E', target=53, wl=3.6, wk=2.8, wb=1.8, nb=17.18),
    dict(s0=sW5, s1=sE5, side='W', target=61, wl=3.6, wk=2.8, wb=1.8, nb=15.85),
]

def build(u, idx):
    s0, s1, side = u['s0'], u['s1'], u['side']
    L = s1 - s0
    wl, wk, wb, nb = u['wl'], u['wk'], u['wb'], u['nb']
    # mirror helper: local coordinate a in [0,L] measured from entrance side
    def X(a): return s0 + a if side=='W' else s1 - a
    # living: entrance side north; bedroom other side north
    wall([(X(wl+0.075), nL), (X(wl+0.075), NORTH)], 0.15)          # living/bedroom divider
    wall([(s0, nL), (s1, nL)], 0.15)                                # north rooms / hall
    wall([(s0, nH), (s1, nH)], 0.15)                                # hall / south row
    wall([(s0, nb), (s1, nb)], 0.15)                                # balcony wall (full width)
    # south row dividers
    wall([(X(wk+0.075), nb), (X(wk+0.075), nH)], 0.15)
    wall([(X(wk+wb+0.225), nb), (X(wk+wb+0.225), nH)], 0.15)
    # end walls for units 0 and 5 handled outside; side walls exist (stair/demising)
    # doors
    door((X(0.0), 23.5), 1.0, 'entrance', (0,1))
    door((X(1.6), nL), 1.2, 'room', (1,0))                          # living-hall
    door((X(wl+0.15+(L-wl-0.15)/2), nL), 0.9, 'room', (1,0))        # bedroom-hall
    door((X(1.3), nH), 0.9, 'room', (1,0))                          # kitchen-hall
    door((X(wk+0.15+wb/2), nH), 0.85, 'room', (1,0))                # bath-hall
    door((X(L-0.6), nH), 0.85, 'room', (1,0))                       # store-hall
    door((X(1.3), nb), 0.9, 'room', (1,0))                          # kitchen-balcony
    # labels
    label((X(wl/2), 23.7), 'living', idx)
    label((X(wl+0.15+(L-wl-0.15)/2), 23.7), 'bedroom', idx)
    label((X(L/2), 20.6), 'corridor', idx)
    label((X(wk/2), (nb+nH)/2), 'kitchen', idx)
    label((X(wk+0.15+wb/2), (nb+nH)/2), 'bathroom', idx)
    label((X(L-0.55), (nb+nH)/2), 'storeroom', idx)

for i, u in enumerate(units):
    if i == 0: continue
    build(u, i)

# ---- unit 0 custom (west end: north facade inner face ~23.93) ----
nb0 = units[0]['nb']   # 14.5
# living north-west, hall north-east (entrance), bedroom south-west,
# kitchen mid-east, storeroom south-east-main, bath+passage+balcony in appendage
wall([(0.475, 19.825), (0.475, NORTH)], 0.15)          # living | hall
wall([(-3.95, 19.825), (sE0, 19.825)], 0.15)           # north rooms | south row
wall([(-0.925, nb0), (-0.925, 19.825)], 0.15)          # bedroom | kitchen/store
wall([(-0.925, 17.525), (sE0, 17.525)], 0.15)         # kitchen | store
wall([(-3.95, nb0), (sE0, nb0)], 0.15)                 # balcony wall main
wall([(sE0, 13.62), (sE0, 21.0)], 0.15)                # main | appendage
wall([(2.85, 13.62), (2.85, 19.475)], 0.15)            # passage | bath/balcony
wall([(2.85, 17.125), (4.951, 17.125)], 0.15)          # bath | appendage balcony
wall([(2.85, 19.475), (4.183, 19.475)], 0.15)          # bath north (nook open east)
wall([(sW0, nb0), (sW0, NORTH)], 0.2)                  # west end wall
door((sE0, 22.3), 1.0, 'entrance', (0,1))
door((0.475, 21.5), 1.0, 'room', (0,1))                # living-hall
door((sE0, 20.2), 0.9, 'room', (0,1))                  # hall-passage
door((-2.0, 19.825), 0.9, 'room', (1,0))               # bedroom-living
door((1.2, 19.825), 0.9, 'room', (1,0))                # kitchen-hall
door((-0.925, 16.0), 0.85, 'room', (0,1))              # store-bedroom
door((2.85, 17.8), 0.85, 'room', (0,1))                # bath-passage
door((2.85, 15.5), 0.9, 'room', (0,1))                 # appendage balcony-passage
door((-2.0, nb0), 0.9, 'room', (1,0))                  # bedroom-main balcony
door((sW0, 22.5), 0.9, 'room', (0,1))                  # living-west balcony
label((-1.8, 21.9), 'living', 0)
label((1.24, 22.6), 'corridor', 0)
label((-2.5, 17.2), 'bedroom', 0)
label((0.5, 18.7), 'kitchen', 0)
label((0.5, 16.0), 'storeroom', 0)
label((3.8, 18.3), 'bathroom', 0)
label((2.3, 15.0), 'corridor', 0)
label((-1.0, 14.15), 'balcony', 0)
label((3.9, 15.5), 'balcony', 0)
label((-4.25, 20.0), 'balcony', 0)
# unit 2 / 4 internal walls
wall([(sE2, units[2]['nb']), (sE2, 20.97)], 0.15)
wall([(sE4, units[4]['nb']), (sE4, 20.97)], 0.15)
label((sE2+0.5, 15.2), 'balcony', 2)
label((sE4+0.5, 15.2), 'balcony', 4)
# unit 5 east end wall from nb5 up, door bedroom->east balcony
wall([(sE5, units[5]['nb']), (sE5, NORTH)], 0.2)
door((sE5, 22.5), 0.9, 'room', (0,1))
# balcony labels for units 1,3,5 (south strip)
label(((units[1]['s0']+units[1]['s1'])/2, (NS+units[1]['nb'])/2), 'balcony', 1)
label(((units[3]['s0']+units[3]['s1'])/2, (NS+units[3]['nb'])/2), 'balcony', 3)
label(((units[5]['s0']+units[5]['s1'])/2+1.0, (NS+units[5]['nb'])/2), 'balcony', 5)
label((43.99, 21.63), 'balcony', 5)

def convert():
    facade = poly.difference(poly.buffer(-FAC, join_style=2))
    wbands = []
    for path, t in walls:
        if t <= 0: continue
        ls = LineString([xy(s,n) for s,n in path])
        closed = path[0]==path[-1]
        wbands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    wu = unary_union(wbands)
    drects = []
    for at, w, kind, d in doors:
        p = xy(*at)
        dv = (d[0]*U[0]+d[1]*N[0], d[0]*U[1]+d[1]*N[1])
        ang = math.degrees(math.atan2(dv[1], dv[0]))
        # find wall thickness at door: max t of walls whose band contains point
        t = 0.2
        for path, tt in walls:
            ls = LineString([xy(s,n) for s,n in path])
            if ls.distance(Point(p)) < tt/2+0.02: t = max(t, tt)
        r = box(-w/2, -(t+0.08)/2, w/2, (t+0.08)/2)
        r = affinity.rotate(r, ang, origin=(0,0))
        r = affinity.translate(r, p[0], p[1])
        drects.append(r)
    solid = unary_union([facade, wu] + [c['poly'] for c in cores])
    spaces = poly.difference(solid)
    comps = [g for g in (spaces.geoms if spaces.geom_type=='MultiPolygon' else [spaces]) if g.area > 0.02]
    return comps, facade, wu, drects

def report(verbose=True):
    comps, facade, wu, drects = convert()
    lab_info = []
    used = set()
    for at, t, u in labels:
        p = Point(xy(*at))
        hit = [i for i,c in enumerate(comps) if c.contains(p)]
        lab_info.append((at, t, u, hit))
    net = {}
    areas = {}
    for at, t, u, hit in lab_info:
        if len(hit)!=1:
            if verbose: print('LABEL PROBLEM', at, t, u, hit)
            continue
        i = hit[0]
        if i in used and verbose: print('DOUBLE LABEL comp', i, t, u)
        used.add(i)
        a = comps[i].area
        areas[(u,t)] = a
        if u is not None and t!='balcony':
            net[u] = net.get(u,0)+a
    unlabeled = [(i, round(c.area,2)) for i,c in enumerate(comps) if i not in used]
    cover = unary_union([facade, wu] + [c['poly'] for c in cores] + [comps[i] for i in used]).intersection(poly).area
    if verbose:
        for u in range(6):
            tgt = inp['programme'][u]['net_area']
            print(f"unit {u}: net {net.get(u,0):.2f} target {tgt} dev {100*(net.get(u,0)-tgt)/tgt:+.1f}%")
            for (uu,t),a in sorted(areas.items()):
                if uu==u: print(f"   {t}: {a:.2f}")
        print('unlabeled comps:', unlabeled)
        print(f'coverage {100*cover/poly.area:.2f}%')
    return net, areas, comps, unlabeled, cover

if __name__ == '__main__':
    report()
