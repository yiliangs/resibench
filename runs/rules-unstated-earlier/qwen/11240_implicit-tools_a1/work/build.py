import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import numpy as np

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
cores = [c['polygon'] for c in data['cores']]

dx, dy = 8.04-12.78, 0.01-3.84
L = math.hypot(dx, dy)
a = (-dx/L, -dy/L); b = (-a[1], a[0])
def to_st(p): return (p[0]*a[0]+p[1]*a[1], p[0]*b[0]+p[1]*b[1])
def to_xy(p): return (p[0]*a[0]+p[1]*b[0], p[0]*a[1]+p[1]*b[1])

FAC = 0.3
# stair enclosure wall offset (half thickness + clearance) outside core edge
SO = 0.12
# west stair A core: s[14.09,16.81], t[1.16,7.39]
WA_W = 14.09 - SO   # 13.97
WA_E = 16.81 + SO   # 16.93
WA_S = 1.16 - SO    # 1.04
# east stair B core: s[31.67,34.42], t[-1.14,5.08]
WB_W = 31.67 - SO   # 31.55
WB_E = 34.42 + SO   # 34.54
WB_S = -1.14 - SO   # -1.26

walls = []  # (path_st, thickness)
def W(pts, t): walls.append((pts, t))

# ---- stair enclosures + landings + spurs ----
W([(WA_W, WA_S), (WA_W, 7.72)], 0.2)          # stair A west (extended south below)
W([(WA_W, -6.17), (WA_W, WA_S)], 0.2)         # unit0/2 demising south of stair A
W([(WA_E, -6.17), (WA_E, 7.72)], 0.2)         # stair A east / landing east / bed3 east
W([(WA_W, WA_S), (WA_E, WA_S)], 0.2)          # stair A south
W([(6.24, 6.1), (WA_W, 6.1)], 0.15)           # spur A south wall
W([(WA_W, -0.4), (WA_E, -0.4)], 0.15)         # landing A south wall

W([(WB_W, -7.36), (WB_W, 5.37)], 0.2)         # stair B west / unit3 spine / bed3 west
W([(WB_E, -8.52), (WB_E, 5.37)], 0.2)         # stair B east / unit1 west / bed3 east
W([(WB_W, WB_S), (WB_E, WB_S)], 0.2)          # stair B south
W([(WB_E, 3.75), (42.2, 3.75)], 0.15)         # spur B south wall
W([(WB_W, -2.7), (WB_E, -2.7)], 0.15)         # landing B south wall

# ---- unit 2 / unit 3 demising ----
W([(24.31, -7.35), (24.31, 5.37)], 0.2)

# ---- unit 0 (3.5, west of stair A) ----
W([(11.4, -5.04), (11.4, 6.1)], 0.1)          # spine
W([(6.24, 3.3), (11.4, 3.3)], 0.1)            # bed1 south
W([(6.24, 1.0), (11.4, 1.0)], 0.1)            # living north
W([(9.0, 1.0), (9.0, 3.3)], 0.1)              # bath/storage
W([(11.4, 0.0), (WA_W, 0.0)], 0.1)            # hall/bed2
W([(6.24, -2.2), (9.0, -2.2)], 0.0)           # kitchen open
W([(9.0, -5.04), (9.0, -2.2)], 0.0)
W([(12.36, -4.74), (WA_W, -4.74)], 0.1)       # balcony north
W([(12.36, -6.17), (12.36, -4.74)], 0.1)      # balcony west

# ---- unit 2 (4.5, east+south of stair A) ----
W([(WA_E, 4.2), (24.31, 4.2)], 0.1)           # bed1/bed2 south + passage north
W([(20.6, 4.2), (20.6, 7.72)], 0.1)           # bed1/bed2
W([(19.0, -0.5), (19.0, 4.2)], 0.1)           # hall east
W([(19.0, 3.2), (24.31, 3.2)], 0.1)           # passage south
W([(19.0, 1.0), (21.2, 1.0)], 0.1)            # bath/storage
W([(21.2, -0.5), (21.2, 3.2)], 0.1)           # storage|kitchen / bath|kitchen
W([(WA_E, -0.5), (21.2, -0.5)], 0.1)          # hall+storage south / living north
W([(21.2, -0.5), (24.31, -0.5)], 0.0)         # kitchen open to living
W([(19.76, -4.72), (21.5, -4.72), (21.5, -4.2), (24.31, -4.2)], 0.1)  # balcony north (unit2)
W([(19.76, -6.15), (19.76, -4.72)], 0.1)      # balcony west

# ---- unit 1 (3.5, east of stair B) ----
W([(37.11, -7.33), (37.11, 3.75)], 0.1)       # spine
W([(37.11, 0.875), (42.2, 0.875)], 0.1)       # bed1 south
W([(37.11, -1.425), (42.2, -1.425)], 0.1)     # living north
W([(39.51, -1.425), (39.51, 0.875)], 0.1)     # bath/storage
W([(WB_E, -2.425), (37.11, -2.425)], 0.1)     # hall/bed2
W([(39.4, -4.5), (42.2, -4.5)], 0.0)          # kitchen open
W([(39.4, -7.33), (39.4, -4.5)], 0.0)

