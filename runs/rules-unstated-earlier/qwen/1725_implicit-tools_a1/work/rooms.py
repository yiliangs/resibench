import build as b
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union

b.P.update(F=0.2, a=4.8, m=11.9, b=40.0, cw=1.25, e=0.6)
TP = 0.1  # partition

# rooms: unit -> list of dict(type, box=(x0,y0,x1,y1), open=bool pair handled via OPEN)
ROOMS = {
 0: [
   ('living',   [(4.8, 11.5, 10.3, 15.6), (4.8, 15.6, 7.0, 17.15), (9.67, 9.21, 10.3, 11.5)]),
   ('kitchen',  (7.0, 15.6, 10.08, 17.15)),
   ('corridor', (10.3, 9.21, 11.7, 17.15)),
   ('bedroom',  [(11.7, 9.21, 14.53, 13.0), (14.53, 9.21, 16.5, 11.9)]),
   ('bathroom', (11.7, 15.0, 14.53, 17.15)),
   ('storeroom',(11.7, 13.0, 14.53, 15.0)),
 ],
 1: [
   ('corridor', (15.9, 16.6, 28.2, 18.17)),
   ('living',   (15.9, 13.25, 24.96, 16.6)),
   ('kitchen',  (24.96, 13.25, 28.2, 16.6)),
   ('bedroom',  [(14.53, 18.17, 19.5, 23.73), (19.5, 20.63, 21.1, 22.32)]),
   ('bedroom',  (19.5, 18.17, 24.96, 20.63)),
   ('bathroom', (28.2, 16.0, 31.19, 18.17)),
   ('storeroom',(28.2, 13.25, 31.19, 16.0)),
 ],
 2: [
   ('corridor', [(16.5, 10.9, 29.94, 11.9), (29.94, 9.5, 36.8, 10.8)]),
   ('living',   (16.5, 7.6, 24.7, 10.9)),
   ('kitchen',  (24.7, 6.48, 27.5, 10.9)),
   ('bedroom',  (27.5, 7.29, 31.54, 10.9)),
   ('bedroom',  (31.54, 5.45, 35.3, 9.5)),
   ('bathroom', (35.3, 5.28, 36.8, 9.5)),
   ('bedroom',  (36.8, 4.16, 40.0, 9.5)),
   ('bathroom', (36.8, 9.5, 40.0, 12.05)),
   ('storeroom',(36.8, 13.4, 40.0, 16.53)),
 ],
 3: [
   ('corridor', [(40.8, 12.2, 45.0, 13.4), (45.0, 12.2, 47.0, 13.4), (43.8, 13.4, 45.0, 17.0)]),
   ('living',   (40.0, 4.16, 45.0, 12.2)),
   ('bedroom',  (45.0, 5.24, 47.0, 12.2)),
   ('kitchen',  (47.0, 10.16, 50.16, 13.93)),
   ('bedroom',  (40.0, 13.4, 43.8, 17.0)),
   ('bedroom',  (45.0, 13.4, 48.6, 20.37)),
   ('bathroom', (48.6, 13.93, 50.16, 18.07)),
   ('bathroom', (41.0, 17.0, 45.0, 20.37)),
   ('storeroom',(36.8, 17.0, 41.0, 20.37)),
 ],
 4: [
   ('corridor', [(5.2, 18.4, 6.2, 24.5), (1.0, 18.4, 5.2, 19.8)]),
   ('living',   [(-1.46, 10.36, 4.8, 18.4), (-1.46, 18.4, 1.0, 22.0)]),
   ('kitchen',  (1.0, 19.8, 5.2, 22.5)),
   ('bedroom',  (6.2, 18.4, 10.08, 21.3)),
   ('bedroom',  (6.2, 21.3, 10.08, 24.5)),
   ('bathroom', (1.0, 22.5, 5.2, 25.47)),
   ('storeroom',(-1.46, 22.0, 1.0, 25.47)),
 ],
}
# open-plan pairs (zero thickness) between room indices within a unit
OPEN = {0: [(0, 1)], 1: [(1, 2)], 2: [(1, 2)], 3: [], 4: [(1, 2)]}

def _boxes(spec):
    if isinstance(spec, list):
        return spec
    return [spec]

def room_polys(unit, regs):
    ur = regs[f'u{unit}']
    polys = []
    for typ, spec in ROOMS[unit]:
        g = unary_union([box(*bx) for bx in _boxes(spec)]).intersection(ur)
        polys.append((typ, g))
    return polys

def partitions(unit, regs):
    rp = room_polys(unit, regs)
    ur = regs[f'u{unit}']
    opens = OPEN.get(unit, [])
    open_edges = []
    for (i, j) in opens:
        for s in b.shared(rp[i][1], rp[j][1]):
            open_edges.append(s)
    open_buf = unary_union(open_edges) if open_edges else None
    walls = []
    for i, (typ, poly) in enumerate(rp):
        if poly.is_empty:
            continue
        bd = poly.boundary.difference(ur.boundary.buffer(0.02))
        if open_buf is not None:
            bd = bd.difference(open_buf)
        for s in b._lines(bd):
            if s.length > 0.06:
                walls.append((list(s.coords), TP, f'u{unit}:r{i}'))
    # explicit open-plan separators (zero thickness)
    for (i, j) in opens:
        for s in b.shared(rp[i][1], rp[j][1]):
            walls.append((list(s.coords), 0.0, f'u{unit}:open{i}|{j}'))
    return walls

def all_walls(regs):
    w = b.auto_walls(regs) + b.extra_walls(b.P) + b.perimeter_walls(regs)
    for u in ROOMS:
        w += partitions(u, regs)
    return w

def measure():
    regs = b.regions(b.P)
    walls = all_walls(regs)
    print('UNIT NETS:')
    for u in ROOMS:
        net = b.net_region(regs[f'u{u}'], walls, b.P).area
        print(f'  u{u} net {net:.1f}')
    print('ROOM AREAS:')
    for u in ROOMS:
        rp = room_polys(u, regs)
        # erode each room by partition half + facade + demising via unit walls
        uw = [w for w in walls if w[2].startswith(f'u{u}:') or f'u{u}|' in w[2] or w[2].endswith(f'|u{u}')]
        for idx, (typ, g) in enumerate(rp):
            cuts = [LineString(c).buffer(t/2, cap_style=2, join_style=2) for c, t, tag in walls if t > 0]
            rr = g.difference(unary_union(cuts)).difference(b.facade_band(b.P))
            print(f'  u{u} {typ:9s} {rr.area:5.1f}  centroid {[round(v,2) for v in g.representative_point().coords[0]]}')

if __name__ == '__main__':
    measure()
