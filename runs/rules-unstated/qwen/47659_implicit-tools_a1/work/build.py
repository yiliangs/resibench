import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split

outline = [[8.99,15.81],[12.01,15.15],[12.31,15.09],[12.15,14.38],[14.78,13.81],[14.87,14.24],[14.93,14.53],[18.25,13.81],[18.2,13.59],[20.77,13.03],[20.98,12.98],[21.28,12.92],[21.14,12.28],[24.09,11.64],[24.38,11.57],[23.49,7.49],[23.45,7.3],[24.22,7.13],[23.57,4.13],[22.83,4.29],[22.77,4.04],[21.96,0.29],[21.89,0.0],[18.1,0.83],[17.8,0.89],[18.1,2.27],[17.75,2.35],[17.35,2.44],[17.31,2.25],[13.97,2.97],[14.02,3.17],[11.93,3.62],[10.52,3.93],[8.44,4.38],[8.39,4.17],[5.07,4.89],[5.12,5.1],[4.35,5.26],[4.11,4.14],[4.05,3.85],[0.29,4.67],[0.0,4.73],[0.94,9.03],[0.11,9.21],[0.24,9.81],[0.77,12.23],[1.55,12.06],[1.6,12.31],[1.63,12.41],[2.09,14.56],[2.42,16.06],[2.48,16.35],[5.73,15.64],[5.87,16.29],[6.16,16.23],[8.95,15.62]]
elev = [[12.71,6.96],[11.17,7.3],[11.51,8.87],[13.05,8.53]]
stair = [[11.34,10.43],[12.17,14.22],[14.7,13.67],[13.86,9.85],[14.21,9.77],[14.43,9.72],[14.15,8.43],[13.37,8.6],[13.41,8.76],[11.57,9.16],[11.58,9.19],[11.28,9.25],[11.24,9.08],[10.48,9.24],[10.76,10.56],[11.0,10.5]]

th = math.atan2(-4.73, 21.89)
c, s = math.cos(th), math.sin(th)
def uv(p): return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)
def xy(p): return [round(p[0]*c - p[1]*s, 2), round(p[0]*s + p[1]*c, 2)]

FACADE = 0.25

# walls in uv frame: (path, thickness)
W = [
    # core walls
    ([[8.29,11.25],[8.29,12.59]], 0.12),
    ([[8.885,12.59],[8.885,16.47]], 0.2),
    ([[11.475,12.55],[11.475,16.47]], 0.2),
    ([[11.475,12.55],[12.05,12.55]], 0.2),
    ([[12.05,11.23],[12.05,12.55]], 0.2),
    ([[8.29,11.245],[9.07,11.245],[9.07,11.426],[9.378,11.426]], 0.2),
    ([[9.378,11.397],[11.257,11.397],[11.257,11.23],[12.05,11.23]], 0.2),
    ([[9.376,9.49],[9.376,11.10]], 0.2),
    ([[9.376,9.49],[12.05,9.49]], 0.2),
    ([[10.953,9.49],[10.953,11.10]], 0.2),
    ([[9.376,11.25],[10.953,11.25]], 0.3),
    # public corridor
    ([[6.95,8.10],[6.95,12.59]], 0.12),
    ([[6.95,8.10],[12.05,8.10]], 0.15),
    ([[6.95,12.59],[8.885,12.59]], 0.15),
    ([[12.05,8.10],[12.05,11.23]], 0.15),
    # demising below corridor (unit0 dining strip | unit1)
    ([[12.05,6.0],[12.05,8.10]], 0.2),
    # unit 0
    ([[3.10,10.56],[3.10,16.32]], 0.10),
    ([[3.10,6.0],[3.10,10.56]], 0.0),
    ([[-1.0,10.56],[6.95,10.56]], 0.10),
    ([[3.10,12.56],[6.95,12.56]], 0.10),
    ([[3.10,15.06],[6.95,15.06]], 0.10),
    ([[6.95,12.59],[6.95,16.32]], 0.10),
    ([[-1.03,9.025],[-1.03,12.117]], 0.2),
    ([[2.25,16.32],[8.88,16.32]], 0.3),
    # unit 1
    ([[12.05,8.10],[14.36,8.10]], 0.0),
    ([[14.36,6.0],[14.36,8.10]], 0.0),
    ([[14.36,8.10],[14.36,12.56]], 0.18),
    ([[14.36,10.56],[21.4,10.56]], 0.18),
    ([[17.25,10.56],[17.25,16.32]], 0.18),
    ([[12.05,12.56],[14.36,12.56]], 0.18),
    ([[17.25,13.36],[21.4,13.36]], 0.18),
    ([[19.26,13.36],[19.26,16.46]], 0.18),
    ([[21.28,8.95],[21.28,12.15]], 0.3),
    ([[11.475,16.32],[18.07,16.32]], 0.3),
]

# labels in uv: (point, type, unit)
L = [
    ((1.0,7.5), 'living', 0),
    ((5.0,9.0), 'dining', 0),
    ((1.0,13.5), 'bedroom', 0),
    ((5.0,11.5), 'corridor', 0),
    ((5.0,13.8), 'kitchen', 0),
    ((5.0,15.6), 'storeroom', 0),
    ((7.9,14.5), 'bathroom', 0),
    ((-1.45,10.5), 'balcony', 0),
    ((6.5,16.95), 'balcony', 0),
    ((19.0,7.5), 'living', 1),
    ((13.2,7.2), 'dining', 1),
    ((13.2,10.5), 'corridor', 1),
    ((15.8,13.5), 'bedroom', 1),
    ((19.2,12.0), 'kitchen', 1),
    ((18.2,14.8), 'bathroom', 1),
    ((20.2,14.8), 'storeroom', 1),
    ((11.5,10.3), 'storeroom', 1),
    ((21.75,10.5), 'balcony', 1),
    ((13.0,16.95), 'balcony', 1),
    ((7.6,10.0), 'corridor', None),
]

