import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
theta = math.atan2(-10.67, 58.49)
c, s = math.cos(theta), math.sin(theta)
def fwd(p):
    x, y = p
    return (x*c + y*s, -x*s + y*c)
def inv(p):
    u, v = p
    return (round(u*c - v*s, 2), round(u*s + v*c, 2))

cores = []
for cdef in data['cores']:
    cores.append((cdef['type'], Polygon(cdef['polygon']), [fwd(p) for p in cdef['polygon']]))

W, L, D = [], [], []
def wall(path, t): W.append((path, t))
def label(u, v, t, unit=None): L.append((u, v, t, unit))
def door(u, v, w, k): D.append((u, v, w, k))
def gap(path, t=0.12):
    for i, (p, tt) in enumerate(W):
        if p == path:
            W[i] = (path, t); return
    W.append((path, t))

FAC = 0.2
wall([(-1.95, 10.88), (57.60, 10.88)], 0.12)   # south facade liner
# ---------------- boundary / demising walls ----------------
wall([(7.65, 10.30), (7.65, 20.10)], 0.20)     # unit1 east
wall([(10.49, 10.30), (10.49, 15.09)], 0.20)   # corridor/balcony | unit0 kitchen
wall([(16.90, 10.30), (16.90, 20.10)], 0.20)   # unit0 | unit2
wall([(25.70, 10.30), (25.70, 15.14)], 0.20)   # unit2 | unit3 band
wall([(29.92, 10.30), (29.92, 14.00)], 0.12)
wall([(29.92, 14.00), (29.92, 15.14)], 0.0)   # unit3 band | main (hall-living opening above)
wall([(29.92, 15.14), (29.92, 20.10)], 0.20)   # unit3 | unit2 balcony/corridor
wall([(35.92, 10.30), (35.92, 20.10)], 0.20)   # unit3 | unit4
wall([(43.78, 10.30), (43.78, 15.11)], 0.20)   # unit4 | unit5 band
wall([(48.02, 10.30), (48.02, 14.02)], 0.12)   # unit5 bed2 | bed1
wall([(48.02, 15.11), (48.02, 20.10)], 0.20)   # unit5 | unit4 balcony/corridor
wall([(11.83, 18.29), (11.83, 20.10)], 0.12)   # unit0 | west strip balcony (door)

# ---------------- core rings ----------------
def ring(pts, t=0.15, skip=None):
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i+1) % n]
        segs = [(0.0, 1.0)]
        if skip:
            for (ei, f0, f1) in skip:
                if ei == i: segs = [(0.0, f0), (f1, 1.0)]
        for (f0, f1) in segs:
            if f1 - f0 < 0.02: continue
            p = (a[0]+(b[0]-a[0])*f0, a[1]+(b[1]-a[1])*f0)
            q = (a[0]+(b[0]-a[0])*f1, a[1]+(b[1]-a[1])*f1)
            wall([p, q], t)

for typ, poly, pts in cores:
    if typ == 'staircase':
        umin = min(p[0] for p in pts); umax = max(p[0] for p in pts)
        vmin = min(p[1] for p in pts)
        def edge_idx(pred):
            for i in range(len(pts)):
                a, b = pts[i], pts[(i+1) % len(pts)]
                if pred(a, b): return i
        south = edge_idx(lambda a, b: abs(a[1]-vmin) < 0.1 and abs(b[1]-vmin) < 0.1)
        west  = edge_idx(lambda a, b: abs(a[0]-umin) < 0.1 and abs(b[0]-umin) < 0.1)
        east  = edge_idx(lambda a, b: abs(a[0]-umax) < 0.1 and abs(b[0]-umax) < 0.1)
        skips = []
        if umin < 12:   # west stair: west-edge gap (pocket), south-edge gap u9.29..10.49 (corridor)
            a, b = pts[west], pts[(west+1) % len(pts)]
            f0, f1 = (15.09-a[1])/(b[1]-a[1]), (16.79-a[1])/(b[1]-a[1])
            skips.append((west, min(f0,f1), max(f0,f1)))
            a, b = pts[south], pts[(south+1) % len(pts)]
            f0, f1 = (9.29-a[0])/(b[0]-a[0]), (10.49-a[0])/(b[0]-a[0])
            skips.append((south, min(f0,f1), max(f0,f1)))
        else:           # center/east stair: east-edge gap v15.3..16.5 (pocket)
            a, b = pts[east], pts[(east+1) % len(pts)]
            f0, f1 = (15.30-a[1])/(b[1]-a[1]), (16.50-a[1])/(b[1]-a[1])
            skips.append((east, min(f0,f1), max(f0,f1)))
        ring(pts, skip=skips)
    else:
        ring(pts)

