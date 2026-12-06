import json
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
FAC = 0.3
INNER = OUT.buffer(-FAC, join_style=2)
CORES = [Polygon(c['polygon']) for c in data['cores']]
CORE_U = unary_union(CORES)

walls = []
def W(pts, t=0.2):
    walls.append((pts, t))

W([(2.75, 7.51), (15.25, 7.51)])
W([(9.45, 7.51), (9.45, 10.03)])
W([(10.76, 7.51), (10.76, 10.03)])
W([(10.76, 10.03), (15.25, 10.03)])
W([(9.45, 10.03), (10.76, 10.03)])
W([(13.64, 10.03), (13.64, 16.8)])
W([(2.5, 16.8), (13.64, 16.8)])
W([(12.34, 16.8), (12.34, 25.5)])
W([(2.0, 25.5), (8.3, 25.5)])
W([(8.3, 25.5), (12.34, 25.5)])
W([(13.64, 25.5), (13.95, 25.5)])
W([(8.3, 25.5), (8.3, 30.17)])
W([(8.3, 27.46), (12.4, 27.46)])
W([(8.3, 30.17), (12.4, 30.17)])
W([(12.4, 27.46), (12.4, 30.17)])
W([(12.75, 27.47), (14.1, 27.47)])
W([(12.75, 27.47), (12.75, 28.86)])
W([(12.75, 28.86), (14.1, 28.86)])
W([(14.06, 27.47), (14.06, 28.86)])
W([(10.76, 30.17), (10.76, 37.45)])
W([(0.5, 37.45), (10.76, 37.45)])
W([(9.45, 37.45), (9.45, 43.2)])
W([(10.7, 38.75), (11.66, 38.75)])
W([(11.66, 37.45), (11.66, 38.75)])
W([(10.7, 38.75), (10.7, 43.2)])
W([(10.7, 43.2), (11.7, 43.2)])
W([(7.48, 43.2), (9.45, 43.2)])
W([(6.1, 43.2), (7.48, 43.2)])
W([(11.58, 43.2), (11.58, 44.59)])
W([(7.48, 44.59), (11.58, 44.59)])
W([(7.48, 44.59), (7.48, 47.1)])
W([(7.48, 47.1), (11.58, 47.1)])
W([(11.58, 44.59), (11.58, 47.1)])
W([(6.1, 43.2), (6.1, 49.3)])
W([(6.1, 48.5), (13.0, 48.5)])
W([(1.05, 48.9), (6.1, 48.9)])

INT = []
def I(pts, t=0.1):
    INT.append((pts, t))
# unit0
I([(10.4, 0), (10.4, 7.51)])
I([(8.6, 2.6), (8.6, 7.51)])
I([(5.0, 0), (5.0, 5.2)])
I([(2.75, 2.6), (5.0, 2.6)])
I([(2.75, 5.2), (8.6, 5.2)])
I([(5.0, 3.9), (8.6, 3.9)])
I([(8.6, 2.6), (10.4, 2.6)])
I([(10.4, 2.6), (15.25, 2.6)], 0)
I([(13.0, 0), (13.0, 2.6)], 0)
# unit1
I([(7.6, 7.51), (7.6, 16.8)])
I([(2.75, 11.0), (7.6, 11.0)])
I([(2.75, 13.0), (7.6, 13.0)])
I([(4.8, 11.0), (4.8, 13.0)])
I([(7.6, 10.03), (10.0, 10.03)])
I([(7.6, 13.0), (10.0, 13.0)])
I([(10.0, 10.03), (10.0, 16.8)])
I([(10.0, 12.8), (13.64, 12.8)], 0)
I([(11.8, 10.03), (11.8, 12.8)], 0)
# unit3
I([(6.2, 16.8), (6.2, 25.5)])
I([(1.5, 20.5), (6.2, 20.5)])
I([(6.2, 18.8), (8.0, 18.8)])
I([(6.2, 23.0), (8.0, 23.0)])
I([(8.0, 16.8), (8.0, 25.5)])
I([(8.0, 18.6), (10.2, 18.6)], 0)
I([(10.2, 16.8), (10.2, 18.6)], 0)
# unit2
I([(4.5, 25.5), (4.5, 28.0)])
I([(5.5, 28.0), (5.5, 30.17)])
I([(0.0, 28.0), (4.5, 28.0)])
I([(4.5, 28.0), (4.5, 33.8)])
I([(5.5, 28.0), (8.3, 28.0)])
I([(0.0, 30.17), (4.5, 30.17)])
I([(5.5, 30.17), (8.3, 30.17)])
I([(5.5, 30.17), (5.5, 33.0)])
I([(0.0, 33.8), (4.5, 33.8)])
I([(8.0, 30.17), (8.0, 33.0)], 0)
I([(5.5, 33.0), (8.0, 33.0)])
I([(8.0, 33.0), (10.76, 33.0)])
I([(8.0, 33.0), (8.0, 37.45)])
I([(8.0, 35.2), (10.76, 35.2)])
# unit4
I([(5.0, 37.45), (5.0, 43.2)])
I([(0.0, 40.6), (5.0, 40.6)])
I([(5.0, 40.6), (9.45, 40.6)], 0)
I([(3.4, 43.2), (3.4, 48.9)])
I([(0.0, 46.6), (3.4, 46.6)])
I([(0.0, 43.2), (3.4, 43.2)])
I([(3.4, 43.2), (5.0, 43.2)])
# unit5
I([(6.1, 48.5), (6.1, 57.45)])
I([(0.0, 52.9), (6.1, 52.9)])
I([(6.1, 52.0), (10.0, 52.0)])
I([(6.1, 53.4), (10.0, 53.4)])
I([(8.9, 53.4), (8.9, 57.45)])
I([(6.1, 56.0), (8.9, 56.0)])
I([(10.0, 51.0), (10.0, 57.45)])
I([(10.0, 48.5), (10.0, 51.0)], 0)
I([(10.0, 51.0), (13.0, 51.0)], 0)

