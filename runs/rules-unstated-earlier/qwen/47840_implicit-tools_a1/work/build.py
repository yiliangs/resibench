import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from geom import DATA, outline, cores, to_uv, to_xy, theta

FACADE = 0.3

# tunable lines (uv frame)
P = dict(
    a=11.9,    # U0 living east edge / annex west
    b=14.45,   # U1 | U2
    c=7.7,     # U2 | U3 (east of strip)
    d=6.6,     # U3 C top
    e=9.05,    # U0 | U1 (west strip)
    f=14.9,    # U3 B2 west / annex east
    g=16.5,    # strip east end / C west
    h=15.25,   # balcony mouth
    i=3.6,     # U3 living | kitchen/bed1
    j=5.0,     # U1 hall east (west part)
    k=3.0,     # U1 beds | hall
    m=3.3,     # U0 beds | hall/kitchen
    n=5.5,     # U0 hall east / corridor west end
    o=5.5,     # corridor strip south
    p=7.0,     # corridor strip north / elevator bottom
    q=8.86,    # stub north
    r=2.6,     # U3 bath | hall
    s=19.0,    # U3 kitchen | bed1
    t=19.4,    # U2 hall/kitchen/bath | bed2
    u=16.4,    # U2 hall | kitchen/bath
    v=17.4,    # U2 bed1 | living
    w=12.9,    # U2 hall north | bed1
    x=11.3,    # U1 living | dining
    y=13.6,    # U1 storage | kitchen
    z=14.2,    # U1 hall | bath
)

def make_walls(P):
    a,b,c,d,e,f,g,h,i,j,k,m,n,o,p,q,r,s,t,u,v,w,x,y,z = (P[key] for key in 'abcdefghijkmnopqrstuvwxyz')
    W = []
    def wall(pts, th): W.append((pts, th))
    # demising / corridor
    wall([(-0.2, e), (n, e)], 0.2)
    wall([(n, o), (n, e)], 0.2)
    wall([(n, o), (a, o)], 0.2)
    wall([(a, o), (f, o)], 0.2)
    wall([(f, o), (g, o)], 0.2)
    wall([(a, 0.15), (a, o)], 0.2)
    wall([(f, 0.15), (f, o)], 0.2)
    wall([(g, o), (g, d)], 0.2)
    wall([(g, p), (g, c)], 0.2)
    wall([(10.71, p), (g, p)], 0.15)
    wall([(g, c), (22.55, c)], 0.2)
    wall([(g, d), (22.55, d)], 0.2)
    wall([(b, 11.4), (b, 16.64)], 0.2)
    wall([(b - 0.1, 16.45), (15.6, 16.45)], 0.15)
    # core walls
    wall([(6.72, 11.45), (b + 0.1, 11.45)], 0.1)
    wall([(14.05, 8.9), (14.05, 10.0)], 0.1)
    wall([(13.65, 10.0), (13.65, 11.45)], 0.1)
    wall([(6.72, 8.9), (6.72, 11.45)], 0.1)
    wall([(n, q), (7.76, q)], 0.1)
    wall([(7.76, 8.65), (8.88, 8.65)], 0.1)
    wall([(8.88, q), (9.12, q)], 0.1)
    wall([(9.07, p), (9.07, 8.9)], 0.1)
    wall([(10.76, p), (10.76, 8.85)], 0.1)
    wall([(9.12, 6.925), (10.71, 6.925)], 0.1)
    wall([(10.76, 8.85), (14.05, 8.85)], 0.1)
    wall([(14.0, p), (14.0, 8.85)], 0.1)
    # U0 internal
    wall([(m, 0.15), (m, e)], 0.1)
    wall([(-0.2, 3.7), (m, 3.7)], 0.1)
    wall([(-0.2, 5.5), (m, 5.5)], 0.1)
    wall([(m, 4.0), (6.76, 4.0)], 0.1)
    wall([(6.76, 4.0), (6.76, o)], 0.1)
    wall([(m, 2.6), (5.9, 2.6)], 0.0)
    wall([(5.9, 0.15), (5.9, 2.6)], 0.0)
    # U1 internal
    wall([(k, e), (k, 16.5)], 0.1)
    wall([(-0.2, 12.3), (k, 12.3)], 0.1)
    wall([(k, z), (j, z)], 0.1)
    wall([(j, 11.4), (j, z)], 0.1)
    wall([(j, 12.2), (6.76, 12.2)], 0.1)
    wall([(6.76, 11.4), (6.76, 12.2)], 0.1)
    wall([(6.76, 12.2), (6.76, y)], 0.1)
    wall([(j, y), (6.76, y)], 0.1)
    wall([(6.76, y), (7.9, y)], 0.1)
    wall([(7.9, y), (7.9, 16.5)], 0.1)
    wall([(j, z), (j, 16.5)], 0.1)
    # U2 internal
    wall([(u, p), (u, 11.4)], 0.1)
    wall([(u, 9.6), (t, 9.6)], 0.1)
    wall([(t, p), (t, 11.4)], 0.1)
    wall([(u, 11.4), (t, 11.4)], 0.1)
    wall([(b, w), (v, w)], 0.1)
    wall([(v, 11.4), (v, 16.5)], 0.1)
    wall([(t, 11.4), (22.55, 11.4)], 0.1)
    # U3 internal
    wall([(g, 0.15), (g, o)], 0.1)
    wall([(f, r), (g, r)], 0.1)
    wall([(g, i), (22.55, i)], 0.1)
    wall([(s, i), (s, d)], 0.1)
    # balcony mouth
    wall([(9.0, h), (b + 0.1, h)], 0.15)
    wall([(9.0, h), (9.0, 16.45)], 0.15)
    return W

