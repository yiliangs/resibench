import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]

# rotated frame: s across width, t along length
TH = math.atan2(6.63, 40.08)
C, S = math.cos(TH), math.sin(TH)
def w(s, t):
    return (round(s*C + t*S, 2), round(-s*S + t*C, 2))
def st(x, y):
    return (x*C - y*S, x*S + y*C)

print('plate area', outline.area)
for i, c in enumerate(cores):
    pts = [st(*p) for p in c.exterior.coords]
    ss = [p[0] for p in pts]; tt = [p[1] for p in pts]
    print('core', i, DATA['cores'][i]['type'], 'area %.2f' % c.area,
          's %.2f..%.2f t %.2f..%.2f' % (min(ss), max(ss), min(tt), max(tt)))

import os
FACADE = float(os.environ.get('FACADE', 0.30))
IW = float(os.environ.get('IW', 0.12))   # internal wall
DW = float(os.environ.get('DW', 0.20))   # demising / boundary wall

walls = []  # (path in st, thickness)
def W(pts, th):
    walls.append((pts, th))

# ---- boundary walls ----
W([(0.73,13.41),(7.8,13.41)], DW)
W([(5.06,13.41),(7.58,13.41)], 0.40)          # over shaft B
W([(7.8,12.09),(7.8,14.75)], DW)              # corridor 1 west
W([(7.8,12.09),(14.55,12.09)], DW)            # stair 1 south
W([(7.8,14.75),(14.55,14.75)], DW)            # stair 1 north
W([(9.24,12.09),(9.24,14.75)], 0.14)          # stair 1 west
W([(0.73,24.35),(13.58,24.35)], DW)
W([(5.60,24.355),(7.60,24.355)], 0.62)        # over shafts C/D
W([(0.73,35.30),(7.8,35.30)], DW)
W([(5.06,35.295),(7.57,35.295)], 0.40)        # over shaft E
W([(7.8,33.97),(7.8,36.64)], DW)              # corridor 2 west
W([(7.8,33.97),(14.55,33.97)], DW)            # stair 2 south
W([(7.8,36.64),(14.55,36.64)], DW)            # stair 2 north
W([(9.24,33.97),(9.24,36.64)], 0.14)          # stair 2 west
if FACADE < 0.50:
    W([(5.60,2.72),(7.65,2.72)], 0.34)        # over shaft A
    W([(5.60,45.99),(7.65,45.99)], 0.34)      # over shaft F

# ---- unit 0 ----
W([(5.0,2.42),(5.0,7.2)], IW)
W([(5.0,7.2),(5.0,10.0)], 0.0)
W([(5.0,10.0),(5.0,13.41)], IW)
W([(0.73,10.0),(5.0,10.0)], IW)
W([(5.0,5.6),(7.8,5.6)], IW)
W([(5.0,7.2),(7.8,7.2)], IW)
W([(5.0,10.0),(7.8,10.0)], 0.0)
W([(7.8,2.42),(7.8,4.4)], IW)
W([(7.8,4.4),(7.8,12.09)], IW)
W([(7.8,4.4),(9.6,4.4)], IW)
W([(9.6,2.42),(9.6,12.09)], IW)
W([(9.6,7.4),(13.58,7.4)], IW)
# ---- unit 1 ----
W([(5.0,13.41),(5.0,16.8)], IW)
W([(5.0,16.8),(5.0,19.6)], 0.0)
W([(5.0,19.6),(5.0,24.35)], IW)
W([(0.73,16.9),(5.0,16.9)], IW)
W([(5.0,16.8),(7.8,16.8)], 0.0)
W([(5.0,19.6),(7.8,19.6)], IW)
W([(5.0,21.2),(7.8,21.2)], IW)
W([(7.8,14.75),(7.8,22.9)], IW)
W([(7.8,22.9),(7.8,24.35)], IW)
W([(7.8,22.9),(9.6,22.9)], IW)
W([(9.6,14.75),(9.6,24.35)], IW)
W([(9.6,19.6),(13.58,19.6)], IW)
# ---- unit 2 ----
W([(5.0,24.35),(5.0,29.2)], IW)
W([(5.0,29.2),(5.0,32.0)], 0.0)
W([(5.0,32.0),(5.0,35.30)], IW)
W([(0.73,32.0),(5.0,32.0)], IW)
W([(5.0,32.0),(7.8,32.0)], 0.0)
W([(5.0,29.2),(7.8,29.2)], IW)
W([(5.0,27.6),(7.8,27.6)], IW)
W([(7.8,24.35),(7.8,25.9)], IW)
W([(7.8,25.9),(7.8,33.97)], IW)
W([(7.8,25.9),(9.6,25.9)], IW)
W([(9.6,24.35),(9.6,33.97)], IW)
W([(9.6,29.1),(13.58,29.1)], IW)
# ---- unit 3 ----
W([(5.0,35.30),(5.0,40.2)], IW)
W([(5.0,40.2),(5.0,43.0)], 0.0)
W([(5.0,43.0),(5.0,46.29)], IW)
W([(0.73,38.8),(5.0,38.8)], IW)
W([(5.0,38.6),(7.8,38.6)], IW)
W([(5.0,40.2),(7.8,40.2)], IW)
W([(5.0,43.0),(7.8,43.0)], 0.0)
W([(7.8,36.64),(7.8,44.8)], IW)
W([(7.8,44.8),(7.8,46.29)], IW)
W([(7.8,44.8),(9.6,44.8)], IW)
W([(9.6,36.64),(9.6,46.29)], IW)
W([(9.6,41.45),(13.58,41.45)], IW)

