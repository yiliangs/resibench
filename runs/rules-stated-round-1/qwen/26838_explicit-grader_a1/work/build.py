import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

TH = 37.8
A = math.radians(TH)
CA, SA = math.cos(A), math.sin(A)

def xy(p):
    u, v = p
    return (round(u*CA - v*SA, 2), round(u*SA + v*CA, 2))

def uv(p):
    x, y = p
    return (x*CA + y*SA, -x*SA + y*CA)

data = json.loads(open('input.json').read())
O = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
FAC = 0.38

# walls in uv frame: (path, thickness)
WALLS_UV = [
    ([(13.9, -5.38), (13.9, 6.62)], 0.20),                                  # unit1 | corridor
    ([(15.41, -5.38), (15.41, 2.90), (18.09, 2.90), (18.09, 7.20)], 0.20),  # corridor | unit0 + core
    ([(11.2, -3.60), (11.2, 6.45)], 0.12),                                  # u1 west block | service
    ([(8.30, -3.81), (8.30, 1.84)], 0.12),                                  # u1 bed1 | bed2
    ([(5.17, 1.84), (11.2, 1.84)], 0.12),                                   # u1 living | beds
    ([(10.4, -3.60), (11.2, -3.60)], 0.12),                                 # u1 foot closure
    ([(11.2, 3.24), (13.9, 3.24)], 0.12),                                   # u1 kitchen | hall
    ([(11.2, -0.16), (13.9, -0.16)], 0.12),                                 # u1 hall | bath
    ([(11.2, -2.26), (13.9, -2.26)], 0.12),                                 # u1 bath | store
    ([(15.41, 0.64), (26.85, 0.64)], 0.12),                                 # u0 hall/living | south rooms
    ([(20.96, -5.38), (20.96, 6.64)], 0.12),                                # u0 hall/kitchen | living, baths | bed2
    ([(18.09, 1.96), (20.96, 1.96)], 0.12),                                 # u0 hall | kitchen
    ([(18.09, 1.96), (18.09, 2.90)], 0.20),                                 # u0 vestibule | kitchen
    ([(18.66, 0.64), (18.66, -5.38)], 0.12),                                # u0 bed1 | bath column
    ([(18.66, -1.66), (20.96, -1.66)], 0.12),                               # u0 bath1 | store
    ([(18.66, -2.96), (20.96, -2.96)], 0.12),                               # u0 store | bath2
    ([(23.76, 0.64), (23.76, -5.38)], 0.12),                                # u0 bed2 | bed3
    ([(23.76, -3.54), (26.85, -3.54)], 0.12),                               # u0 bed3 | loggia
]

# doors in uv: (point, width, kind, direction 'u' or 'v' = wall runs along that axis)
DOORS_UV = [
    ((13.9, 1.90), 1.00, 'entrance', 'v'),   # unit1 entrance
    ((11.2, 2.50), 0.90, 'room', 'v'),       # hall -> living
    ((12.60, 3.24), 0.90, 'room', 'u'),      # hall -> kitchen
    ((12.60, -0.16), 0.90, 'room', 'u'),     # hall -> bath
    ((7.00, 1.84), 0.90, 'room', 'u'),       # living -> bed1
    ((11.2, 0.80), 0.90, 'room', 'v'),       # hall -> bed2
    ((11.2, -2.90), 0.90, 'room', 'v'),      # bed2 -> store
    ((17.50, 2.90), 1.00, 'entrance', 'u'),  # unit0 entrance
    ((19.50, 1.96), 0.90, 'room', 'u'),      # hall -> kitchen
    ((20.96, 1.30), 0.90, 'room', 'v'),      # hall -> living
    ((17.00, 0.64), 0.90, 'room', 'u'),      # hall -> bed1
    ((19.80, 0.64), 0.90, 'room', 'u'),      # hall -> bath1
    ((22.30, 0.64), 0.90, 'room', 'u'),      # living -> bed2
    ((25.20, 0.64), 0.90, 'room', 'u'),      # living -> bed3
    ((18.66, -2.30), 0.85, 'room', 'v'),     # bed1 -> store
    ((18.66, -4.00), 0.90, 'room', 'v'),     # bed1 -> bath2
    ((25.20, -3.54), 0.90, 'room', 'u'),     # bed3 -> loggia
]