doors = []
def D(x, y, w=0.85, k='room'):
    doors.append(((x, y), w, k))
D(9.9, 7.51, 1.0, 'entrance')
D(9.9, 10.03, 1.0, 'entrance')
D(12.34, 22.0, 1.0, 'entrance')
D(8.3, 26.5, 1.0, 'entrance')
D(6.1, 45.0, 1.0, 'entrance')
D(9.0, 48.5, 1.0, 'entrance')
D(10.76, 8.8, 1.2)
D(14.2, 10.03, 1.2)
D(10.0, 27.46, 1.2)
D(11.5, 30.17, 1.2)
D(13.3, 27.47, 1.0)
D(9.5, 44.59, 1.2)
D(9.5, 47.1, 1.2)
D(10.4, 6.5); D(8.6, 6.0); D(8.6, 4.5); D(7.0, 3.9); D(7.0, 5.2); D(5.0, 4.5); D(5.0, 1.3)
D(10.0, 11.5); D(10.0, 12.9); D(7.6, 12.0); D(8.8, 13.0); D(6.2, 13.0); D(6.2, 11.0); D(4.8, 12.0); D(8.5, 10.03)
D(8.0, 21.5); D(6.2, 19.5); D(6.2, 22.0); D(7.0, 18.8); D(7.0, 23.0)
D(4.5, 26.5); D(5.5, 29.0); D(4.5, 29.0); D(4.5, 32.0); D(7.0, 28.0); D(5.5, 31.5); D(6.7, 33.0); D(9.3, 33.0); D(8.0, 34.1); D(8.0, 36.3)
D(5.0, 39.0); D(4.2, 43.2); D(3.4, 45.0); D(3.4, 47.5)
D(6.1, 50.5); D(6.1, 53.1); D(9.3, 53.4); D(8.9, 54.5); D(8.9, 56.7); D(9.3, 52.0); D(10.0, 54.5)

all_walls = walls + INT
def band(pts, t):
    return LineString(pts).buffer(t/2, cap_style=2, join_style=2)
WU = unary_union([band(p, t) for p, t in all_walls if t > 0])
free = INNER.difference(CORE_U).difference(WU)
zero_lines = [LineString(p) for p, t in all_walls if t == 0]
node = unary_union([free.boundary] + zero_lines)
comps = [g for g in polygonize(node) if free.contains(g.representative_point())]

labels = []
def L(x, y, t, u=None):
    labels.append((x, y, t, u))
L(10.1, 8.8, 'corridor'); L(14.2, 13.0, 'corridor'); L(13.5, 17.5, 'corridor')
L(13.0, 21.0, 'corridor'); L(11.0, 26.5, 'corridor'); L(11.6, 33.0, 'corridor')
L(10.5, 38.1, 'corridor'); L(10.0, 41.0, 'corridor'); L(9.5, 43.9, 'corridor')
L(6.8, 46.0, 'corridor'); L(10.0, 47.8, 'corridor')
L(12.8, 5.0, 'living', 0); L(11.7, 1.3, 'kitchen', 0); L(14.1, 1.3, 'dining', 0)
L(9.5, 5.0, 'corridor', 0); L(6.8, 4.5, 'corridor', 0)
L(6.8, 2.0, 'bedroom', 0); L(5.5, 6.3, 'bedroom', 0)
L(3.9, 3.9, 'bathroom', 0); L(3.9, 1.3, 'storeroom', 0)
L(11.8, 14.4, 'living', 1); L(12.7, 11.4, 'kitchen', 1); L(10.9, 11.4, 'dining', 1)
L(8.8, 11.5, 'corridor', 1); L(6.2, 12.0, 'corridor', 1)
L(5.2, 14.4, 'bedroom', 1); L(5.2, 9.2, 'bedroom', 1)
L(8.8, 14.4, 'bathroom', 1); L(3.8, 12.0, 'storeroom', 1); L(8.5, 8.8, 'storeroom', 1)
L(10.2, 22.5, 'living', 3); L(9.1, 17.5, 'kitchen', 3)
L(7.1, 21.5, 'corridor', 3)
L(4.3, 18.2, 'bedroom', 3); L(4.3, 23.0, 'bedroom', 3)
L(7.1, 17.6, 'bathroom', 3); L(7.1, 24.2, 'storeroom', 3)
L(3.0, 35.6, 'living', 2); L(6.7, 31.5, 'kitchen', 2); L(9.4, 31.5, 'dining', 2)
L(6.5, 26.7, 'corridor', 2); L(5.0, 31.0, 'corridor', 2)
L(2.5, 26.7, 'bedroom', 2); L(2.5, 29.1, 'bedroom', 2); L(2.5, 32.0, 'bedroom', 2)
L(6.9, 29.1, 'bathroom', 2); L(9.4, 34.1, 'bathroom', 2); L(9.4, 36.3, 'storeroom', 2)
L(7.2, 39.0, 'living', 4); L(7.2, 41.9, 'kitchen', 4)
L(2.7, 39.0, 'bedroom', 4); L(2.7, 41.9, 'bedroom', 4)
L(4.7, 46.0, 'corridor', 4); L(2.1, 44.9, 'bathroom', 4); L(2.1, 47.8, 'storeroom', 4)
L(8.0, 50.2, 'living', 5); L(11.5, 49.7, 'kitchen', 5); L(11.5, 54.7, 'dining', 5)
L(3.8, 51.1, 'bedroom', 5); L(3.8, 55.2, 'bedroom', 5); L(7.3, 54.7, 'bedroom', 5)
L(7.3, 56.7, 'bathroom', 5); L(9.3, 52.7, 'corridor', 5); L(9.5, 55.4, 'corridor', 5)

