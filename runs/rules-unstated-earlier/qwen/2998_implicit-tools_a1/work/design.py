import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box
from shapely.ops import polygonize, unary_union, split
from shapely import affinity

INPUT = {"floor_id": 2998, "units": 2, "outline": [[3.48, 0.0], [0.0, 7.78], [0.26, 7.87], [2.84, 8.82], [2.68, 9.19], [2.73, 9.22], [2.73, 9.24], [5.38, 10.15], [6.44, 10.51], [7.99, 11.04], [13.57, 12.95], [14.16, 13.15], [15.44, 13.59], [15.45, 13.6], [15.46, 13.6], [16.89, 14.09], [17.51, 14.3], [18.46, 14.81], [26.52, 19.12], [28.06, 19.94], [28.19, 20.01], [28.2, 20.01], [28.36, 20.1], [30.1, 21.03], [31.3, 21.67], [31.32, 21.64], [31.35, 21.66], [31.5, 21.32], [33.03, 22.12], [33.27, 22.25], [36.53, 14.97], [36.76, 14.45], [36.71, 14.43], [35.0, 13.5], [35.17, 13.12], [35.15, 13.11], [21.44, 5.79], [21.34, 5.74], [21.34, 5.73], [21.06, 5.63], [19.08, 4.96], [18.98, 4.92], [18.88, 4.89], [17.84, 4.53], [17.5, 4.42], [14.7, 3.46], [6.53, 0.66], [6.5, 0.64], [6.32, 1.04]], "plate_area": 336.24, "cores": [{"type": "shaft", "polygon": [[6.37, 10.03], [6.66, 10.13], [6.85, 9.69], [6.53, 9.57]]}, {"type": "shaft", "polygon": [[17.85, 13.52], [17.68, 13.9], [17.84, 13.99], [18.02, 13.6], [17.94, 13.56]]}, {"type": "shaft", "polygon": [[27.77, 19.29], [27.98, 18.88], [27.68, 18.72], [27.49, 19.14]]}, {"type": "shaft", "polygon": [[17.24, 7.36], [18.24, 5.12], [18.18, 5.1], [17.19, 7.33]]}, {"type": "shaft", "polygon": [[14.6, 12.85], [14.78, 12.91], [14.95, 12.52], [14.78, 12.44]]}, {"type": "shaft", "polygon": [[21.16, 6.12], [20.04, 8.61], [20.12, 8.65], [21.24, 6.16], [21.21, 6.14]]}, {"type": "staircase", "polygon": [[20.93, 6.05], [18.47, 5.21], [15.01, 12.99], [17.45, 13.83]]}, {"type": "shaft", "polygon": [[22.92, 14.6], [22.95, 14.53], [20.52, 13.45], [20.49, 13.52]]}, {"type": "shaft", "polygon": [[11.66, 9.71], [13.16, 10.38], [13.18, 10.32], [11.68, 9.66]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 96}, {"unit_index": 1, "rooms": 4.5, "net_area": 120}]}

P = Polygon(INPUT["outline"])
FACADE = 0.3
inner = P.buffer(-FACADE)
centre = P.buffer(-FACADE/2)

def norm(v):
    l = math.hypot(*v); return (v[0]/l, v[1]/l)

uw = norm((14.7-6.53, 3.46-0.66)); nw = (-uw[1], uw[0]); Ow = (6.53, 0.66)
ue = norm((35.15-21.44, 13.11-5.79)); ne = (-ue[1], ue[0]); Oe = (21.44, 5.79)

def gw(s, t): return (Ow[0]+s*uw[0]+t*nw[0], Ow[1]+s*uw[1]+t*nw[1])
def ge(s, t): return (Oe[0]+s*ue[0]+t*ne[0], Oe[1]+s*ue[1]+t*ne[1])

stair = Polygon(INPUT["cores"][6]["polygon"])
shafts = [Polygon(c["polygon"]) for i, c in enumerate(INPUT["cores"]) if i != 6]

def clip_line(p0, p1, poly):
    line = LineString([p0, p1])
    inter = line.intersection(poly)
    if inter.is_empty: return None
    if inter.geom_type == 'LineString':
        c = list(inter.coords); return [c[0], c[-1]]
    if inter.geom_type == 'MultiLineString':
        g = max(inter.geoms, key=lambda g: g.length)
        c = list(g.coords); return [c[0], c[-1]]
    return None

clip_poly = centre.difference(unary_union([stair.buffer(0.11)] + [s.buffer(0.11) for s in shafts]))

walls = []
doors = []
labels = []
zero_lines = []

def seg_w(s0, t0, s1, t1, th):
    c = clip_line(gw(s0, t0), gw(s1, t1), clip_poly)
    if c is None:
        print("CLIP FAIL W", s0, t0, s1, t1); return None
    if th == 0: zero_lines.append(c)
    else: walls.append((c, th))
    return c

def seg_e(s0, t0, s1, t1, th):
    c = clip_line(ge(s0, t0), ge(s1, t1), clip_poly)
    if c is None:
        print("CLIP FAIL E", s0, t0, s1, t1); return None
    if th == 0: zero_lines.append(c)
    else: walls.append((c, th))
    return c

def snap(pt, path):
    ls = LineString(path)
    p = ls.interpolate(ls.project(Point(pt)))
    return (p.x, p.y)

def door_w(s, t, width, kind, path):
    doors.append((snap(gw(s, t), path), width, kind))
def door_e(s, t, width, kind, path):
    doors.append((snap(ge(s, t), path), width, kind))

# ---------------- parameters ----------------
LOG_W = 2.25
LOG_E = 2.25
SP_W = 1.15
TOPY_W = 6.0
SPW_S = TOPY_W - SP_W          # 4.85
TOPY_E = 6.1
MID_E = 4.9

# ---------------- staircase ring wall ----------------
ring = stair.buffer(0.11, join_style=2)
ring_path = list(ring.exterior.coords)
walls.append((ring_path, 0.2))
doors.append((snap(gw(12.6, 4.0), ring_path), 1.0, "entrance"))
doors.append((snap(ge(-0.2, 4.2), ring_path), 1.0, "entrance"))

# ---------------- shaft walls (rings, inner face on shaft boundary) ----------------
def shaft_wall(poly):
    rr = poly.buffer(0.08, join_style=2)
    walls.append((list(rr.exterior.coords), 0.14))

for sh in shafts:
    shaft_wall(sh)

# ---------------- WEST WING (unit 0) ----------------
w_logw = seg_w(-4, LOG_W, 13.5, LOG_W, 0.15)
w_spw  = seg_w(4.0, SPW_S, 9.9, SPW_S, 0.12)
w_42   = seg_w(4.0, SPW_S, 4.0, 10.0, 0.12)
w_62   = seg_w(0.3, TOPY_W, 13.0, TOPY_W, 0.12)
seg_w(-3.5, TOPY_W, 0.4, TOPY_W, 0.0)     # kitchen open to living
seg_w(0.3, TOPY_W, 0.3, 10.0, 0.12)
seg_w(7.65, TOPY_W, 7.65, 10.0, 0.2)
seg_w(10.5, TOPY_W, 10.5, 10.0, 0.12)
seg_w(7.2, LOG_W, 7.2, SPW_S, 0.12)
w_99   = seg_w(9.9, LOG_W, 9.9, SPW_S, 0.12)

door_w(1.0, LOG_W, 0.9, "room", w_logw)
door_w(4.0, 5.45, 0.85, "room", w_42)
door_w(2.15, TOPY_W, 0.85, "room", w_62)
door_w(5.9, TOPY_W, 0.85, "room", w_62)
door_w(9.3, TOPY_W, 0.85, "room", w_62)
door_w(11.5, TOPY_W, 0.85, "room", w_62)
door_w(9.9, 3.5, 0.85, "room", w_99)

labels += [(gw(1.2, 4.0), "living", 0),
           (gw(-1.2, 7.6), "kitchen", 0),
           (gw(2.15, 7.7), "bedroom", 0),
           (gw(5.8, 7.9), "bedroom", 0),
           (gw(9.3, 8.0), "bathroom", 0),
           (gw(11.4, 7.3), "bathroom", 0),
           (gw(8.5, 3.4), "storeroom", 0),
           (gw(11.2, 3.9), "corridor", 0),
           (gw(3.0, 1.2), "balcony", 0)]

# ---------------- EAST WING (unit 1) ----------------
w_loge = seg_e(6.0, LOG_E, 18.5, LOG_E, 0.15)
seg_e(6.0, 0.0, 6.0, LOG_E, 0.15)
w_28a  = seg_e(2.66, 0.0, 2.72, MID_E, 0.12)
seg_e(2.66, TOPY_E, 2.72, 10.0, 0.12)
w_61a  = seg_e(-1.0, TOPY_E, 2.72, TOPY_E, 0.12)
w_61b  = seg_e(2.66, TOPY_E, 18.5, TOPY_E, 0.12)
w_49   = seg_e(2.66, MID_E, 18.5, MID_E, 0.12)
seg_e(12.9, LOG_E, 12.9, MID_E, 0.12)
w_bathE = seg_e(6.15, TOPY_E, 6.15, 10.0, 0.12)
seg_e(9.8, TOPY_E, 9.8, 10.0, 0.12)
seg_e(13.7, TOPY_E, 13.7, 10.0, 0.12)
seg_e(15.75, TOPY_E, 15.75, 10.0, 0.12)

door_e(7.0, LOG_E, 0.9, "room", w_loge)
door_e(2.66, 3.3, 0.9, "room", w_28a)
door_e(1.4, TOPY_E, 0.85, "room", w_61a)
door_e(4.5, TOPY_E, 0.85, "room", w_61b)
door_e(8.0, TOPY_E, 0.85, "room", w_61b)
door_e(11.7, TOPY_E, 0.85, "room", w_61b)
door_e(14.7, TOPY_E, 0.85, "room", w_61b)
door_e(16.8, TOPY_E, 0.85, "room", w_61b)
door_e(14.7, MID_E, 0.85, "room", w_49)

labels += [(ge(1.4, 3.6), "corridor", 1),
           (ge(1.4, 7.6), "kitchen", 1),
           (ge(7.5, 3.3), "living", 1),
           (ge(15.0, 3.4), "bedroom", 1),
           (ge(4.6, 8.1), "bathroom", 1),
           (ge(8.0, 7.6), "bedroom", 1),
           (ge(11.7, 7.4), "bedroom", 1),
           (ge(14.7, 7.6), "bathroom", 1),
           (ge(16.8, 7.6), "storeroom", 1),
           (ge(11.0, 1.1), "balcony", 1)]

# ---------------- build faces & measure ----------------
def wall_band(path, th):
    closed = path[0] == path[-1]
    return LineString(path).buffer(th/2, cap_style=1, join_style=1)

def build():
    bands = [wall_band(p, th) for p, th in walls]
    solids = unary_union(bands + [stair] + shafts)
    free = inner.difference(solids)
    parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
    faces = []
    for part in parts:
        if part.area < 0.05: continue
        zl = [LineString(z).intersection(part) for z in zero_lines]
        zl = [g for g in zl if not g.is_empty and g.length > 0.01]
        if zl:
            cur = [part]
            for g in zl:
                a, b = g.coords[0], g.coords[-1]
                dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy)
                ext = LineString([(a[0]-dx/L*2, a[1]-dy/L*2), (b[0]+dx/L*2, b[1]+dy/L*2)])
                nxt = []
                for pc in cur:
                    r = split(pc, ext)
                    nxt += list(r.geoms) if r.geom_type == 'GeometryCollection' else [r]
                cur = nxt
            faces += [g for g in cur if g.area > 0.05]
        else:
            faces.append(part)
    return faces, solids

