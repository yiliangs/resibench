import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geom import DATA, outline, to_st, to_xy

FACADE = float(sys.argv[1]) if len(sys.argv) > 1 else 0.30
b = float(sys.argv[2]) if len(sys.argv) > 2 else 17.27
c = float(sys.argv[3]) if len(sys.argv) > 3 else 21.62
d = float(sys.argv[4]) if len(sys.argv) > 4 else 35.95

TL, TR = 0.30, 11.92
SB, ST = 0.30, 47.44

def R(s0, s1, t0, t1):
    return (s0, s1, t0, t1)

spaces = []
def S(name, unit, typ, rects, open_with=()):
    spaces.append(dict(name=name, unit=unit, type=typ, rects=rects, open_with=set(open_with)))

# UNIT 0 (3.5 Zi, 84)
S('u0_bed2', 0, 'bedroom', [R(SB, 3.4, TL, 5.0)])
S('u0_bed1', 0, 'bedroom', [R(SB, 3.4, 6.2, TR)])
S('u0_hall', 0, 'corridor', [R(SB, 3.4, 5.0, 6.2), R(3.4, 7.13, 2.8, 6.2)])
S('u0_bath', 0, 'bathroom', [R(3.4, 5.2, TL, 2.8)])
S('u0_stor', 0, 'storeroom', [R(5.2, 6.93, TL, 2.8)])
S('u0_liv', 0, 'living', [R(3.4, 7.13, 6.2, TR)])
S('u0_kit', 0, 'kitchen', [R(7.13, 9.66, 7.89, TR)])
# UNIT 1 (2.5 Zi, 77)
S('u1_bed', 1, 'bedroom', [R(9.86, 13.05, 6.7, TR)])
S('u1_bath', 1, 'bathroom', [R(9.86, 13.05, 3.9, 6.7)])
S('u1_stor', 1, 'storeroom', [R(9.86, 14.25, TL, 2.7)])
S('u1_hall', 1, 'corridor', [R(11.06, 14.25, 2.7, 3.9), R(13.05, 14.25, 3.9, TR)])
S('u1_liv', 1, 'living', [R(14.25, b, 4.5, TR)])
S('u1_kit', 1, 'kitchen', [R(14.25, b, TL, 4.5)])
# UNIT 2 (3.5 Zi, 83)
S('u2_bed1', 2, 'bedroom', [R(b, 19.35, 4.28, TR)])
S('u2_liv', 2, 'living', [R(19.35, c, 5.48, TR)])
S('u2_hall', 2, 'corridor', [R(19.35, c, 4.28, 5.48), R(19.95, c, 3.08, 4.28), R(c, 29.35, 3.08, 4.28)])
S('u2_kit', 2, 'kitchen', [R(b, 19.95, TL, 4.28)])
S('u2_storA', 2, 'storeroom', [R(19.95, c, TL, 3.08)])
S('u2_bed2', 2, 'bedroom', [R(25.55, 29.35, TL, 3.08)])
S('u2_bath', 2, 'bathroom', [R(23.55, 25.55, TL, 3.08)])
S('u2_storB', 2, 'storeroom', [R(c, 23.55, TL, 3.08)])
# UNIT 3 (4.5 Zi, 106)
S('u3_bed2', 3, 'bedroom', [R(c, 25.95, 8.81, TR)])
S('u3_bed3', 3, 'bedroom', [R(25.95, 29.87, 8.81, TR)])
S('u3_kit', 3, 'kitchen', [R(c, 25.0, 4.28, 6.88)])
S('u3_bath', 3, 'bathroom', [R(25.0, 26.82, 4.28, 6.88)])
S('u3_wc', 3, 'bathroom', [R(26.82, 27.94, 4.28, 6.88)])
S('u3_hall', 3, 'corridor', [R(27.94, 29.35, 4.28, 6.88), R(c, 29.87, 6.88, 8.81)])
S('u3_liv', 3, 'living', [R(29.87, d, 7.91, TR)])
S('u3_bed1', 3, 'bedroom', [R(32.25, d, TL, 3.9)])
S('u3_hall2', 3, 'corridor', [R(32.25, 33.45, 3.9, 7.91)])
S('u3_bath2', 3, 'bathroom', [R(33.45, d, 3.9, 5.9)])
S('u3_stor', 3, 'storeroom', [R(33.45, d, 5.9, 7.91)])
# UNIT 4 (4.5 Zi, 105)
S('u4_bed3', 4, 'bedroom', [R(d, 38.86, TL, 5.29)])
S('u4_hall', 4, 'corridor', [R(37.66, 38.96, 5.29, TR),
                              R(38.96, 41.64, 6.01, 7.21),
                              R(41.64, 44.54, 3.69, 6.81), R(44.54, 45.74, 4.19, 7.91)])