def make_labels(P):
    a,b,c,d,e,f,g,h,i,j,k,m,n,o,p,q,r,s,t,u,v,w,x,y,z = (P[key] for key in 'abcdefghijkmnopqrstuvwxyz')
    return [
        (((a + 6.76) / 2, 2.5), 'living', 0),
        ((4.5, 1.4), 'kitchen', 0),
        ((m / 2, (5.5 + e) / 2), 'bedroom', 0),
        ((m / 2, 2.0), 'bedroom', 0),
        ((m / 2, 4.6), 'bathroom', 0),
        (((m + n) / 2, (4.0 + e) / 2), 'corridor', 0),
        ((9.5, 13.0), 'living', 1),
        ((k / 2, 14.3), 'bedroom', 1),
        ((k / 2, (e + 12.3) / 2), 'bedroom', 1),
        ((6.6, 15.0), 'kitchen', 1),
        (((k + j) / 2, (z + 16.33) / 2), 'bathroom', 1),
        ((6.1, 12.9), 'storeroom', 1),
        (((k + j) / 2, (e + z) / 2), 'corridor', 1),
        ((12.2, (h + 18.4) / 2), 'balcony', 1),
        (((a + f) / 2, 2.5), 'balcony', 0),
        (((v + 22.39) / 2, 14.5), 'living', 2),
        (((b + v) / 2, (w + 16.33) / 2), 'bedroom', 2),
        (((t + 22.39) / 2, (c + 11.4) / 2), 'bedroom', 2),
        (((u + t) / 2, 8.3), 'kitchen', 2),
        (((u + t) / 2, 10.5), 'bathroom', 2),
        ((12.3, 7.9), 'storeroom', 2),
        (((b + u) / 2, 9.5), 'corridor', 2),
        (((g + 22.39) / 2, (0.3 + i) / 2), 'living', 3),
        (((s + 22.39) / 2, (i + d) / 2), 'bedroom', 3),
        (((g + s) / 2, (i + d) / 2), 'kitchen', 3),
        (((f + g) / 2, (0.3 + r) / 2), 'bathroom', 3),
        (((f + g) / 2, (r + o) / 2), 'corridor', 3),
        ((10.0, (o + p) / 2), 'corridor', None),
    ]

