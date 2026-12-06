import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import ab2xy, xy2ab, OUT, CORES, DATA

FACADE = 0.40
W = []


def wall(pts, t):
    W.append((pts, t))


# stair enclosure: 0.20 wall whose inner face sits ~1.5 cm clear of the core
_ring = CORES[0].convex_hull.buffer(0.115, join_style=2, mitre_limit=4.0)
wall([xy2ab(x, y) for x, y in _ring.exterior.coords], 0.20)

# public landing + party wall north of it
wall([(7.80, 4.20), (7.80, 11.30)], 0.20)
wall([(7.80, 4.20), (11.90, 4.20)], 0.20)
wall([(11.90, 4.20), (11.90, 6.65)], 0.20)
wall([(10.00, 0.30), (10.00, 4.20)], 0.20)

# ---- unit 0 (south-west) ----
wall([(-0.10, 4.20), (7.80, 4.20)], 0.12)      # hall | bedrooms
wall([(2.20, 5.60), (7.80, 5.60)], 0.12)       # hall | wet zone
wall([(0.90, 4.20), (0.90, 7.60)], 0.12)       # kitchen east
wall([(-2.50, 7.60), (7.80, 7.60)], 0.12)      # living south band
wall([(4.20, 7.60), (4.20, 11.30)], 0.12)      # living | loggia
wall([(2.20, 5.60), (2.20, 7.60)], 0.12)       # hall leg | store
wall([(3.60, 5.60), (3.60, 7.60)], 0.12)       # store | wc
wall([(5.10, 5.60), (5.10, 7.60)], 0.12)       # wc | bath
wall([(3.30, 0.30), (3.30, 4.20)], 0.12)
wall([(6.60, 0.30), (6.60, 4.20)], 0.12)

# ---- unit 1 (north-east) ----
wall([(11.90, 4.20), (20.40, 4.20)], 0.12)
wall([(13.20, 0.30), (13.20, 4.20)], 0.12)
wall([(16.60, 0.30), (16.60, 4.20)], 0.12)
wall([(13.80, 5.60), (17.80, 5.60)], 0.12)
wall([(17.80, 4.20), (17.80, 5.60)], 0.12)
wall([(16.60, 5.60), (16.60, 11.30)], 0.12)
wall([(13.80, 5.60), (13.80, 11.30)], 0.12)
wall([(13.80, 8.40), (16.60, 8.40)], 0.12)
wall([(15.20, 5.60), (15.20, 8.40)], 0.12)
wall([(10.00, 9.10), (13.80, 9.10)], 0.12)
wall([(11.40, 9.10), (11.40, 11.30)], 0.12)

L = [
    ((1.00, 9.30), 'living', 0),
    ((-1.20, 6.20), 'kitchen', 0),
    ((1.60, 2.20), 'bedroom', 0),
    ((4.90, 2.20), 'bedroom', 0),
    ((8.20, 2.20), 'bedroom', 0),
    ((6.40, 6.60), 'bathroom', 0),
    ((4.40, 6.60), 'bathroom', 0),
    ((2.90, 6.60), 'storeroom', 0),
    ((4.00, 4.90), 'corridor', 0),
    ((6.00, 9.30), 'balcony', 0),

    ((11.60, 2.20), 'bedroom', 1),
    ((14.90, 2.20), 'bedroom', 1),
    ((18.40, 2.20), 'bedroom', 1),
    ((15.00, 4.90), 'corridor', 1),
    ((18.40, 7.20), 'living', 1),
    ((15.20, 9.70), 'kitchen', 1),
    ((14.50, 7.00), 'bathroom', 1),
    ((15.90, 7.00), 'storeroom', 1),
    ((9.40, 10.10), 'bathroom', 1),
    ((12.60, 10.10), 'balcony', 1),

    ((9.80, 5.40), 'corridor', None),
]

D = [
    ((7.80, 4.95), 1.00, 'entrance'),
    ((2.70, 4.20), 0.80, 'room'),
    ((4.90, 4.20), 0.80, 'room'),
    ((7.10, 4.20), 0.80, 'room'),
    ((2.90, 5.60), 0.70, 'room'),
    ((4.40, 5.60), 0.70, 'room'),
    ((6.40, 5.60), 0.80, 'room'),
    ((0.90, 6.60), 0.80, 'room'),
    ((1.58, 7.60), 0.90, 'room'),
    ((-0.80, 7.60), 1.20, 'room'),
    ((4.20, 9.50), 0.90, 'room'),

    ((11.90, 5.00), 1.00, 'entrance'),
    ((12.60, 4.20), 0.80, 'room'),
    ((14.80, 4.20), 0.80, 'room'),
    ((17.20, 4.20), 0.80, 'room'),
    ((17.15, 5.60), 0.90, 'room'),
    ((14.50, 5.60), 0.70, 'room'),
    ((15.90, 5.60), 0.70, 'room'),
    ((16.60, 9.70), 0.90, 'room'),
    ((10.90, 9.10), 0.80, 'room'),
    ((13.80, 10.10), 0.90, 'room'),

    ((10.10, 6.648), 1.00, 'room'),
]


