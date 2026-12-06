import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])

# rotated frame: origin (4.93,0), u along bottom edge, v up the band
th = math.atan2(54.92 - 9.22, 14.56 - 24.03) - math.pi / 2  # tilt of band axis from vertical
# v direction = (-sin th, cos th)
c, s = math.cos(th), math.sin(th)
O = (4.93, 0.0)
def W(p):
    x, y = p
    return (round(O[0] + x * c - y * s, 2), round(O[1] + x * s + y * c, 2))
def inv(p):
    dx, dy = p[0] - O[0], p[1] - O[1]
    return (dx * c + dy * s, -dx * s + dy * c)

# sanity: print rotated coords of outline & cores
print('theta deg', math.degrees(th))
for p in data['outline']:
    q = inv(p)
    print('out', p, [round(v, 3) for v in q])

walls = []  # (s0,t0,s1,t1,thick)
def w(s0, t0, s1, t1, th=0.12):
    walls.append(((s0, t0), (s1, t1), th))

# --- demising / core walls (0.15) ---
w(11.275, 0.30, 11.275, 2.275, 0.15)      # unit1 | elevator
w(11.275, 2.275, 13.375, 2.275, 0.15)     # elevator | corridor
w(11.90, 2.275, 11.90, 43.5, 0.15)        # corridor left
w(13.375, 0.30, 13.375, 36.2625, 0.15)    # stair left / corridor right
w(6.40, 5.15, 11.90, 5.15, 0.15)          # unit1 | unit0
w(6.70, 22.9, 11.90, 22.9, 0.15)          # unit0 | unit4
w(6.70, 43.0, 11.90, 43.0, 0.15)          # unit4 | unit5
w(11.90, 43.5, 15.265, 43.5, 0.15)        # corridor end | unit5
w(16.025, 0.30, 16.025, 10.335, 0.15)     # stair right | unit2
w(13.375, 10.335, 16.025, 10.335, 0.15)   # stair top | unit2
w(13.45, 17.575, 20.45, 17.575, 0.15)     # unit2 | unit3
w(15.265, 34.095, 15.265, 51.70, 0.15)    # core left / branch right / unit5 living right
w(15.34, 34.095, 20.45, 34.095, 0.15)     # core bottom | unit3
w(15.34, 39.6, 20.45, 39.6, 0.15)         # core top | unit5 bedC (sliver left unused)
w(13.375, 36.2625, 15.265, 36.2625, 0.15) # unit3 store | corridor branch
w(13.375, 34.095, 15.265, 34.095, 0.12)   # unit3 hall | store

# --- unit 0 (left band t 5.225-22.825) ---
w(10.06, 5.15, 10.06, 20.36)
w(6.60, 7.16, 10.06, 7.16)
w(6.60, 9.76, 10.06, 9.76)
w(5.90, 15.06, 10.06, 15.06)
w(6.60, 20.36, 11.90, 20.36)

# --- unit 1 (foot left) ---
w(4.36, 0.15, 4.36, 4.93)
w(4.36, 2.56, 6.42, 2.56)
w(6.36, 0.15, 6.36, 2.62)
w(8.66, 0.15, 8.66, 2.62)
w(6.36, 2.56, 8.66, 2.56)        # kitchen | living (door)
w(6.36, 2.62, 6.36, 4.93, 0.0)   # hall | living open

# --- unit 2 (foot right + strip + band lower) ---
w(16.66, 10.335, 16.66, 17.575)
w(16.66, 13.96, 20.45, 13.96)
w(17.66, 4.79, 17.66, 10.335)
w(17.66, 7.06, 20.45, 7.06)
w(17.66, 4.79, 20.355, 4.79)
w(20.355, 4.79, 20.355, 5.40, 0.15)
w(16.66, 10.335, 20.45, 10.335)
w(18.06, 0.15, 18.06, 2.46)
w(16.025, 2.46, 18.06, 2.46)
w(22.56, 0.15, 22.56, 5.0)
w(16.025, 4.79, 17.66, 4.79, 0.0)  # living | hall open
w(16.025, 10.335, 16.66, 10.335, 0.0)  # hall strip | hall band open