# doors in uv: (point, width, kind)
D = [
    ((8.29,11.9), 0.9, 'entrance'),
    ((6.95,11.6), 1.0, 'entrance'),
    ((12.05,8.78), 1.0, 'entrance'),
    ((3.10,11.5), 0.85, 'room'),
    ((5.0,10.56), 1.0, 'room'),
    ((5.0,12.56), 0.85, 'room'),
    ((5.0,15.06), 0.8, 'room'),
    ((6.95,13.5), 0.8, 'room'),
    ((-1.03,9.8), 0.8, 'room'),
    ((2.65,16.32), 0.8, 'room'),
    ((13.2,12.56), 0.85, 'room'),
    ((19.2,10.56), 0.9, 'room'),
    ((18.2,13.36), 0.8, 'room'),
    ((20.2,13.36), 0.8, 'room'),
    ((12.05,10.7), 0.7, 'room'),
    ((21.28,9.8), 0.8, 'room'),
    ((14.5,16.32), 0.8, 'room'),
]

def build():
    ol = Polygon(outline)
    inner = ol.buffer(-FACADE)
    wallgeoms = []
    zero = []
    for path, t in W:
        pts = [xy(p) for p in path]
        if t == 0:
            zero.append(LineString(pts))
        else:
            wallgeoms.append(LineString(pts).buffer(t/2, cap_style=2, join_style=2))
    cores = [Polygon(elev), Polygon(stair)]
    solids = unary_union(wallgeoms + cores)
    free = inner.difference(solids)
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    for zl in zero:
        new = []
        for p in polys:
            if zl.intersects(p):
                parts = split(p, zl)
                new.extend(g for g in parts.geoms if g.geom_type == 'Polygon')
            else:
                new.append(p)
        polys = new
    return ol, inner, solids, polys, wallgeoms, cores

def report():
    ol, inner, solids, polys, wallgeoms, cores = build()
    labels_xy = [(xy(p), t, u) for p, t, u in L]
    used = [False]*len(polys)
    net = {0:0.0, 1:0.0}
    print('--- spaces ---')
    for pt, t, u in labels_xy:
        hits = [i for i, p in enumerate(polys) if p.covers(Point(pt))]
        if len(hits) != 1:
            print('LABEL PROBLEM', pt, t, u, hits)
            continue
        i = hits[0]
        used[i] = True
        a = polys[i].area
        print(f'{t:10s} unit={u} area={a:6.2f} at={pt}')
        if u is not None and t != 'balcony':
            net[u] += a
    print('net unit0 = %.2f (target 94), unit1 = %.2f (target 93)' % (net[0], net[1]))
    unlab = [(round(polys[i].area,3), [round(v,2) for v in polys[i].representative_point().coords[0]]) for i in range(len(polys)) if not used[i]]
    print('unlabeled:', unlab)
    labgeoms = [polys[i] for i in range(len(polys)) if used[i]]
    cov = unary_union(labgeoms + wallgeoms + cores + [ol.difference(inner)]).intersection(ol).area
    print('coverage = %.2f / %.2f = %.3f' % (cov, ol.area, cov/ol.area))
    # door checks: sides land in labeled spaces
    print('--- doors ---')
    for p, w, k in D:
        px = xy(p)
        # find wall direction near point
        best = None
        for path, t in W:
            if t == 0: continue
            ls = LineString([xy(q) for q in path])
            if ls.distance(Point(px)) < 0.02:
                best = (ls, t); break
        if best is None:
            print('DOOR NOT ON WALL', px, k); continue
        ls, t = best
        d = ls.interpolate(ls.project(Point(px)))
        # tangent
        pr = ls.project(Point(px))
        p1 = ls.interpolate(max(0, pr-0.05)); p2 = ls.interpolate(min(ls.length, pr+0.05))
        tx, ty = p2.x-p1.x, p2.y-p1.y
        n = (-ty, tx); nl = math.hypot(*n); n = (n[0]/nl, n[1]/nl)
        off = t/2 + 0.06
        sides = []
        for sgn in (1,-1):
            q = Point(px[0]+sgn*n[0]*off, px[1]+sgn*n[1]*off)
            hit = None
            for j,(lp,t2,u2) in enumerate(labels_xy):
                idx = [i for i,p in enumerate(polys) if p.covers(Point(lp))]
                if idx and polys[idx[0]].covers(q):
                    hit = (t2,u2); break
            sides.append(hit)
        print(f'{k:9s} {px} w={w} sides={sides}')

def emit():
    out = {
        'facade': FACADE,
        'walls': [{'path': [xy(p) for p in path], 'thickness': t} for path, t in W],
        'labels': [],
        'doors': [{'at': xy(p), 'width': w, 'kind': k} for p, w, k in D],
    }
    for p, t, u in L:
        lab = {'at': xy(p), 'type': t}
        if u is not None:
            lab['unit'] = u
        out['labels'].append(lab)
    with open('/home/agent/work/layout.json', 'w') as f:
        json.dump(out, f)
    print('wrote layout.json')

if __name__ == '__main__':
    report()
    emit()