# gap walls between cores
wall([(9.175, 16.79), (9.175, 18.29)], 0.20)
wall([(28.385, 16.83), (28.385, 18.31)], 0.20)
wall([(46.475, 16.81), (46.475, 18.29)], 0.20)
wall([(7.65, 16.70), (9.06, 16.70)], 0.20)
wall([(28.27, 16.72), (29.91, 16.72)], 0.20)
wall([(46.36, 16.70), (48.02, 16.70)], 0.20)
wall([(28.27, 15.14), (29.92, 15.14)], 0.15)
wall([(46.36, 15.11), (48.02, 15.11)], 0.15)
wall([(7.65, 15.09), (8.15, 15.09)], 0.20)

# ---------------- public corridors ----------------
wall([(7.65, 13.70), (10.49, 13.70)], 0.12)   # west stub south
label(8.6, 14.4, 'corridor')
label(28.85, 15.9, 'corridor')
label(46.95, 15.9, 'corridor')
door(7.65, 14.60, 1.00, 'entrance')            # unit1

# ---------------- unit 1 (3.5, west wing) ----------------
wall([(3.30, 10.30), (3.30, 13.90)], 0.12)   # bed1 | bed2
wall([(-1.95, 15.00), (3.30, 15.00)], 0.12)    # beds | living (bed1 door)
wall([(3.30, 13.90), (7.65, 13.90)], 0.12)
wall([(3.30, 15.90), (5.60, 15.90)], 0.0)   # kitchen open to hall     # bed2 | hall (door)
wall([(3.30, 13.90), (3.30, 22.60)], 0.0)      # kitchen open to living
wall([(5.60, 15.90), (5.60, 19.63)], 0.12)     # kitchen | bath
wall([(3.30, 19.63), (5.60, 19.63)], 0.12)     # kitchen | balcony strip
wall([(5.60, 15.90), (7.65, 15.90)], 0.12)     # hall | bath (door)
wall([(5.60, 19.63), (7.65, 19.63)], 0.12)     # bath | balcony strip (door)
door(6.50, 15.90, 0.90, 'room')                # bath from hall
door(6.50, 13.90, 0.90, 'room')                # bed2 from hall
door(1.00, 15.00, 0.90, 'room')                # bed1 from living
door(6.50, 19.63, 0.90, 'room')                # balcony strip from bath
door(7.65, 12.20, 0.90, 'room')                # south balcony from bed2
label(0.8, 12.8, 'bedroom', 1)
label(5.0, 12.0, 'bedroom', 1)
label(0.8, 18.0, 'living', 1)
label(4.4, 17.5, 'kitchen', 1)
label(6.6, 14.8, 'corridor', 1)
label(6.6, 17.8, 'bathroom', 1)
label(6.5, 20.2, 'balcony', 1)
label(8.7, 12.0, 'balcony', 1)

# ---------------- unit 0 (1.5) ----------------
wall([(13.00, 10.30), (13.00, 15.40)], 0.0)    # kitchen open to living
wall([(11.83, 15.40), (16.90, 15.40)], 0.12)
wall([(11.83, 16.80), (16.90, 16.80)], 0.12)   # hall | bath/storeroom (doors)
wall([(14.30, 16.80), (14.30, 19.95)], 0.12)   # storeroom | bath
door(11.83, 16.10, 1.00, 'entrance')
door(13.70, 15.40, 1.20, 'room')   # living from hall
door(15.50, 16.80, 0.90, 'room')
door(13.00, 16.80, 0.90, 'room')
door(11.83, 19.00, 0.90, 'room')               # west strip balcony from storeroom
label(11.1, 12.5, 'kitchen', 0)
label(15.0, 12.8, 'living', 0)
label(15.5, 16.1, 'corridor', 0)
label(13.0, 18.3, 'storeroom', 0)
label(15.6, 18.3, 'bathroom', 0)
label(9.8, 19.0, 'balcony', 0)

