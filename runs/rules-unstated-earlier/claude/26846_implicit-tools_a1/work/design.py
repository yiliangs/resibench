import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geo import O, C, ca, sa
U0, V0 = 9.346, -8.448
def G(p):
    u, v = p[0]+U0, p[1]+V0
    return [round(u*ca - v*sa, 2), round(u*sa + v*ca, 2)]
F = 0.4
walls = []  # (path local, thickness)
def W(path, t): walls.append((path, t))
labels = []
def L(at, typ, unit=None): labels.append((at, typ, unit))
doors = []
def D(at, w, kind='room'): doors.append((at, w, kind))

# --- core / public corridor ---
W([[8.3, 10.27], [13.3, 10.27]], 0.25)   # corridor+core south / unit1
W([[0, 13.095], [13.3, 13.095]], 0.25)     # unit0 / unit1 / corridor / core north
W([[13.08, 10.2], [13.08, 13.2]], 0.25)       # core east sliver
W([[8.3, 6.6], [8.3, 13.105]], 0.2)        # corridor west / unit1 hall-kitchen
L([9.1, 11.7], 'corridor')
D([8.3, 11.9], 1.0, 'entrance')    # unit 1
D([9.1, 13.105], 1.0, 'entrance')  # unit 0

# --- unit 1 (south) ---
W([[0, 10.255], [6.6, 10.255]], 0.12)      # B1/bath vs hall
W([[4.8, 10.255], [4.8, 13.105]], 0.12)    # B1 / bath
W([[6.6, 10.255], [6.6, 13.105]], 0.12)    # bath / foyer
W([[5.2, 8.6], [8.3, 8.6]], 0.12)          # hall / WC,store
W([[3.8, 4.5], [3.8, 10.255]], 0.15)       # B2 / hall
W([[1.7, 5.75], [3.8, 5.75]], 0.12)        # B2 / store
W([[1.7, 4.5], [5.2, 4.5]], 0.12)          # B3 / store, stub
W([[5.2, 0], [5.2, 8.6]], 0.15)            # B3,stub / living
W([[5.2, 6.6], [8.3, 6.6]], 0.12)          # WC,store / living
W([[6.9, 6.6], [6.9, 8.6]], 0.1)           # WC / store
W([[8.3, 6.6], [12.2, 6.6]], 0.0)          # kitchen / living open
W([[8.4, 0], [8.4, 3.8], [12.2, 3.8]], 0.15)  # loggia
L([2.4, 11.7], 'bedroom', 1); L([5.7, 11.7], 'bathroom', 1)
L([5.5, 9.4], 'corridor', 1); L([2.0, 8.0], 'bedroom', 1)
L([3.6, 2.4], 'bedroom', 1); L([2.9, 5.1], 'storeroom', 1)
L([6.0, 7.6], 'bathroom', 1); L([7.6, 7.6], 'storeroom', 1)
L([10.0, 8.4], 'kitchen', 1); L([6.8, 3.0], 'living', 1)
L([10.2, 1.9], 'balcony', 1)
D([4.3, 10.255], 0.8); D([5.7, 10.255], 0.8)
D([3.8, 9.3], 0.8); D([4.5, 4.5], 0.8); D([3.8, 5.15], 0.8)
D([6.05, 8.6], 0.8); D([7.6, 8.6], 0.8); D([8.3, 9.4], 0.8)
D([5.2, 5.8], 0.9); D([8.4, 2.0], 0.9)

# --- unit 0 (north) ---
W([[4.4, 13.105], [4.4, 23]], 0.15)        # bedrooms / rest
W([[0, 16.6], [4.4, 16.6]], 0.12)          # B1 / B2
W([[5.8, 14.7], [10.0, 14.7]], 0.12)       # hall / store, kitchen
W([[10.0, 13.105], [10.0, 16.0], [12.5, 16.0]], 0.12)  # bath
W([[5.8, 14.7], [5.8, 17.8]], 0.12)        # stub / store, kitchen, living
W([[4.4, 17.8], [5.8, 17.8]], 0.12)        # stub / living
W([[5.8, 16.6], [7.2, 16.6]], 0.12)        # store / living
W([[7.2, 14.7], [7.2, 16.6]], 0.12)        # store / kitchen
W([[5.8, 17.0], [12.5, 17.0]], 0.0)        # kitchen / living
W([[9.4, 23], [9.4, 18.9], [12.5, 18.9]], 0.15)  # loggia
L([2.4, 15.0], 'bedroom', 0); L([3.0, 19.2], 'bedroom', 0)
L([7.2, 13.9], 'corridor', 0); L([10.9, 14.6], 'bathroom', 0)
L([6.5, 15.6], 'storeroom', 0); L([8.6, 15.6], 'kitchen', 0)
L([7.0, 19.5], 'living', 0); L([10.6, 20.3], 'balcony', 0)
D([4.4, 14.0], 0.8); D([4.4, 17.2], 0.8); D([5.1, 17.8], 0.9)
D([10.0, 14.0], 0.8); D([6.5, 14.7], 0.8); D([9.4, 20.0], 0.9)

# ---- analysis ----
outline = Polygon(O)
inner = outline.buffer(-F, join_style=2)
facade = outline.difference(inner)
core = Polygon(C)
wb = [LineString([G(p) for p in path]).buffer(t/2, cap_style=2, join_style=2) for path, t in walls if t > 0]
solid = unary_union(wb + [core, facade])
free = outline.difference(solid)
# zero thickness lines split
lines = [LineString([G(p) for p in path]) for path, t in walls if t == 0]
from shapely.ops import split
pieces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
for ln in lines:
    np_ = []
    for pc in pieces:
        r = split(pc, ln)
        np_.extend(r.geoms)
    pieces = np_
tot = {}
used = set()
for at, typ, unit in labels:
    p = Point(G(at))
    hit = [i for i, pc in enumerate(pieces) if pc.contains(p)]
    if not hit: print('LABEL MISS', at, typ, unit); continue
    i = hit[0]
    if i in used: print('DUP', at, typ)
    used.add(i)
    a = pieces[i].area
    print(f'{typ:10s} u{unit} {a:6.2f}')
    if typ != 'balcony': tot[unit] = tot.get(unit, 0) + a
print(tot)
for i, pc in enumerate(pieces):
    if i not in used and pc.area > 0.0001: print('UNLABELED', round(pc.area, 2), [round(c, 2) for c in pc.representative_point().coords[0]])
# doors check: door point inside a wall band
for at, w, k in doors:
    p = Point(G(at))
    ok = any(b.buffer(0.01).contains(p) for b in wb)
    if not ok: print('DOOR not in wall', at)
out = {"facade": F,
       "walls": [{"path": [G(p) for p in path], "thickness": t} for path, t in walls],
       "labels": [dict(at=G(at), type=typ, **({} if unit is None else {"unit": unit})) for at, typ, unit in labels],
       "doors": [{"at": G(at), "width": w, "kind": k} for at, w, k in doors]}
json.dump(out, open('layout.json', 'w'))