def make_doors(P):
    a,b,c,d,e,f,g,h,i,j,k,m,n,o,p,q,r,s,t,u,v,w,x,y,z = (P[key] for key in 'abcdefghijkmnopqrstuvwxyz')
    return [
        ((n, (o + e) / 2), 1.0, 'entrance', (0, 1)),
        ((6.1, q), 1.0, 'entrance', (1, 0)),
        ((15.2, p), 1.0, 'entrance', (1, 0)),
        (((f + g) / 2, o), 1.0, 'entrance', (1, 0)),
        ((7.3, q), 1.2, 'room', (1, 0)),
        ((9.9, 6.925), 1.1, 'room', (1, 0)),
        ((m, 3.2), 0.85, 'room', (0, 1)),
        ((m, 4.6), 0.85, 'room', (0, 1)),
        ((m, (5.5 + e) / 2), 0.85, 'room', (0, 1)),
        ((4.4, 4.0), 0.85, 'room', (1, 0)),
        ((k, (e + 12.3) / 2), 0.85, 'room', (0, 1)),
        ((k, 13.2), 0.85, 'room', (0, 1)),
        (((k + j) / 2, z), 0.85, 'room', (1, 0)),
        ((j, 12.9), 0.85, 'room', (0, 1)),
        ((j, 13.9), 0.85, 'room', (0, 1)),
        ((6.76, 11.8), 0.85, 'room', (0, 1)),
        ((7.9, 15.0), 0.85, 'room', (0, 1)),
        ((12.0, h), 0.9, 'room', (1, 0)),
        ((a, 2.5), 0.9, 'room', (0, 1)),
        ((u, 8.3), 0.85, 'room', (0, 1)),
        ((u, 10.5), 0.85, 'room', (0, 1)),
        (((b + v) / 2 + 0.3, w), 0.85, 'room', (1, 0)),
        ((v, 12.2), 0.85, 'room', (0, 1)),
        (((t + 22.39) / 2, 11.4), 0.85, 'room', (1, 0)),
        ((12.0, p), 0.85, 'room', (1, 0)),
        (((f + g) / 2, r), 0.85, 'room', (1, 0)),
        ((g, (r + i) / 2), 0.85, 'room', (0, 1)),
        ((g, (i + d) / 2), 0.85, 'room', (0, 1)),
        (((g + s) / 2, i), 0.85, 'room', (1, 0)),
        (((s + 22.39) / 2, i), 0.85, 'room', (1, 0)),
    ]