S('u4_bath2', 4, 'bathroom', [R(d, 37.66, 5.29, 7.61)])
S('u4_stor2', 4, 'storeroom', [R(d, 37.66, 7.61, TR)])
S('u4_kit', 4, 'kitchen', [R(38.96, 41.64, 7.21, TR)], open_with=('u4_liv',))
S('u4_liv', 4, 'living', [R(41.64, 44.54, 6.81, TR)], open_with=('u4_kit',))
S('u4_wc', 4, 'bathroom', [R(43.04, 44.54, TL, 3.69)])
S('u4_bath1', 4, 'bathroom', [R(41.64, 43.04, TL, 3.69)])
S('u4_bed1', 4, 'bedroom', [R(44.54, ST, 7.91, TR), R(45.74, ST, 4.19, 7.91)])
S('u4_bed2', 4, 'bedroom', [R(44.54, ST, TL, 4.19)])
# PUBLIC lobby at stair S3
S('lobby', None, 'corridor', [R(9.86, 11.06, 2.7, 3.9)])

# exact core extents in st frame
cst = []
for cc in DATA['cores']:
    pts = np.array([to_st(p) for p in cc['polygon']])
    cst.append((pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()))
S3, S1, S2 = cst[2], cst[0], cst[1]
E1, E2 = cst[3], cst[4]
# stair inner-edge / elevator shared walls fill the exact gap
CLR = 0.012  # clearance so rounded walls never encroach core clear inside
g1c = (S3[3] + E1[2]) / 2; g1t = E1[2] - S3[3] - 2*CLR
g2c = (S1[3] + E2[2]) / 2; g2t = E2[2] - S1[3] - 2*CLR
so = 0.1 + CLR   # stair face wall offset
eo = 0.075 + CLR # elevator wall offset
core_walls = [
    ([(S3[0]-so, -1.64), (S3[0]-so, E1[2])], 0.2),
    ([(S3[1]+so, -1.64), (S3[1]+so, TR)], 0.2),
    ([(S3[0]-so, g1c), (S3[1]+so, g1c)], g1t),
    ([(E1[0]-eo, g1c), (E1[0]-eo, E1[3]+eo)], 0.15),
    ([(E1[1]+eo, g1c), (E1[1]+eo, E1[3]+eo)], 0.15),
    ([(E1[0]-eo, E1[3]+eo), (E1[1]+eo, E1[3]+eo)], 0.15),
    ([(7.13, E1[2]), (7.13, E1[3]+0.15)], 0.1),
    ([(7.13, E1[3]+0.15), (E1[0]-eo, E1[3]+0.15)], 0.1),
    ([(S1[0]-so, -1.585), (S1[0]-so, E2[2])], 0.2),
    ([(S1[1]+so, -1.585), (S1[1]+so, E2[3]+0.15)], 0.2),
    ([(S1[0]-so, g2c), (S1[1]+so, g2c)], g2t),
    ([(E2[0]-eo, g2c), (E2[0]-eo, E2[3]+eo)], 0.15),
    ([(E2[1]+eo, g2c), (E2[1]+eo, E2[3]+eo)], 0.15),
    ([(29.87, E2[3]+eo), (E2[1]+eo, E2[3]+eo)], 0.15),
    ([(S2[0]-so, -1.61), (S2[0]-so, S2[3]+0.2)], 0.2),
    ([(S2[1]+so, -1.61), (S2[1]+so, S2[3]+0.2)], 0.2),
    ([(S2[0]-so, S2[3]+0.1+CLR), (S2[1]+so, S2[3]+0.1+CLR)], 0.2),
]

