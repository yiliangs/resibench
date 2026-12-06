import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from geom import INPUT, to_uv, to_xy, outline_uv, cores_uv

outline = Polygon(outline_uv)
FAC = 0.3
inner = outline.buffer(-FAC)

walls = []
labels = []
doors = []

def seg(u1, v1, u2, v2, t=0.15):
    walls.append(([(u1, v1), (u2, v2)], t))

def L(pt, typ, unit=None):
    labels.append((pt, typ, unit))

def D(u, v, w=0.85, kind='room'):
    doors.append(((u, v), w, kind))

def ring(poly, t=0.15, skip=None):
    ext = list(poly.exterior.coords)
    for i in range(len(ext)-1):
        a, b = ext[i], ext[i+1]
        if skip and skip(a, b):
            continue
        seg(a[0], a[1], b[0], b[1], t)

# ---------------- global walls ----------------
seg(7.817, 0.1, 7.817, 13.7)      # unit0|unit1 (+stair1 left)
seg(25.871, 0.1, 25.871, 5.85)    # unit1|unit3 lower (+hall-left left)
seg(25.871, 8.542, 25.871, 13.7)  # unit1|unit3 upper (+stair2 right)
seg(7.817, 4.45, 25.871, 4.45)     # spine bottom
seg(12.05, 5.85, 16.0, 5.85)        # spine top (unit2 vestibule/bath/store bottom)
seg(19.075, 5.85, 23.133, 5.85)    # spine top (unit2 kitchen/dining bottom)
seg(12.05, 5.85, 12.05, 9.7)      # branch1 right
seg(27.35, 4.45, 27.35, 9.8)      # branch2 right
seg(23.133, 5.85, 23.133, 8.542)   # unit2 right lower | niche3
# unit2 hall top (bedrooms bottom), open to living
seg(10.525, 9.7, 17.5, 9.7)
seg(17.4, 9.7, 22.6, 9.7, 0.0)
seg(22.5, 9.7, 23.133, 9.7)
# unit2 hall bottom, open to dining and hall-extension
seg(13.0, 8.5, 16.5, 8.5)
seg(17.138, 8.5, 21.3, 8.5)
seg(21.3, 8.5, 23.133, 8.5, 0.0)
seg(13.0, 6.72, 17.25, 6.72)      # niche1 top (bath/store bottom)
seg(19.075, 5.85, 19.075, 8.5)     # kitchen left | niche1/hall-ext
seg(17.138, 6.428, 19.075, 6.428)  # niche1 top under shaft5
seg(21.3, 5.925, 21.3, 8.5)       # kitchen|dining
seg(14.6, 5.925, 14.6, 8.5)       # bath|store
seg(13.0, 5.925, 13.0, 8.5)       # vestibule|bath
seg(16.5, 5.925, 16.5, 8.5)       # store right
seg(13.375, 9.7, 13.375, 13.7)   # bedA|bedB
seg(16.3, 9.7, 16.3, 13.7)      # bedB|living

# ---------------- unit 0 ----------------
seg(2.9, 0.1, 2.9, 4.4)
seg(5.9, -2.0, 5.9, 9.0)
seg(0.1, 4.4, 7.817, 4.4)
seg(1.9, 4.4, 1.9, 9.0)
seg(0.1, 9.0, 2.9, 9.0)
seg(2.975, 9.0, 5.1, 9.0, 0.0)
seg(5.0, 9.0, 7.817, 9.0)
seg(2.9, 9.0, 2.9, 13.7)
seg(5.9, 6.6, 7.817, 6.6)
seg(5.9, 2.3, 7.817, 2.3)
L((1.5, 11.2), 'bedroom', 0)
L((1.5, 2.2), 'bedroom', 0)
L((4.4, 2.2), 'bedroom', 0)
L((5.2, 11.5), 'living', 0)
L((6.8, 3.3), 'kitchen', 0)
L((6.8, 1.2), 'storeroom', 0)
L((6.8, 5.5), 'corridor', 0)
L((6.8, 7.8), 'bathroom', 0)
L((1.0, 6.5), 'bathroom', 0)
L((3.8, 6.5), 'dining', 0)
D(7.817, 5.15, 0.95, 'entrance')
D(6.8, 4.4)
D(6.8, 2.3)
D(6.8, 6.6)
D(1.9, 5.5)
D(2.4, 4.4); D(4.4, 4.4)
D(2.9, 11.2)
D(5.9, 5.5)
seg(10.6, 8.8, 10.6, 9.5)        # stair1 door wall
seg(25.95, 8.8, 25.95, 9.5)      # stair2 door wall
D(10.6, 9.15, 0.95, 'room')      # corridor -> stair1
D(25.95, 9.15, 0.95, 'room')     # corridor -> stair2