# ---------------- unit 2 (1.5) ----------------
wall([(22.40, 10.30), (22.40, 14.50)], 0.12)   # living | storeroom/bath (door at 11.5)
wall([(22.40, 12.50), (25.70, 12.50)], 0.12)   # storeroom | bath
wall([(22.40, 14.50), (25.70, 14.50)], 0.12)   # bath | hall (door)
wall([(16.90, 16.60), (25.70, 16.60)], 0.12)   # rooms | balcony (doors)
wall([(16.90, 15.00), (21.06, 15.00)], 0.0)
wall([(21.00, 15.00), (21.00, 16.60)], 0.12)
wall([(22.40, 14.50), (22.40, 16.60)], 0.0)    # kitchen open to living
door(24.00, 14.50, 0.90, 'room')
door(22.40, 11.50, 0.90, 'room')
door(25.70, 15.80, 1.00, 'entrance')
door(18.60, 16.60, 0.90, 'room')
door(24.80, 16.60, 0.90, 'room')
label(19.5, 12.8, 'living', 2)
label(19.0, 15.9, 'kitchen', 2)
label(24.0, 13.4, 'bathroom', 2)
label(24.0, 11.5, 'storeroom', 2)
label(24.8, 15.6, 'corridor', 2)
label(21.0, 18.2, 'balcony', 2)

# ---------------- unit 3 (2.5) ----------------
wall([(25.70, 14.00), (29.92, 14.00)], 0.12)   # bath band | hall (door)
wall([(29.92, 14.00), (35.92, 14.00)], 0.12)   # bed1 | living (door)
wall([(32.60, 17.60), (35.92, 17.60)], 0.12)   # living | kitchen
wall([(32.60, 17.60), (32.60, 19.95)], 0.0)    # kitchen open to living
door(27.00, 15.14, 1.00, 'entrance')
door(28.30, 14.00, 0.90, 'room')               # bath from hall
door(32.00, 14.00, 0.90, 'room')               # bed1 from living
label(27.8, 12.0, 'bathroom', 3)
label(27.8, 14.4, 'corridor', 3)
label(32.8, 12.0, 'bedroom', 3)
label(31.5, 16.5, 'living', 3)
label(34.2, 18.6, 'kitchen', 3)

# ---------------- unit 4 (1.5) ----------------
wall([(40.60, 10.30), (40.60, 15.20)], 0.12)   # living | storeroom/bath (door 11.7)
wall([(40.60, 12.60), (43.78, 12.60)], 0.12)   # storeroom | bath
wall([(40.60, 15.20), (43.78, 15.20)], 0.12)   # bath | hall (door)
wall([(35.92, 17.60), (43.78, 17.60)], 0.12)   # rooms | balcony (door)
wall([(35.92, 16.00), (40.60, 16.00)], 0.0)
wall([(40.60, 15.20), (40.60, 17.60)], 0.12)    # kitchen open to living
door(42.60, 15.20, 0.90, 'room')
door(40.60, 15.65, 0.90, 'room')   # living from hall
door(40.60, 11.70, 0.90, 'room')
door(43.78, 16.40, 1.00, 'entrance')
door(42.60, 17.60, 0.90, 'room')
door(38.50, 17.60, 0.90, 'room')
label(38.2, 13.0, 'living', 4)
label(38.2, 16.9, 'kitchen', 4)
label(42.2, 11.7, 'storeroom', 4)
label(42.2, 13.9, 'bathroom', 4)
label(42.5, 16.4, 'corridor', 4)
label(39.5, 18.7, 'balcony', 4)