doors = [
    (S3[0]-so, 4.5, 1.0, 'entrance'),
    (1.8, 5.0, 0.8, 'room'), (1.8, 6.2, 0.8, 'room'),
    (4.3, 2.8, 0.8, 'room'), (6.0, 2.8, 0.8, 'room'),
    (5.0, 6.2, 0.8, 'room'), (7.13, 9.5, 0.9, 'room'),
    (S3[1]+so, 3.3, 1.0, 'room'), (11.06, 3.3, 1.0, 'entrance'),
    (13.05, 8.0, 0.8, 'room'), (13.05, 5.0, 0.8, 'room'),
    (11.5, 2.7, 0.8, 'room'), (14.25, 7.0, 0.8, 'room'), (14.25, 3.3, 0.8, 'room'),
    (S1[0]-so, 3.68, 1.0, 'entrance'),
    (19.35, 4.9, 0.8, 'room'), (20.5, 5.48, 0.8, 'room'), (19.95, 3.7, 0.8, 'room'),
    (20.8, 3.08, 0.8, 'room'), (27.0, 3.08, 0.8, 'room'), (24.5, 3.08, 0.8, 'room'),
    (23.0, 3.08, 0.8, 'room'),
    (S1[0]-so, 5.0, 1.0, 'entrance'),
    (23.0, 6.88, 0.8, 'room'), (25.7, 6.88, 0.8, 'room'), (27.4, 6.88, 0.8, 'room'),
    (23.5, 8.81, 0.8, 'room'), (27.5, 8.81, 0.8, 'room'),
    (29.87, 8.3, 0.8, 'room'), (32.8, 7.91, 0.9, 'room'),
    (34.0, 3.9, 0.8, 'room'), (33.45, 4.9, 0.8, 'room'), (33.45, 6.9, 0.8, 'room'),
    (40.3, S2[3]+0.1+CLR, 1.0, 'entrance'),
    (S2[0]-so, 9.0, 0.9, 'room'), (40.9, 7.21, 0.9, 'room'),
    (38.2, 5.29, 0.8, 'room'), (37.66, 6.4, 0.8, 'room'), (37.66, 9.5, 0.8, 'room'),
    (42.3, 3.69, 0.8, 'room'), (43.8, 3.69, 0.8, 'room'),
    (45.1, 7.91, 0.8, 'room'), (45.1, 4.19, 0.8, 'room'),
    (8.4, g1c, 0.9, 'room'), (30.8, g2c, 0.9, 'room'),
]

def rect_poly(r):
    s0, s1, t0, t1 = r
    return Polygon([(s0, t0), (s1, t0), (s1, t1), (s0, t1)])

def space_poly(sp):
    return unary_union([rect_poly(r) for r in sp['rects']])

walls_st = list(core_walls)
zero_st = []
polys = {sp['name']: space_poly(sp) for sp in spaces}
names = [sp['name'] for sp in spaces]
byname = {sp['name']: sp for sp in spaces}

def extend_seg(pts, amt):
    pts = list(pts)
    (s0, t0), (s1, t1) = pts[0], pts[-1]
    L = math.hypot(s1 - s0, t1 - t0)
    if L < 1e-9: return pts
    us, ut = (s1 - s0) / L, (t1 - t0) / L
    pts[0] = (s0 - us * amt, t0 - ut * amt)
    pts[-1] = (s1 + us * amt, t1 + ut * amt)
    return pts