def cell_of(pt):
    for c in comps:
        if c.contains(Point(pt)):
            return c
    return None

unit_cells = {}
pub_area = 0
unmatched = []
seen = set()
for (x, y, t, u) in labels:
    c = cell_of((x, y))
    if c is None:
        unmatched.append((x, y, t, u)); continue
    if id(c) in seen:
        continue
    seen.add(id(c))
    if u is None:
        pub_area += c.area
    else:
        unit_cells.setdefault(u, []).append((t, round(c.area, 2)))

print('UNMATCHED:', unmatched)
tgt = {0: 76, 1: 76, 2: 94, 3: 77, 4: 77, 5: 93}
tot = 0
for u in sorted(unit_cells):
    s = sum(a for _, a in unit_cells[u])
    tot += s
    print('unit', u, 'net', round(s, 1), 'target', tgt[u], 'diff', round(s - tgt[u], 1), unit_cells[u])
print('public', round(pub_area, 1), 'total net', round(tot, 1))
unlab = sum(c.area for c in comps if id(c) not in seen)
print('unused', round(unlab, 2), 'coverage', round((OUT.area - unlab) / OUT.area * 100, 2), '%')
for c in sorted(comps, key=lambda g: -g.area):
    if id(c) not in seen:
        print('  unlabeled', round(c.area, 2), [round(v, 2) for v in c.representative_point().coords[0]])

def opening(at, w):
    x, y = at
    best, bestd = None, 1e9
    for pts, t in all_walls:
        if t == 0:
            continue
        d = LineString(pts).distance(Point(x, y))
        if d < bestd:
            bestd, best = d, (pts, t)
    if best is None or bestd > 0.25:
        return None
    pts, t = best
    seg, sd = None, 1e9
    for a, b in zip(pts[:-1], pts[1:]):
        dd = LineString([a, b]).distance(Point(x, y))
        if dd < sd:
            sd, seg = dd, (a, b)
    a, b = seg
    dx, dy = b[0]-a[0], b[1]-a[1]
    Ln = (dx*dx+dy*dy)**.5
    ux, uy = dx/Ln, dy/Ln
    px, py = -uy, ux
    hw, ht = w/2, t/2 + 0.06
    return Polygon([(x-ux*hw-px*ht, y-uy*hw-py*ht), (x+ux*hw-px*ht, y+uy*hw-py*ht),
                    (x+ux*hw+px*ht, y+uy*hw+py*ht), (x-ux*hw+px*ht, y-uy*hw+py*ht)])

ops = [opening(a, w) for a, w, k in doors]
print('DOORS NOT ON WALL:', [doors[i] for i, o in enumerate(ops) if o is None])
WUc = WU.difference(unary_union([o for o in ops if o]))
freec = INNER.difference(WUc)
cc = list(freec.geoms) if freec.geom_type == 'MultiPolygon' else [freec]
def comp_of(pt):
    for c in cc:
        if c.contains(Point(pt)):
            return c
    return None
print('--- unit connectivity ---')
for u in sorted(unit_cells):
    pts = [(x, y) for (x, y, t, uu) in labels if uu == u]
    cs = set(id(comp_of(p)) for p in pts)
    print('unit', u, 'components', len(cs), 'OK' if len(cs) == 1 else 'SPLIT')
pub_pts = [(x, y) for (x, y, t, uu) in labels if uu is None]
print('public one component:', len(set(id(comp_of(p)) for p in pub_pts)) == 1)
# entrance door connects unit comp to public comp
for (a, w, k) in doors:
    if k == 'entrance':
        c = comp_of(a)
        print('entrance', a, 'in public comp:', id(c) == id(comp_of(pub_pts[0])))