def build():
    bands, walls_xy = [], []
    for pts, t in W:
        xy = [ab2xy(*p) for p in pts]
        walls_xy.append((xy, t))
        if t > 0:
            bands.append(LineString(xy).buffer(t / 2, cap_style=2, join_style=2))
    fb = OUT.difference(OUT.buffer(-FACADE))
    solid = unary_union(bands + [fb] + CORES)
    free = OUT.difference(solid)
    faces = [g for g in (free.geoms if hasattr(free, 'geoms') else [free])
             if g.area > 1e-9]
    return walls_xy, bands, fb, faces


def analyse(verbose=True):
    walls_xy, bands, fb, faces = build()
    problems = []
    for b, (pts, t) in zip(bands, W):
        for c in CORES:
            if b.intersection(c).area > 1e-6:
                problems.append(('wall overlaps core', pts, t))
    assigned = {}
    for (ab, typ, unit) in L:
        p = Point(ab2xy(*ab))
        hit = [i for i, f in enumerate(faces) if f.contains(p)]
        if len(hit) != 1:
            problems.append(('label', ab, typ, unit, hit))
            continue
        if hit[0] in assigned:
            problems.append(('duplicate face', ab, typ))
        assigned[hit[0]] = (typ, unit)

    graph = {i: set() for i in range(len(faces))}
    door_info = []
    for (ab, w, kind) in D:
        cx, cy = ab2xy(*ab)
        best = None
        for (xy, t) in walls_xy:
            if t <= 0:
                continue
            ls = LineString(xy)
            d = ls.distance(Point(cx, cy))
            if d < 0.02 and (best is None or d < best[0]):
                best = (d, xy, t)
        if best is None:
            problems.append(('door not on wall', ab))
            door_info.append((ab, kind, None))
            continue
        _, xy, t = best
        ls = LineString(xy)
        s = ls.project(Point(cx, cy))
        p0 = ls.interpolate(max(0, s - 0.01))
        p1 = ls.interpolate(min(ls.length, s + 0.01))
        tx, ty = p1.x - p0.x, p1.y - p0.y
        n = math.hypot(tx, ty)
        tx, ty = tx / n, ty / n
        nx, ny = -ty, tx
        touches = set()
        for sgn in (1, -1):
            for f in (-0.4, 0.0, 0.4):
                px = cx + nx * sgn * (t / 2 + 0.03) + tx * f * w
                py = cy + ny * sgn * (t / 2 + 0.03) + ty * f * w
                for i, fc in enumerate(faces):
                    if fc.contains(Point(px, py)):
                        touches.add(i)
        for i in touches:
            for j in touches:
                if i != j:
                    graph[i].add(j)
        door_info.append((ab, kind, sorted(touches)))
        if len(touches) < 2:
            problems.append(('door bridges <2 spaces', ab, kind, sorted(touches)))

    start = [i for i, (ty, un) in assigned.items() if un is None and ty == 'corridor']
    seen = set(start)
    stack = list(start)
    while stack:
        u = stack.pop()
        for v in graph[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    for i, (ty, un) in assigned.items():
        if i not in seen:
            problems.append(('unreachable', ty, un,
                             xy2ab(*faces[i].representative_point().coords[0])))

    tot = {0: 0.0, 1: 0.0, None: 0.0}
    bal = {0: 0.0, 1: 0.0}
    rooms = {0: [], 1: []}
    rows = []
    for i, f in enumerate(faces):
        if i in assigned:
            ty, un = assigned[i]
            rows.append((un, ty, f.area, xy2ab(*f.representative_point().coords[0])))
            if ty == 'balcony':
                bal[un] += f.area
            else:
                tot[un] += f.area
            if un is not None:
                rooms[un].append(ty)
        elif f.area > 0.05:
            rows.append(('--', 'UNLABELLED', f.area,
                         xy2ab(*f.representative_point().coords[0])))
    if verbose:
        for un, ty, a, c in sorted(rows, key=lambda r: (str(r[0]), r[1])):
            print(f'{str(un):>4} {ty:<11} {a:7.2f}   ({c[0]:6.2f},{c[1]:6.2f})')
        print('net unit0 %.2f / 88   net unit1 %.2f / 97   public %.2f'
              % (tot[0], tot[1], tot[None]))
        print('balconies', {k: round(v, 2) for k, v in bal.items()})
        for un in (0, 1):
            r = rooms[un]
            conv = r.count('living') + r.count('bedroom') + 0.5 * r.count('kitchen')
            print(f'unit {un}: rooms convention {conv}  ({sorted(r)})')
        unlab = sum(f.area for i, f in enumerate(faces) if i not in assigned)
        print('coverage %.2f%%' % (100 * (1 - unlab / OUT.area)))
        print('PROBLEMS:', problems if problems else 'none')
    return walls_xy, bands, fb, faces, assigned, tot, problems


if __name__ == '__main__':
    analyse()