for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, bb = byname[names[i]], byname[names[j]]
        if a['unit'] == bb['unit'] and a['unit'] is not None and a['type'] == bb['type'] == 'corridor':
            continue
        shared = polys[names[i]].boundary.intersection(polys[names[j]].boundary)
        if shared.is_empty or shared.length < 0.05:
            continue
        segs = []
        if shared.geom_type == 'LineString':
            segs = [shared]
        elif shared.geom_type == 'MultiLineString':
            segs = list(shared.geoms)
        elif shared.geom_type == 'GeometryCollection':
            segs = [g for g in shared.geoms if g.geom_type == 'LineString']
        for g in segs:
            if g.length < 0.05:
                continue
            pts = list(g.coords)
            same_unit = a['unit'] == bb['unit'] and a['unit'] is not None
            open_pair = names[j] in a['open_with'] or names[i] in bb['open_with']
            if open_pair:
                zero_st.append(pts)
            else:
                walls_st.append((extend_seg(pts, 0.06), 0.1 if same_unit else 0.2))

def ext_end(p):
    s, t = p
    if abs(t - TL) < 0.001: t = -0.02
    elif abs(t - TR) < 0.001: t = 12.24
    if abs(s - SB) < 0.001: s = -0.02
    elif abs(s - ST) < 0.001: s = 47.76
    return (s, t)

walls_st = [( [ext_end(p) for p in path], th) for path, th in walls_st]
zero_st = [[ext_end(p) for p in pts] for pts in zero_st]

def xy(s, t):
    p = to_xy(s, t)
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

walls_out = [{'path': [xy(s, t) for s, t in path], 'thickness': th} for path, th in walls_st]
for pts in zero_st:
    walls_out.append({'path': [xy(s, t) for s, t in pts], 'thickness': 0})

labels_out = []
for sp in spaces:
    r = max(sp['rects'], key=lambda r: (r[1]-r[0])*(r[3]-r[2]))
    lab = {'at': xy((r[0]+r[1])/2, (r[2]+r[3])/2), 'type': sp['type']}
    if sp['unit'] is not None:
        lab['unit'] = sp['unit']
    labels_out.append(lab)

doors_out = [{'at': xy(s, t), 'width': w, 'kind': k} for s, t, w, k in doors]
out = {'facade': FACADE, 'walls': walls_out, 'labels': labels_out, 'doors': doors_out}
json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ================= VERIFY =================
interior = outline.buffer(-FACADE, join_style=2)
cores = [Polygon(c['polygon']) for c in DATA['cores']]
core_u = unary_union(cores)
wallpolys = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
             for w in walls_out if w['thickness'] > 0]
zero_ls = [LineString(w['path']) for w in walls_out if w['thickness'] == 0]
wall_u = unary_union(wallpolys)
linework = unary_union([interior.boundary, core_u.boundary, wall_u.boundary] + zero_ls)
faces = [f for f in polygonize(linework)
         if interior.contains(f.representative_point())
         and not core_u.intersects(f.representative_point())
         and not wall_u.intersects(f.representative_point())]

face_info = []
for f in faces:
    lab = None
    for L in labels_out:
        if f.contains(Point(L['at'])):
            lab = L; break
    face_info.append((f, lab))

print('faces:', len(faces), 'labels:', len(labels_out))
print('unlabeled:', [(round(f.area, 2)) for f, lab in face_info if lab is None])
multi = [(lab['type'], lab.get('unit'), sum(1 for f, l in face_info if l is lab)) for f, lab in face_info if lab]
unit_areas = {}
room_report = {}
for f, lab in face_info:
    if lab is None: continue
    u = lab.get('unit')
    unit_areas[u] = unit_areas.get(u, 0) + f.area
    room_report.setdefault(u, []).append((lab['type'], round(f.area, 2)))