# labels in uv
LABELS_UV = [
    ((8.0, 4.2), 'living', 0 if False else 1),
    ((6.8, -1.0), 'bedroom', 1),
    ((9.7, -1.0), 'bedroom', 1),
    ((12.5, 4.8), 'kitchen', 1),
    ((12.5, 1.6), 'corridor', 1),
    ((12.5, -1.2), 'bathroom', 1),
    ((12.5, -4.3), 'storeroom', 1),
    ((24.0, 3.5), 'living', 0),
    ((19.5, 4.2), 'kitchen', 0),
    ((17.6, 2.2), 'corridor', 0),
    ((17.0, -2.5), 'bedroom', 0),
    ((22.3, -2.5), 'bedroom', 0),
    ((25.2, -1.5), 'bedroom', 0),
    ((19.8, -0.2), 'bathroom', 0),
    ((19.8, -2.3), 'storeroom', 0),
    ((19.8, -4.2), 'bathroom', 0),
    ((25.2, -4.4), 'balcony', 0),
    ((14.65, 0.0), 'corridor', None),
]

def band(path, t):
    if t == 0:
        return LineString(path).buffer(0.0001, cap_style=2, join_style=2)
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def build(walls_uv, doors_uv):
    walls_xy = [([xy(p) for p in path], t) for path, t in walls_uv]
    wb = unary_union([band(path, t) for path, t in walls_xy])
    facade = O.difference(O.buffer(-FAC))
    cores = unary_union(CORES)
    free = O.difference(facade).difference(wb).difference(cores)
    # door voids
    voids = []
    for (p, w, kind, ax) in doors_uv:
        q = xy(p)
        qq = uv(q)
        t = 0.2
        for path, tt in walls_uv:
            ls = LineString(path)
            if ls.distance(Point(p)) < 0.03:
                t = tt
                break
        half = t/2 + 0.04
        if ax == 'u':
            r = box(qq[0]-w/2, qq[1]-half, qq[0]+w/2, qq[1]+half)
        else:
            r = box(qq[0]-half, qq[1]-w/2, qq[0]+half, qq[1]+w/2)
        r = Polygon([xy(c) for c in r.exterior.coords])
        voids.append(r)
    free_d = O.difference(facade).difference(wb.difference(unary_union(voids))).difference(cores)
    return walls_xy, free, free_d, wb, facade

def comps(g):
    if g.geom_type == 'Polygon':
        return [g]
    return [p for p in g.geoms if p.geom_type == 'Polygon']

if __name__ == '__main__':
    walls_xy, free, free_d, wb, facade = build(WALLS_UV, DOORS_UV)
    print('plate', O.area, 'facade band', facade.area, 'walls', wb.area, 'cores', unary_union(CORES).area)
    spaces = comps(free)
    print('n spaces', len(spaces))
    lab_xy = [(xy(p), t, u) for p, t, u in LABELS_UV]
    total_claimed = 0
    res = []
    for s in sorted(spaces, key=lambda s: -s.area):
        hit = [ (t,u) for q,t,u in lab_xy if s.contains(Point(q)) ]
        c = s.representative_point()
        res.append((s.area, hit, (round(c.x,2), round(c.y,2)), uv((c.x,c.y))))
    for a, hit, c, c_uv in res:
        print(round(a,2), hit, 'rep_uv', (round(c_uv[0],2), round(c_uv[1],2)))
        total_claimed += a
    print('free total', free.area)
    covered = free.area + facade.area + wb.area + unary_union(CORES).area
    print('coverage approx', covered/O.area)
    # connectivity through doors
    dc = comps(free_d)
    print('n door-connected comps', len(dc), [round(x.area,1) for x in sorted(dc, key=lambda s:-s.area)])