# --- unit 3 (right band middle) ---
w(16.56, 17.575, 16.56, 34.095)
w(16.56, 21.06, 20.45, 21.06)
w(16.56, 24.96, 20.45, 24.96)
w(16.56, 28.86, 20.45, 28.86)
w(16.56, 32.66, 20.45, 32.66)
w(15.06, 17.575, 15.06, 20.06)
w(13.375, 20.06, 15.06, 20.06)
w(15.06, 19.66, 16.56, 19.66)

# --- unit 4 (left band t 22.975-42.925) ---
w(10.06, 22.9, 10.06, 37.06)
w(6.60, 24.46, 10.06, 24.46)
w(5.67, 26.66, 10.06, 26.66)
w(6.60, 31.86, 10.06, 31.86)
w(5.88, 37.06, 11.90, 37.06)

# --- unit 5 (top) ---
w(10.44, 43.0, 10.44, 51.70)
w(6.60, 44.96, 10.44, 44.96)
w(6.60, 46.96, 10.44, 46.96)
w(15.265, 44.46, 20.45, 44.46)
w(15.265, 48.96, 17.96, 48.96)
w(17.96, 48.96, 17.96, 51.70)

labels = [
    # unit 0
    ((8.4, 6.1), 'bathroom', 0), ((8.4, 8.4), 'kitchen', 0),
    ((8.4, 12.4), 'bedroom', 0), ((8.4, 17.7), 'bedroom', 0),
    ((9.4, 21.6), 'living', 0), ((10.97, 11.0), 'corridor', 0),
    # unit 1
    ((2.4, 2.4), 'bedroom', 1), ((5.36, 1.4), 'bathroom', 1),
    ((7.5, 1.4), 'kitchen', 1), ((10.2, 2.6), 'living', 1),
    ((5.36, 3.7), 'corridor', 1),
    # unit 2
    ((18.5, 12.1), 'bedroom', 2), ((18.5, 15.7), 'bedroom', 2),
    ((24.7, 2.4), 'bedroom', 2), ((20.3, 3.5), 'living', 2),
    ((17.0, 1.3), 'bathroom', 2), ((19.0, 5.9), 'bathroom', 2),
    ((19.0, 8.7), 'kitchen', 2), ((15.0, 12.0), 'corridor', 2),
    ((16.8, 7.5), 'corridor', 2),
    # unit 3
    ((18.4, 19.3), 'living', 3), ((18.4, 23.0), 'bedroom', 3),
    ((18.4, 26.9), 'bedroom', 3), ((18.4, 30.7), 'bedroom', 3),
    ((18.4, 33.35), 'bathroom', 3), ((14.2, 18.8), 'kitchen', 3),
    ((15.8, 18.6), 'bathroom', 3), ((15.0, 27.0), 'corridor', 3),
    ((14.3, 35.1), 'storeroom', 3),
    # unit 4
    ((8.4, 23.6), 'bathroom', 4), ((8.4, 25.5), 'kitchen', 4),
    ((8.4, 29.2), 'bedroom', 4), ((8.4, 34.4), 'bedroom', 4),
    ((9.4, 40.0), 'living', 4), ((10.97, 29.0), 'corridor', 4),
    # unit 5
    ((8.6, 44.0), 'kitchen', 5), ((8.6, 46.0), 'bathroom', 5),
    ((8.6, 49.2), 'bedroom', 5), ((12.8, 47.5), 'living', 5),
    ((17.8, 41.4), 'bedroom', 5), ((17.8, 46.5), 'bedroom', 5),
    ((16.6, 50.2), 'bathroom', 5),
    # public corridor
    ((12.6, 20.0), 'corridor', None),
]