labels = []
def L(s, t, ty, u=None):
    labels.append((s, t, ty, u))
L(8.55,13.42,'corridor'); L(8.55,35.30,'corridor')
# unit 0
L(2.9,6.0,'living',0); L(2.9,11.7,'bedroom',0)
L(6.4,4.2,'bathroom',0); L(6.4,6.4,'bathroom',0)
L(6.4,8.6,'dining',0); L(6.4,11.6,'kitchen',0)
L(8.7,3.6,'storeroom',0); L(8.7,8.0,'corridor',0)
L(11.5,5.0,'bedroom',0); L(11.5,9.8,'bedroom',0)
# unit 1
L(2.9,20.5,'living',1); L(2.9,15.2,'bedroom',1)
L(6.4,15.2,'kitchen',1); L(6.4,18.2,'dining',1)
L(6.4,20.4,'bathroom',1); L(6.4,22.6,'bathroom',1)
L(8.7,23.6,'storeroom',1); L(8.7,19.0,'corridor',1)
L(11.5,17.2,'bedroom',1); L(11.5,22.0,'bedroom',1)
# unit 2
L(2.9,28.5,'living',2); L(2.9,33.5,'bedroom',2)
L(6.4,33.5,'kitchen',2); L(6.4,30.6,'dining',2)
L(6.4,28.4,'bathroom',2); L(6.4,26.0,'bathroom',2)
L(8.7,25.3,'storeroom',2); L(8.7,30.0,'corridor',2)
L(11.5,26.7,'bedroom',2); L(11.5,31.5,'bedroom',2)
# unit 3
L(2.9,42.5,'living',3); L(2.9,37.1,'bedroom',3)
L(6.4,37.0,'bathroom',3); L(6.4,39.4,'bathroom',3)
L(6.4,41.6,'dining',3); L(6.4,44.4,'kitchen',3)
L(8.7,45.5,'storeroom',3); L(8.7,40.8,'corridor',3)
L(11.5,39.1,'bedroom',3); L(11.5,43.8,'bedroom',3)

doors = []
def D(s, t, wd, kind):
    doors.append((s, t, wd, kind))
D(8.6,12.09,1.0,'entrance'); D(8.6,14.75,1.0,'entrance')
D(8.6,33.97,1.0,'entrance'); D(8.6,36.64,1.0,'entrance')
D(9.24,13.42,1.2,'room'); D(9.24,35.30,1.2,'room')
# unit 0
D(2.9,10.0,0.8,'room'); D(8.7,4.4,0.8,'room')
D(7.8,5.0,0.8,'room'); D(7.8,6.4,0.8,'room')
D(7.8,8.6,0.9,'room'); D(7.8,11.4,0.8,'room')
D(9.6,6.2,0.8,'room'); D(9.6,10.8,0.8,'room')
# unit 1
D(2.9,16.9,0.8,'room'); D(7.8,15.4,0.8,'room')
D(7.8,18.2,0.9,'room'); D(7.8,20.4,0.8,'room')
D(7.8,22.3,0.8,'room'); D(8.7,22.9,0.8,'room')
D(9.6,17.2,0.8,'room'); D(9.6,22.0,0.8,'room')
# unit 2
D(2.9,32.0,0.8,'room'); D(7.8,26.5,0.8,'room')
D(7.8,28.4,0.8,'room'); D(7.8,30.6,0.9,'room')
D(7.8,33.3,0.8,'room'); D(8.7,25.9,0.8,'room')
D(9.6,26.7,0.8,'room'); D(9.6,31.5,0.8,'room')
# unit 3
D(2.9,38.8,0.8,'room'); D(7.8,37.7,0.8,'room')
D(7.8,39.4,0.8,'room'); D(7.8,41.6,0.9,'room')
D(7.8,44.2,0.8,'room'); D(8.7,44.8,0.8,'room')
D(9.6,39.1,0.8,'room'); D(9.6,43.8,0.8,'room')