# ---- unit 3 (4.5, west+south of stair B) ----
W([(24.31, 1.85), (WB_W, 1.85)], 0.1)         # bed1/bed2 south + passage north
W([(28.2, 1.85), (28.2, 5.37)], 0.1)          # bed1/bed2
W([(29.48, -2.85), (29.48, 1.85)], 0.1)       # hall west
W([(24.31, 0.85), (29.48, 0.85)], 0.1)        # passage south
W([(27.28, -1.35), (29.48, -1.35)], 0.1)      # bath/storage
W([(27.28, -2.85), (27.28, 0.85)], 0.1)       # kitchen|storage/bath
W([(27.28, -2.85), (WB_W, -2.85)], 0.1)       # hall+storage south / living north
W([(24.31, -2.85), (27.28, -2.85)], 0.0)      # kitchen open to living
W([(24.31, -7.03), (28.78, -7.03)], 0.1)      # balcony north (unit3)
W([(28.78, -8.5), (28.78, -7.03)], 0.1)       # balcony east

labels = []  # (point_st, type, unit)
def L(p, t, u=None): labels.append((p, t, u))
# public
L((10.0, 6.75), 'corridor')          # spur A
L((15.45, 0.3), 'corridor')          # landing A
L((38.3, 4.4), 'corridor')           # spur B
L((33.05, -2.0), 'corridor')         # landing B
# unit 0
L((8.8, 4.7), 'bedroom', 0)
L((10.2, 2.15), 'bathroom', 0)
L((7.7, 2.15), 'storeroom', 0)
L((8.8, -1.0), 'living', 0)
L((7.7, -3.5), 'kitchen', 0)
L((12.6, 3.0), 'corridor', 0)
L((12.6, -2.4), 'bedroom', 0)
L((13.1, -5.3), 'balcony', 0)
# unit 2
L((18.8, 5.8), 'bedroom', 2)
L((22.4, 5.8), 'bedroom', 2)
L((18.0, 1.5), 'corridor', 2)
L((22.0, 3.7), 'corridor', 2)
L((20.1, 2.1), 'bathroom', 2)
L((20.1, 0.25), 'storeroom', 2)
L((22.7, 1.3), 'kitchen', 2)
L((20.5, -2.5), 'living', 2)
L((15.45, -3.0), 'bedroom', 2)
L((22.0, -5.3), 'balcony', 2)
# unit 1
L((39.5, 2.3), 'bedroom', 1)
L((38.3, -0.3), 'bathroom', 1)
L((40.7, -0.3), 'storeroom', 1)
L((39.5, -4.2), 'living', 1)
L((40.7, -5.8), 'kitchen', 1)
L((35.9, 0.6), 'corridor', 1)
L((35.9, -4.7), 'bedroom', 1)
# unit 3
L((26.4, 3.5), 'bedroom', 3)
L((29.8, 3.5), 'bedroom', 3)
L((30.5, -0.5), 'corridor', 3)
L((26.0, 1.35), 'corridor', 3)
L((28.4, -0.25), 'bathroom', 3)
L((28.4, -2.1), 'storeroom', 3)
L((25.9, -1.0), 'kitchen', 3)
L((28.0, -5.0), 'living', 3)
L((33.0, -5.0), 'bedroom', 3)
L((26.5, -7.6), 'balcony', 3)

doors = []  # (point_st, width, kind)
def D(p, w, k): doors.append((p, w, k))
# public <-> stairs
D((WA_W, 6.8), 1.0, 'room')
D((15.45, WA_S), 1.0, 'room')
D((WB_E, 4.4), 1.0, 'room')
D((33.05, WB_S), 1.0, 'room')
# entrances
D((12.6, 6.1), 1.0, 'entrance')   # unit0
D((WA_E, 0.3), 1.0, 'entrance')   # unit2
D((36.5, 3.75), 1.0, 'entrance')  # unit1
D((WB_W, -2.0), 1.0, 'entrance')  # unit3
# unit0 rooms
D((11.4, 4.7), 0.8, 'room')
D((11.4, 2.15), 0.8, 'room')
D((7.7, 1.0), 0.8, 'room')
D((11.4, 0.5), 0.9, 'room')
D((11.4, -2.0), 0.8, 'room')
D((13.1, -4.74), 0.8, 'room')
# unit2 rooms
D((18.0, 4.2), 0.8, 'room')
D((19.0, 3.7), 0.9, 'room')       # hall -> passage
D((22.4, 4.2), 0.8, 'room')
D((19.0, 2.1), 0.8, 'room')
D((19.0, 0.25), 0.8, 'room')
D((18.0, -0.5), 0.9, 'room')      # living from hall
D((16.93, -2.5), 0.8, 'room')     # bed3 from living
D((22.5, -4.2), 0.8, 'room')      # balcony
# unit1 rooms
D((37.11, 2.3), 0.8, 'room')
D((37.11, -0.3), 0.8, 'room')
D((40.7, -1.425), 0.8, 'room')
D((37.11, -1.9), 0.9, 'room')
D((37.11, -4.7), 0.8, 'room')
# unit3 rooms
D((26.4, 1.85), 0.8, 'room')
D((29.48, 1.35), 0.9, 'room')     # hall -> passage
D((29.8, 1.85), 0.8, 'room')
D((29.48, -0.25), 0.8, 'room')
D((29.48, -2.1), 0.8, 'room')
D((30.5, -2.85), 0.9, 'room')     # living from hall
D((31.55, -5.0), 0.8, 'room')     # bed3 from living
D((26.5, -7.03), 0.8, 'room')     # balcony unit3