# ---------------- unit 1 ----------------
seg(7.817, 3.3, 11.49, 3.3)
seg(11.49, 0.0, 11.49, 3.3)
seg(11.4, 3.3, 15.5, 3.3, 0.0)
seg(15.31, 0.0, 15.31, 3.3)
seg(16.82, 0.25, 16.82, 2.775)
seg(15.31, 2.775, 18.31, 2.775)
seg(18.31, -2.05, 18.31, 3.3)
seg(18.31, 3.3, 21.9, 3.3)
seg(21.9, 0.0, 21.9, 3.3)
seg(21.9, 3.2, 21.9, 4.45, 0.0)
L((9.6, 1.8), 'bedroom', 1)
L((13.3, 1.8), 'dining', 1)
L((16.05, 1.4), 'kitchen', 1)
L((17.55, 1.4), 'bathroom', 1)
L((20.0, 1.8), 'bedroom', 1)
L((23.8, 2.2), 'living', 1)
L((10.5, 3.85), 'corridor', 1)
D(9.5, 4.45, 0.95, 'entrance')
D(9.6, 3.3)
D(16.0, 2.775)
D(17.6, 2.775)
D(19.8, 3.3)

# ---------------- unit 2 ----------------
L((11.9, 11.5), 'bedroom', 2)
L((14.7, 11.5), 'bedroom', 2)
L((19.5, 11.5), 'living', 2)
L((20.1, 7.0), 'kitchen', 2)
L((22.2, 7.0), 'dining', 2)
L((13.8, 7.6), 'bathroom', 2)
L((15.3, 7.6), 'storeroom', 2)
L((12.4, 9.0), 'corridor', 2)
D(12.05, 7.5, 0.95, 'entrance')
D(12.5, 9.7); D(14.7, 9.7)
D(20.8, 8.5)
D(13.8, 8.5); D(15.3, 8.5)
D(16.5, 7.5)

# ---------------- unit 3 ----------------
seg(25.871, 9.8, 28.8, 9.8)
seg(28.8, 9.8, 33.5, 9.8)
seg(25.871, 5.85, 27.35, 5.85)   # hall-left top | branch2
seg(26.85, 9.8, 26.85, 13.7)    # store|living
seg(27.15, 0.05, 27.15, 3.4)       # hall-left|bedB
seg(27.15, 3.4, 30.5, 3.4)        # bedB top
seg(30.5, 0.05, 30.5, 4.4)       # bedB|bedC
seg(27.15, 4.4, 28.8, 4.4, 0.0)   # hall3 open to hall2
seg(28.8, 4.4, 33.5, 4.4)        # bottom band top
seg(27.15, 3.3, 27.15, 5.9, 0.0)  # hall-left open to hall3/hall2
seg(28.8, 7.3, 28.8, 9.8)         # hall2|bath1
seg(28.8, 4.4, 28.8, 7.3)        # kitchen|hall2
seg(30.5, 4.4, 30.5, 9.8)         # kitchen/bath1|bedA
seg(28.8, 7.3, 30.5, 7.3)         # kitchen|bath1
seg(30.575, 6.3, 32.0, 6.3)       # bath2 top
seg(32.0, 4.4, 32.0, 6.3)         # bath2 right
L((30.0, 11.6), 'living', 3)
L((32.3, 8.0), 'bedroom', 3)
L((28.8, 1.8), 'bedroom', 3)
L((31.9, 2.2), 'bedroom', 3)
L((29.6, 6.0), 'kitchen', 3)
L((29.6, 8.8), 'bathroom', 3)
L((31.2, 5.3), 'bathroom', 3)
L((26.5, 11.6), 'storeroom', 3)
L((26.5, 2.5), 'corridor', 3)
L((28.5, 3.9), 'corridor', 3)
L((27.9, 8.5), 'corridor', 3)
D(25.871, 5.15, 0.95, 'entrance')
D(27.15, 1.0); D(27.15, 2.0); D(28.9, 3.4)
D(30.5, 3.85)
D(27.9, 9.8); D(28.8, 5.8); D(29.7, 9.8); D(31.9, 9.8)
D(31.3, 6.3)
D(26.85, 11.5)