faces, solids = build()
print("n faces:", len(faces))
# core clearance: no wall band may overlap a core
for pi, (path, th) in enumerate(walls):
    b = wall_band(path, th)
    for ci, core in enumerate([stair] + shafts):
        ov = b.intersection(core).area
        if ov > 1e-6:
            print("WALL OVERLAPS CORE", pi, ci, round(ov, 4))
face_of = {}
for i, (pt, typ, unit) in enumerate(labels):
    hit = [j for j, f in enumerate(faces) if f.contains(Point(pt))]
    if len(hit) != 1:
        print("LABEL PROBLEM", typ, unit, pt, len(hit))
    else:
        face_of[i] = hit[0]
net = {0: 0.0, 1: 0.0}
for i, (pt, typ, unit) in enumerate(labels):
    a = faces[face_of[i]].area if i in face_of else 0
    print(f"unit {unit} {typ:10s} {a:7.2f}")
    if typ != 'balcony': net[unit] += a
print("NET unit0:", round(net[0], 2), "target 96")
print("NET unit1:", round(net[1], 2), "target 120")
labelled = set(face_of.values())
for j, f in enumerate(faces):
    if j not in labelled:
        print("unlabelled face:", round(f.area, 2), f.representative_point().coords[0])

# ---------------- connectivity ----------------
adj = {j: set() for j in range(len(faces))}
# open (zero-thickness) adjacency: shared boundary length
for j in range(len(faces)):
    for k in range(j+1, len(faces)):
        sh = faces[j].boundary.intersection(faces[k].boundary)
        if sh.length > 0.15:
            adj[j].add(k); adj[k].add(j)