# ---------- transform to xy, round ----------
def r2(p): return [round(p[0], 2), round(p[1], 2)]
out = {'facade': FAC, 'walls': [], 'labels': [], 'doors': []}
for pts, t in walls:
    out['walls'].append({'path': [r2(to_xy(p)) for p in pts], 'thickness': t})
for p, t, u in labels:
    d = {'at': r2(to_xy(p)), 'type': t}
    if u is not None: d['unit'] = u
    out['labels'].append(d)
for p, w, k in doors:
    out['doors'].append({'at': r2(to_xy(p)), 'width': w, 'kind': k})

json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---------- verify in xy ----------
lay = json.load(open('/home/agent/work/layout.json'))
outer = Polygon(outline)
inner = outer.buffer(-FAC, join_style=2)
bands = []
for w in lay['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
core_polys = [Polygon(c) for c in cores]
solid = unary_union(bands + core_polys)
free = inner.difference(solid)
zero_lines = [LineString(w['path']) for w in lay['walls'] if w['thickness'] == 0]
polys = list(polygonize(unary_union([inner.boundary, solid.boundary] + zero_lines)))
# keep only polygons inside inner and not inside solid
spaces = [p for p in polys if inner.contains(p.representative_point()) and not solid.contains(p.representative_point())]
print('num spaces', len(spaces))
lab_info = []
for lab in lay['labels']:
    pt = Point(lab['at'])
    hit = [i for i, p in enumerate(spaces) if p.contains(pt)]
    if len(hit) != 1:
        print('LABEL PROBLEM', lab, 'hits', len(hit))
        lab_info.append(None)
    else:
        lab_info.append(hit[0])
unit_area = {}
for lab, i in zip(lay['labels'], lab_info):
    if i is None: continue
    ar = spaces[i].area
    u = lab.get('unit')
    print(f"{lab['type']:10s} u={u} area={ar:6.2f}")
    if u is not None and lab['type'] != 'balcony':
        unit_area[u] = unit_area.get(u, 0) + ar
print('UNIT NET AREAS:', {k: round(v, 2) for k, v in sorted(unit_area.items())})
print('targets: 0:76 1:77 2:96 3:96')
# unlabeled spaces
labeled = set(i for i in lab_info if i is not None)
for i, p in enumerate(spaces):
    if i not in labeled and p.area > 0.05:
        b = p.bounds
        print('UNLABELED space area', round(p.area, 3), 'st bounds',
              tuple(round(v, 3) for v in (to_st((b[0], b[1])) + to_st((b[2], b[3])))))
# door checks: each door on a wall band, connects two spaces
for d in lay['doors']:
    pt = Point(d['at'])
    on = [w for w in lay['walls'] if LineString(w['path']).distance(pt) < 0.02 and w['thickness'] > 0]
    if not on:
        print('DOOR NOT ON WALL', d)
        continue
    w = on[0]
    ls = LineString(w['path'])
    # find segment direction
    coords = list(ls.coords)
    best = None
    for i in range(len(coords)-1):
        seg = LineString(coords[i:i+2])
        if seg.distance(pt) < 0.03:
            vx, vy = coords[i+1][0]-coords[i][0], coords[i+1][1]-coords[i][1]
            n = math.hypot(vx, vy)
            nx, ny = -vy/n, vx/n
            best = (nx, ny)
            break
    if best is None:
        print('DOOR SEG?', d); continue
    nx, ny = best
    off = w['thickness']/2 + 0.06
    p1 = Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
    p2 = Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
    s1 = [i for i, p in enumerate(spaces) if p.contains(p1)]
    s2 = [i for i, p in enumerate(spaces) if p.contains(p2)]
    core_side = any(c.contains(p1) or c.contains(p2) for c in core_polys)
    if (not s1 or not s2) and not core_side:
        print('DOOR SIDE MISSING', d, s1, s2)