# ---------------- unit 5 (3.5, east wing) ----------------
wall([(43.78, 14.02), (53.00, 14.02)], 0.12)   # beds | hall (doors)
wall([(49.20, 15.11), (49.20, 17.60)], 0.12)   # hall strip | kitchen   # hall | kitchen
wall([(49.20, 15.11), (53.00, 15.11)], 0.12)
wall([(53.00, 10.30), (53.00, 14.02)], 0.12)
wall([(53.00, 14.02), (53.00, 15.17)], 0.0)   # bed1 | living
wall([(53.00, 15.01), (53.00, 17.60)], 0.0)    # kitchen open to living
wall([(53.00, 17.60), (53.00, 19.63)], 0.12)   # bath | living (door)
wall([(48.02, 17.60), (53.00, 17.60)], 0.12)   # kitchen | storeroom/bath (doors)
wall([(50.40, 17.60), (50.40, 19.63)], 0.12)
wall([(48.02, 19.63), (53.00, 19.63)], 0.12)   # storeroom | bath (door)
wall([(53.00, 19.20), (57.54, 19.20)], 0.12)   # living | balcony (door)
door(45.50, 14.02, 0.90, 'room')
door(50.50, 14.02, 0.90, 'room')
door(45.00, 15.11, 1.00, 'entrance')
door(48.60, 17.60, 0.90, 'room')               # bath from hall strip
door(51.00, 15.11, 0.90, 'room')               # kitchen from hall
door(53.00, 18.40, 0.90, 'room')               # storeroom from living
door(54.60, 19.20, 0.90, 'room')
door(51.70, 19.63, 0.90, 'room')               # balcony from living
label(45.8, 12.0, 'bedroom', 5)
label(50.5, 12.0, 'bedroom', 5)
label(48.5, 14.4, 'corridor', 5)
label(51.0, 16.4, 'kitchen', 5)
label(49.2, 18.6, 'bathroom', 5)
label(51.7, 18.6, 'storeroom', 5)
label(55.2, 14.5, 'living', 5)
label(55.5, 21.0, 'balcony', 5)

# ---------------- emit ----------------
out = {'facade': FAC, 'walls': [], 'labels': [], 'doors': []}
for p, t in W:
    out['walls'].append({'path': [inv(q) for q in p], 'thickness': t})
for u, v, t, unit in L:
    d = {'at': inv((u, v)), 'type': t}
    if unit is not None: d['unit'] = unit
    out['labels'].append(d)
for u, v, w, k in D:
    out['doors'].append({'at': inv((u, v)), 'width': w, 'kind': k})
json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---------------- checker ----------------
facband = outline.difference(outline.buffer(-FAC))
wallpolys = []
for p, t in W:
    xy = [inv(q) for q in p]
    wallpolys.append(LineString(xy).buffer(max(t/2, 0.004), cap_style=2))
walls_u = unary_union(wallpolys)
core_u = unary_union([p for _, p, _ in cores])
free = outline.difference(facband).difference(walls_u).difference(core_u)
rooms = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
labels_xy = [(Point(inv((u, v))), t, unit) for u, v, t, unit in L]
unit_net, unit_rooms, unit_balc = {}, {}, {}
unlabeled = 0.0
for r in rooms:
    hit = None
    for pt, t, unit in labels_xy:
        if r.contains(pt):
            hit = (t, unit); break
    if hit is None:
        unlabeled += r.area
        if r.area > 0.4:
            print('UNLABELED %.2f at (%.2f, %.2f)' % (r.area, *r.representative_point().coords[0]))
        continue
    t, unit = hit
    if unit is not None:
        if t != 'balcony':
            unit_net[unit] = unit_net.get(unit, 0) + r.area
        else:
            unit_balc[unit] = unit_balc.get(unit, 0) + r.area
    unit_rooms.setdefault(unit, []).append((t, round(r.area, 2)))
print('unlabeled total %.2f (%.1f%%)' % (unlabeled, 100*unlabeled/outline.area))
targets = {0: 46, 1: 97, 2: 46, 3: 64, 4: 46, 5: 97}
for u in sorted(targets):
    n = unit_net.get(u, 0)
    print('unit %d net %.2f target %d (%+.1f%%) balcony %.1f' % (u, n, targets[u], 100*(n/targets[u]-1), unit_balc.get(u, 0)))
    print('   ', sorted(unit_rooms.get(u, [])))
print('coverage %.1f%%' % (100*(outline.area-unlabeled)/outline.area))