# door adjacency
def wall_at(pt):
    best = None
    for p, th in walls:
        ls = LineString(p)
        if ls.distance(Point(pt)) < 0.02:
            best = (p, th); break
    return best
for (pt, w, kind) in doors:
    wp = wall_at(pt)
    if wp is None:
        print("DOOR NOT ON WALL", pt); continue
    path, th = wp
    ls = LineString(path)
    d = ls.project(Point(pt))
    p0 = ls.interpolate(max(0, d-0.05)); p1 = ls.interpolate(min(ls.length, d+0.05))
    tang = norm((p1.x-p0.x, p1.y-p0.y))
    n = (-tang[1], tang[0])
    off = th/2 + 0.06
    pa = (pt[0]+n[0]*off, pt[1]+n[1]*off)
    pb = (pt[0]-n[0]*off, pt[1]-n[1]*off)
    fa = [j for j, f in enumerate(faces) if f.contains(Point(pa))]
    fb = [j for j, f in enumerate(faces) if f.contains(Point(pb))]
    sa = stair.contains(Point(pa)) or any(s.contains(Point(pa)) for s in shafts)
    sb = stair.contains(Point(pb)) or any(s.contains(Point(pb)) for s in shafts)
    if fa and fb:
        adj[fa[0]].add(fb[0]); adj[fb[0]].add(fa[0])
    elif (fa and sb) or (fb and sa):
        pass  # entrance to core
    else:
        print("DOOR CONNECTS NOTHING", kind, pt, fa, fb, sa, sb)
    if kind == "entrance":
        if not ((fa and sb) or (fb and sa)):
            print("ENTRANCE DOES NOT REACH STAIR", pt)

# BFS from stair through entrance doors
start = set()
for (pt, w, kind) in doors:
    if kind != "entrance": continue
    wp = wall_at(pt); path, th = wp
    ls = LineString(path); d = ls.project(Point(pt))
    p0 = ls.interpolate(max(0, d-0.05)); p1 = ls.interpolate(min(ls.length, d+0.05))
    tang = norm((p1.x-p0.x, p1.y-p0.y)); n = (-tang[1], tang[0])
    off = th/2 + 0.06
    for sg in (1, -1):
        q = Point(pt[0]+sg*n[0]*off, pt[1]+sg*n[1]*off)
        for j, f in enumerate(faces):
            if f.contains(q): start.add(j)
seen = set(start); stack = list(start)
while stack:
    j = stack.pop()
    for k in adj[j]:
        if k not in seen: seen.add(k); stack.append(k)
for i, (pt, typ, unit) in enumerate(labels):
    if i in face_of and face_of[i] not in seen:
        print("UNREACHABLE", typ, unit)
print("connectivity check done")