targets = {p['unit_index']: p['net_area'] for p in DATA['programme']}
for u in sorted(unit_areas, key=lambda x: (x is None, x)):
    tgt = targets.get(u)
    print('unit', u, 'net', round(unit_areas[u], 2), 'target', tgt,
          'diff', round(unit_areas[u]-tgt, 2) if tgt else '')
    for typ, a in sorted(room_report[u]):
        print('   ', typ, a)

def side_face(pt):
    for f, lab in face_info:
        if f.contains(Point(pt)):
            return lab
    for c in cores:
        if c.contains(Point(pt)):
            return {'type': 'CORE'}
    return None

print('--- door problems ---')
for D, (s, t, w, k) in zip(doors_out, doors):
    eps = 0.25
    a = side_face(to_xy(s+eps, t)); bb = side_face(to_xy(s-eps, t))
    cc = side_face(to_xy(s, t+eps)); dd = side_face(to_xy(s, t-eps))
    pair = None
    if a and bb and a is not bb: pair = (a, bb)
    elif cc and dd and cc is not dd: pair = (cc, dd)
    def desc(l):
        if l is None: return 'NONE'
        if l['type'] == 'CORE': return 'CORE'
        return f"u{l.get('unit')}:{l['type']}"
    if pair is None:
        print('BAD', k, (s, t), desc(a), desc(bb), desc(cc), desc(dd))

# connectivity per unit
print('--- connectivity ---')
adj = {}
for D, (s, t, w, k) in zip(doors_out, doors):
    eps = 0.25
    a = side_face(to_xy(s+eps, t)); bb = side_face(to_xy(s-eps, t))
    cc = side_face(to_xy(s, t+eps)); dd = side_face(to_xy(s, t-eps))
    pair = None
    if a and bb and a is not bb: pair = (a, bb)
    elif cc and dd and cc is not dd: pair = (cc, dd)
    if pair and pair[0].get('type') != 'CORE' and pair[1].get('type') != 'CORE':
        adj.setdefault(id(pair[0]), set()).add(id(pair[1]))
        adj.setdefault(id(pair[1]), set()).add(id(pair[0]))
# zero-wall open adjacency
for zl, pts in zip(zero_ls, zero_st):
    p0, p1 = pts[0], pts[-1]
    mid = ((p0[0]+p1[0])/2, (p0[1]+p1[1])/2)
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]
    L = math.hypot(dx, dy); nx, ny = -dy/L*0.15, dx/L*0.15
    a = side_face(to_xy(mid[0]+nx, mid[1]+ny)); bb = side_face(to_xy(mid[0]-nx, mid[1]-ny))
    if a and bb and a is not bb:
        adj.setdefault(id(a), set()).add(id(bb))
        adj.setdefault(id(bb), set()).add(id(a))
lab_by_id = {id(l): l for f, l in face_info if l}
for u in range(5):
    labs = [l for l in lab_by_id.values() if l.get('unit') == u]
    start = None
    for D, (s, t, w, k) in zip(doors_out, doors):
        if k != 'entrance': continue
        eps = 0.25
        a = side_face(to_xy(s+eps, t)); bb = side_face(to_xy(s-eps, t))
        cc = side_face(to_xy(s, t+eps)); dd = side_face(to_xy(s, t-eps))
        for x, y in ((a, bb), (cc, dd)):
            if x and y and x is not y:
                if x.get('unit') == u: start = x
                if y.get('unit') == u: start = y
    if start is None:
        print('unit', u, 'NO ENTRANCE'); continue
    seen = {id(start)}; stack = [start]
    while stack:
        cur = stack.pop()
        for nid in adj.get(id(cur), ()):
            if nid not in seen:
                seen.add(nid); stack.append(lab_by_id[nid])
    missing = [l['type'] for l in labs if id(l) not in seen]
    print('unit', u, 'rooms', len(labs), 'unreachable', missing)
