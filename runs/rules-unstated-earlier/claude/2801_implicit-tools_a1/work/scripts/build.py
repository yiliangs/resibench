import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

d = json.load(open('/home/agent/work/input.json'))
TH = math.atan2(6.95, 43.22)
c, s = math.cos(TH), math.sin(TH)
def to_loc(p): return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)
def to_glob(p): return (p[0]*c + p[1]*s, -p[0]*s + p[1]*c)

OUT = Polygon([to_loc(p) for p in d['outline']])
CORES = [Polygon([to_loc(p) for p in k['polygon']]) for k in d['cores']]
FAC = 0.5

def ext(p, dirn):
    """extend from interior point p along dirn until outline, back off 0.05"""
    x, y = p
    far = (x + dirn[0]*30, y + dirn[1]*30)
    ln = LineString([p, far])
    inter = ln.intersection(OUT.exterior)
    pts = [inter] if inter.geom_type == 'Point' else list(getattr(inter, 'geoms', []))
    best = min(pts, key=lambda q: Point(p).distance(q))
    return (best.x - dirn[0]*0.05, best.y - dirn[1]*0.05)

walls = []   # (path, t)
labels = []  # (pt, type, unit)
doors = []   # (pt, width, kind)

def W(path, t): walls.append(([tuple(map(float, q)) for q in path], t))

# ---- unit A template in unit-0 coords; 'W','E' mark endpoints to extend; y=None far
CS = [13.335, 35.185]
T_HALL = 0.25; T_P = 0.15; T_L = 0.25
# template walls: list of (p0, p1, t); p as (x,y) with x in {'W','E'} or y == 'F'
TPL = [
    ((5.0, 6.0), (5.0, 13.335), T_L),            # living/B1 vs middle zone
    ((5.0, 'F'), (5.0, 6.0), 0.0),               # living | kitchen open
    (('W', 9.3), (5.0, 9.3), T_L),               # living / B1
    ((5.0, 6.0), (7.65, 6.0), T_L),              # kitchen / store
    ((7.65, 6.0), (9.35, 6.0), 0.0),             # kitchen | hall open
    ((5.0, 7.5), (7.65, 7.5), T_P),              # store / bath2
    ((5.0, 9.15), (7.65, 9.15), T_P),            # bath2 / branch
    ((5.0, 10.5), (7.65, 10.5), T_P),            # branch / bath1
    ((7.65, 6.0), (7.65, 9.15), T_HALL),         # hall west (lower)
    ((7.65, 10.5), (7.65, 11.93), T_HALL),       # hall west (upper)
    ((9.35, 'F'), (9.35, 11.93), T_HALL),        # hall east / bedrooms
    ((9.35, 7.35), ('E', 7.35), T_P),            # B2 / B3
]
TDOORS = [
    ((7.65, 11.15), 0.8), ((5.0, 9.86), 0.8), ((7.65, 8.3), 0.8), ((7.65, 6.75), 0.8),
    ((9.35, 6.6), 0.8), ((9.35, 9.0), 0.8),
]
TLABELS = [
    ((2.8, 5.0), 'living'), ((7.2, 4.3), 'kitchen'), ((6.3, 6.75), 'storeroom'),
    ((6.3, 8.3), 'bathroom'), ((8.5, 9.0), 'corridor'), ((6.3, 11.8), 'bathroom'),
    ((2.9, 11.3), 'bedroom'), ((11.4, 4.9), 'bedroom'), ((11.4, 9.6), 'bedroom'),
]
UNITS = [  # (mirror, shift, far)
    (False, 0.0, 'fac'), (True, 0.0, 'party'), (False, 21.85, 'party'), (True, 21.85, 'fac')]
def ty(u, y):
    mir, sh, _ = UNITS[u]
    return (26.67 - y if mir else y) + sh
for u, (mir, sh, far) in enumerate(UNITS):
    sgn = 1 if mir else -1   # direction from stair to far side
    def P(p):
        x, y = p
        if y == 'F':
            yy = None
        else:
            yy = ty(u, y)
        return x, yy
    for p0, p1, t in TPL:
        pts = []
        for p in (p0, p1):
            x, yy = P(p)
            pts.append([x, yy])
        # resolve
        for i, (x, yy) in enumerate(pts):
            other = pts[1-i]
            if yy is None:
                if far == 'party':
                    pts[i][1] = 24.27
                else:
                    pts[i] = list(ext((x, other[1]), (0, sgn)))
            elif x == 'W':
                pts[i] = list(ext((other[0], yy), (-1, 0)))
            elif x == 'E':
                pts[i] = list(ext((other[0], yy), (1, 0)))
        W(pts, t)
    for p, w in TDOORS:
        doors.append(((p[0], ty(u, p[1])), w, 'room'))
    for p, typ in TLABELS:
        labels.append(((p[0], ty(u, p[1])), typ, u))

# ---- stair landings / demising
for k, cy in enumerate(CS):
    ys, yn = cy - 1.405 + 0.02, cy + 1.405 - 0.02
    W([(7.65, ys), ext((7.65, ys), (1, 0))], 0.3)
    W([(7.65, yn), ext((7.65, yn), (1, 0))], 0.3)
    W([(7.65, ys - 0.15), (7.65, yn + 0.15)], 0.3)
    W([ext((7.65, cy), (-1, 0)), (7.65, cy)], 0.3)
    labels.append(((8.55, cy), 'corridor', None))
    doors.append(((8.55, ys), 1.0, 'entrance'))
    doors.append(((8.55, yn), 1.0, 'entrance'))
# party wall
W([ext((7, 24.27), (-1, 0)), ext((7, 24.27), (1, 0))], 0.3)
# shaft covers (from core bboxes)
for cp, k in zip(CORES, d['cores']):
    if k['type'] != 'shaft': continue
    x0, y0, x1, y1 = cp.bounds
    cy = (y0 + y1) / 2; t = (y1 - y0) + 0.2
    if abs(cy - 24.27) < 0.5:
        continue
    W([(x0 - 0.1, cy), (x1 + 0.1, cy)], t)
# cover both party shafts together
sh = [cp for cp, k in zip(CORES, d['cores']) if k['type']=='shaft' and abs(cp.centroid.y-24.27)<0.5]
bx = unary_union(sh).bounds
W([(bx[0]-0.1, (bx[1]+bx[3])/2), (bx[2]+0.1, (bx[1]+bx[3])/2)], bx[3]-bx[1]+0.2)

json.dump({'walls': walls, 'labels': labels, 'doors': doors}, open('/home/agent/work/local.json', 'w'))
print(len(walls), len(labels), len(doors))