# ---------- verification ----------
def band(pts, th):
    if th <= 0:
        return LineString([w(*p) for p in pts]).buffer(0.001, cap_style=2, join_style=2)
    return LineString([w(*p) for p in pts]).buffer(th/2, cap_style=2, join_style=2)

facade_band = outline.difference(outline.buffer(-FACADE, join_style=2))
wallbands = unary_union([band(p, t) for p, t in walls])
core_u = unary_union(cores)
interior = outline.buffer(-FACADE, join_style=2)
free = interior.difference(wallbands).difference(core_u)
polys = [g for g in (free.geoms if isinstance(free, MultiPolygon) else [free]) if g.area > 1e-6]
print('n components', len(polys))

unit_area = {i: 0.0 for i in range(4)}
pub = 0.0
unlabeled = []
for g in polys:
    hits = [lb for lb in labels if g.contains(Point(w(lb[0], lb[1])))]
    if len(hits) == 0:
        unlabeled.append(g)
    elif len(hits) > 1:
        print('MULTI-LABEL', hits, g.area)
    else:
        lb = hits[0]
        if lb[3] is None:
            pub += g.area
        else:
            unit_area[lb[3]] += g.area
        print('%-10s u%s area %6.2f  at st=(%.2f,%.2f)' % (lb[2], lb[3], g.area, lb[0], lb[1]))
print('unit areas:', {k: round(v,2) for k,v in unit_area.items()})
print('public corridor', round(pub,2))
print('unlabeled:', [(round(g.area,3), [round(v,2) for v in st(*g.representative_point().coords[0])]) for g in unlabeled])
print('unused total', round(sum(g.area for g in unlabeled),2))

# check labels clear of walls / facade
for lb in labels:
    p = Point(w(lb[0], lb[1]))
    if wallbands.contains(p) or facade_band.contains(p) or core_u.contains(p):
        print('LABEL IN BAND', lb)
# check doors on wall centrelines
for d in doors:
    p = Point(w(d[0], d[1]))
    ok = any(LineString([w(*q) for q in pts]).distance(p) < 0.02 for pts, th in walls if th > 0)
    if not ok:
        print('DOOR OFF WALL', d)
# check walls inside outline
for pts, th in walls:
    b = band(pts, th)
    if not outline.buffer(0.01).contains(b):
        print('WALL OUTSIDE', pts, th, b.difference(outline).area)
# check door openings fit between perpendicular walls
for d in doors:
    p = Point(w(d[0], d[1]))
    cands = [(pts, th) for pts, th in walls if th > 0 and LineString([w(*q) for q in pts]).distance(p) < 0.02]
    if not cands:
        continue
    pts, th = cands[0]
    ls = LineString([w(*q) for q in pts])
    frac = ls.project(p) / ls.length
    p0 = ls.interpolate(max(0.0, ls.project(p) - d[2]/2))
    p1 = ls.interpolate(min(ls.length, ls.project(p) + d[2]/2))
    for q in (p0, p1):
        for pts2, th2 in walls:
            if (pts2, th2) == (pts, th) or th2 <= 0:
                continue
            if band(pts2, th2).distance(q) < 0.01:
                print('DOOR TIGHT', d, 'near wall', pts2)
        if facade_band.distance(q) < 0.01:
            print('DOOR NEAR FACADE', d)
# check cores fully demised (boundary covered by walls or facade)
for i, c in enumerate(cores):
    exposed = c.boundary.difference(wallbands).difference(facade_band)
    if exposed.length > 0.05:
        print('CORE EXPOSED', i, DATA['cores'][i]['type'], round(exposed.length, 3))

out = {
    'facade': FACADE,
    'walls': [{'path': [list(w(*p)) for p in pts], 'thickness': th} for pts, th in walls],
    'labels': [{'at': list(w(lb[0], lb[1])), 'type': lb[2], **({'unit': lb[3]} if lb[3] is not None else {})} for lb in labels],
    'doors': [{'at': list(w(d[0], d[1])), 'width': d[2], 'kind': d[3]} for d in doors],
}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