def build(walls, labels, doors, facade, frame='uv', verbose=True):
    if frame == 'uv':
        ol = Polygon([to_uv(p) for p in DATA['outline']])
        cs = [Polygon([to_uv(p) for p in poly.exterior.coords]) for _, poly in cores]
        tf = lambda p: p
    else:
        ol = outline
        cs = [poly for _, poly in cores]
        tf = lambda p: p
    inner = ol.buffer(-facade, join_style=2)
    wbufs = []
    zero = []
    for pts, t in walls:
        ls = LineString([tf(p) for p in pts])
        if t > 0:
            wbufs.append(ls.buffer(t / 2, cap_style=2))
        else:
            zero.append(ls)
    openings = []
    for (p, w, k, d) in doors:
        px, py = tf(p)
        dx, dy = d
        nrm = math.hypot(dx, dy)
        dx, dy = dx / nrm, dy / nrm
        hw = w / 2
        nx, ny = -dy, dx
        rect = Polygon([(px - dx * hw - nx * 0.4, py - dy * hw - ny * 0.4),
                        (px + dx * hw - nx * 0.4, py + dy * hw - ny * 0.4),
                        (px + dx * hw + nx * 0.4, py + dy * hw + ny * 0.4),
                        (px - dx * hw + nx * 0.4, py - dy * hw + ny * 0.4)])
        openings.append(rect)
    wu = unary_union(wbufs)
    cu = unary_union(cs)
    free = inner.difference(wu).difference(cu)
    polys = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    if zero:
        nxt = []
        for poly in polys:
            ring = LineString(poly.exterior.coords)
            net = unary_union([ring] + [zl for zl in zero if poly.intersects(zl)])
            faces = list(polygonize(net))
            faces = [f for f in faces if poly.contains(f.representative_point())]
            if faces:
                nxt.extend(faces)
            else:
                nxt.append(poly)
        polys = nxt
    polys = [p for p in polys if p.area > 0.05]
    assigned = []
    for poly in polys:
        lab = None
        for (p, t, u) in labels:
            if poly.contains(Point(tf(p))):
                lab = (t, u)
                break
        assigned.append((poly, lab))
    unlabeled = [(round(p.area, 2), tuple(round(c, 2) for c in p.centroid.coords[0])) for p, l in assigned if l is None]
    if verbose:
        print('unlabeled regions:', unlabeled)
    areas = {}
    roomlist = {}
    for poly, lab in assigned:
        if lab is None:
            continue
        t, u = lab
        if t == 'balcony':
            continue
        areas[u] = areas.get(u, 0) + poly.area
        roomlist.setdefault(u, []).append((t, round(poly.area, 2)))
    if verbose:
        for u in sorted(areas, key=lambda xx: (xx is None, xx)):
            print('unit', u, 'net', round(areas[u], 2), roomlist.get(u))
    regs = [p for p, l in assigned]
    labs = [l for p, l in assigned]
    def reg_at(pt):
        for idx, p in enumerate(regs):
            if p.contains(Point(pt)) or p.distance(Point(pt)) < 1e-6:
                return idx
        return None
    adj = {idx: set() for idx in range(len(regs))}
    for (p, w, k, d), rect in zip(doors, openings):
        px, py = tf(p)
        dx, dy = d
        nrm = math.hypot(dx, dy); dx, dy = dx / nrm, dy / nrm
        nx, ny = -dy, dx
        ia = reg_at((px + nx * 0.2, py + ny * 0.2))
        ib = reg_at((px - nx * 0.2, py - ny * 0.2))
        if ia is None or ib is None:
            pa, pb = Point(px + nx * 0.2, py + ny * 0.2), Point(px - nx * 0.2, py - ny * 0.2)
            core_side = cu.contains(pa) or cu.contains(pb)
            if verbose and not core_side: print('DOOR MISSED', p, ia, ib)
            continue
        adj[ia].add(ib); adj[ib].add(ia)
    # open-plan (zero thickness) adjacency
    for zl in zero:
        for frac in (0.25, 0.5, 0.75):
            pt = zl.interpolate(frac, normalized=True)
            dx, dy = zl.coords[-1][0] - zl.coords[0][0], zl.coords[-1][1] - zl.coords[0][1]
            nrm = math.hypot(dx, dy); dx, dy = dx / nrm, dy / nrm
            nx, ny = -dy, dx
            ia = reg_at((pt.x + nx * 0.05, pt.y + ny * 0.05))
            ib = reg_at((pt.x - nx * 0.05, pt.y - ny * 0.05))
            if ia is not None and ib is not None:
                adj[ia].add(ib); adj[ib].add(ia)
    ok = True
    if verbose:
        pub = [idx for idx, l in enumerate(labs) if l == ('corridor', None)]
        seen = set(pub)
        stack = list(pub)
        while stack:
            xx = stack.pop()
            for yy in adj[xx]:
                if yy not in seen:
                    seen.add(yy); stack.append(yy)
        for u in [0, 1, 2, 3]:
            missing = [labs[idx] for idx in range(len(regs)) if labs[idx] and labs[idx][1] == u and idx not in seen]
            if missing:
                ok = False
                print('unit', u, 'unreachable:', missing)
        # staircase reachable from corridor via its door
    return assigned, areas, adj, labs, regs, ok

def report(P, verbose=True):
    W = make_walls(P); L = make_labels(P); D = make_doors(P)
    assigned, areas, adj, labs, regs, ok = build(W, L, D, FACADE, 'uv', verbose)
    targets = {0: 76, 1: 78, 2: 73, 3: 41}
    for u in targets:
        dev = areas.get(u, 0) - targets[u]
        print(f'unit {u}: net {areas.get(u,0):.2f} target {targets[u]} dev {dev:+.2f} ({dev/targets[u]*100:+.1f}%)')
    return areas

if __name__ == '__main__':
    report(P)