# ---------------- core walls ----------------
core_polys = [p for t, p in cores_uv]
for i, p in enumerate(core_polys):
    if i == 7:
        ring(p, skip=lambda a, b: abs(a[0]-7.817) < 0.01 and abs(b[0]-7.817) < 0.01)
    elif i == 13:
        ring(p, skip=lambda a, b: abs(a[0]-25.871) < 0.01 and abs(b[0]-25.871) < 0.01)
    else:
        ring(p)

# ---------------- public corridor ----------------
L((14.0, 5.15), 'corridor')

# ================= self-check =================
bands = []
seps = []
for pts, t in walls:
    if t > 0:
        bands.append(LineString(pts).buffer(t/2, cap_style=2, join_style=2))
    else:
        seps.append(LineString(pts).buffer(0.002, cap_style=2, join_style=2))
cores_u = unary_union(core_polys)
occupied = unary_union(bands + [cores_u])
free = inner.difference(unary_union([b.buffer(0.003) for b in bands] + seps + [cores_u]))
comps = list(free.geoms) if isinstance(free, MultiPolygon) else [free]

unit_area = {i: 0.0 for i in range(4)}
unit_rooms = {i: [] for i in range(4)}
corr_area = 0.0
used = 0.0
seen = set()
report = []
for pt, typ, unit in labels:
    p = Point(pt)
    c = None
    for j, cc in enumerate(comps):
        if cc.covers(p):
            c = cc; cid = j; break
    if c is None:
        report.append(('LABEL BAD', pt, typ, unit)); continue
    if cid in seen:
        report.append(('DUP LABEL', pt, typ, unit)); continue
    seen.add(cid)
    a = c.area
    used += a
    if unit is None:
        corr_area += a
    else:
        unit_area[unit] += a
        unit_rooms[unit].append((typ, round(a, 2)))
    report.append((typ, unit, round(a, 2)))

print('--- spaces ---')
for r in report:
    print(r)
print('--- unit nets ---')
targets = [99, 82, 81, 99]
for i in range(4):
    rooms = sum(1 for t, a in unit_rooms[i] if t in ('bedroom', 'living')) + \
            0.5*sum(1 for t, a in unit_rooms[i] if t == 'kitchen')
    print(i, round(unit_area[i], 2), 'target', targets[i],
          'dev %.1f%%' % (100*(unit_area[i]-targets[i])/targets[i]),
          'rooms', rooms, unit_rooms[i])
print('corridor area %.2f  share %.2f%% (limit 8.7)' % (corr_area, 100*corr_area/outline.area))
wall_area = unary_union(bands).area
fac_area = outline.area - inner.area
print('coverage %.2f%%' % (100*(used + wall_area + cores_u.area + fac_area)/outline.area))
print('free unlabeled %.2f' % (free.area - used))
# small free components (potential unused slivers)
sliv = [(round(c.area,3), tuple(round(x,2) for x in c.representative_point().coords[0])) for c in comps if c.area < 1.0]
print('small free comps:', sliv)

# ================= emit =================
def r2(p):
    x, y = to_xy(p)
    return [round(x, 2), round(y, 2)]

out = {
    'facade': FAC,
    'walls': [{'path': [r2(p) for p in pts], 'thickness': t} for pts, t in walls],
    'labels': [{'at': r2(pt), 'type': typ, **({'unit': unit} if unit is not None else {})}
               for pt, typ, unit in labels],
    'doors': [{'at': r2(pt), 'width': w, 'kind': k} for pt, w, k in doors],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json:', len(walls), 'walls,', len(labels), 'labels,', len(doors), 'doors')