doors = [
    ((11.90, 11.0), 1.0, 'entrance'), ((11.90, 3.8), 1.0, 'entrance'),
    ((13.375, 12.0), 1.0, 'entrance'), ((13.375, 21.0), 1.0, 'entrance'),
    ((11.90, 25.5), 1.0, 'entrance'), ((12.6, 43.5), 1.0, 'entrance'),
    ((13.375, 6.0), 1.2, 'room'), ((15.265, 37.5), 1.2, 'room'),
    # unit 0
    ((10.06, 6.1), 0.8, 'room'), ((10.06, 8.4), 0.8, 'room'),
    ((10.06, 12.4), 0.8, 'room'), ((10.06, 17.7), 0.8, 'room'),
    ((11.0, 20.36), 1.0, 'room'),
    # unit 1
    ((4.36, 3.6), 0.8, 'room'), ((5.3, 2.56), 0.8, 'room'),
    ((7.5, 2.56), 0.8, 'room'),
    # unit 2
    ((16.66, 13.5), 0.8, 'room'), ((16.66, 16.5), 0.8, 'room'),
    ((17.66, 5.9), 0.8, 'room'), ((17.66, 8.3), 0.8, 'room'),
    ((18.06, 1.4), 0.8, 'room'), ((22.56, 2.5), 0.8, 'room'),
    # unit 3
    ((16.56, 20.5), 0.8, 'room'), ((16.56, 23.0), 0.8, 'room'),
    ((16.56, 26.9), 0.8, 'room'), ((16.56, 30.8), 0.8, 'room'),
    ((16.56, 33.3), 0.8, 'room'), ((15.06, 19.5), 0.8, 'room'),
    ((15.8, 19.66), 0.8, 'room'), ((14.3, 34.095), 0.8, 'room'),
    # unit 4
    ((10.06, 23.6), 0.8, 'room'), ((10.06, 25.5), 0.8, 'room'),
    ((10.06, 29.2), 0.8, 'room'), ((10.06, 34.4), 0.8, 'room'),
    ((11.0, 37.06), 1.0, 'room'),
    # unit 5
    ((10.44, 43.7), 0.8, 'room'), ((10.44, 46.0), 0.8, 'room'),
    ((10.44, 49.0), 0.8, 'room'), ((15.265, 44.0), 0.8, 'room'),
    ((15.265, 46.5), 0.8, 'room'), ((15.265, 50.2), 0.8, 'room'),
]

out = {'facade': 0.3, 'walls': [], 'labels': [], 'doors': []}
for a, b, t in walls:
    out['walls'].append({'path': [W(a), W(b)], 'thickness': t})
for p, ty, u in labels:
    lab = {'at': W(p), 'type': ty}
    if u is not None:
        lab['unit'] = u
    out['labels'].append(lab)
for p, wd, k in doors:
    out['doors'].append({'at': W(p), 'width': wd, 'kind': k})

json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---- self check: polygonize in rotated frame ----
facade = 0.3
inner_w = outline.buffer(-facade)
inner = Polygon([inv(p) for p in inner_w.exterior.coords])
cores = []
for cc in data['cores']:
    p = cc['polygon']
    if isinstance(p, dict):
        cp = Polygon(p['exterior'], p['holes'])
    else:
        cp = Polygon(p)
    cores.append(Polygon([inv(q) for q in cp.exterior.coords],
                         [[inv(q) for q in h.coords] for h in cp.interiors]))

lines = [LineString([inv2 for inv2 in [a, b]]) for a, b, t in walls]
# boundary lines: outline, inner facade edge, cores
lines.append(LineString(list(inv(p) for p in data['outline']) + [inv(data['outline'][0])]))
lines.append(inner.exterior)
for cp in cores:
    lines.append(cp.exterior)
    for h in cp.interiors:
        lines.append(h)
merged = unary_union(lines)
faces = list(polygonize(merged))
rooms = []
for f in faces:
    if not inner.contains(f.representative_point()):
        continue
    if any(Polygon(cp.exterior).contains(f.representative_point()) for cp in cores):
        continue
    # subtract wall bands
    g = f
    for a, b, t in walls:
        if t > 0:
            band = LineString([a, b]).buffer(t / 2, cap_style=2)
            g = g.difference(band)
    for part in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
        if part.area < 0.05:
            continue
        hits = [(ty, u) for p, ty, u in labels if part.contains(Point(p))]
        if len(hits) > 1:
            print('MULTI-LABEL FACE', hits, round(part.area, 2), part.bounds)
        lab = hits[0] if hits else None
        rooms.append((lab, part.area, part))

tot = {}
for lab, a, part in rooms:
    print(lab, round(a, 2))
    if lab and lab[1] is not None:
        tot[lab[1]] = tot.get(lab[1], 0) + a
print('unit net areas:', {k: round(v, 1) for k, v in sorted(tot.items())})
claimed = sum(a for lab, a, _ in rooms if lab)
print('claimed', round(claimed, 1), 'plate', data['plate_area'])
unlab = [(round(a, 2), p.bounds) for lab, a, p in rooms if lab is None]
print('unlabelled faces:', unlab)
