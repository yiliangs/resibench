import json, math
import design as d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split

R = lambda v: round(v + 0.0, 2)
def rp(p): return [R(p[0]), R(p[1])]

# round walls, drop duplicate consecutive points
rwalls = []
for path, th in d.walls:
    q = [rp(c) for c in path]
    out = [q[0]]
    for c in q[1:]:
        if c != out[-1]: out.append(c)
    if len(out) >= 2:
        rwalls.append({"path": out, "thickness": th})
for z in d.zero_lines:
    q = [rp(c) for c in z]
    rwalls.append({"path": [q[0], q[-1]], "thickness": 0})

# snap doors to rounded walls, then round
def nearest_wall(pt):
    best, bd = None, 1e9
    for w in rwalls:
        ls = LineString(w["path"])
        dd = ls.distance(Point(pt))
        if dd < bd: bd, best = dd, w
    return best, bd

rdoors = []
for pt, width, kind in d.doors:
    w, dd = nearest_wall(pt)
    ls = LineString(w["path"])
    p = ls.interpolate(ls.project(Point(pt)))
    rdoors.append({"at": rp((p.x, p.y)), "width": width, "kind": kind})

rlabels = [{"at": rp(pt), "type": typ, **({"unit": u} if u is not None else {})} for pt, typ, u in d.labels]

out = {"facade": d.FACADE, "walls": rwalls, "labels": rlabels, "doors": rdoors}

# ---------------- re-verify rounded output ----------------
P = d.P; inner = d.inner
walls = [(w["path"], w["thickness"]) for w in rwalls]
zero = [p for p, th in walls if th == 0]
bands = [LineString(p).buffer(th/2, cap_style=1, join_style=1) for p, th in walls if th > 0]
solids = unary_union(bands + [d.stair] + d.shafts)
free = inner.difference(solids)
parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
faces = []
for part in parts:
    if part.area < 0.05: continue
    zl = [LineString(z).intersection(part) for z in zero]
    zl = [g for g in zl if not g.is_empty and g.length > 0.01]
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

ok = True
face_of = {}
net = {0: 0.0, 1: 0.0}
for i, lb in enumerate(rlabels):
    pt = Point(lb["at"])
    hit = [j for j, f in enumerate(faces) if f.contains(pt)]
    if len(hit) != 1:
        print("LABEL PROBLEM", lb, len(hit)); ok = False; continue
    face_of[i] = hit[0]
    a = faces[hit[0]].area
    if lb["type"] != "balcony": net[lb["unit"]] += a
print("net0", round(net[0], 2), "net1", round(net[1], 2))
labelled = set(face_of.values())
for j, f in enumerate(faces):
    if j not in labelled:
        print("unlabelled face", round(f.area, 3), f.representative_point().coords[0])

# core clearance
for pi, (path, th) in enumerate(walls):
    if th == 0: continue
    b = LineString(path).buffer(th/2, cap_style=1, join_style=1)
    for ci, core in enumerate([d.stair] + d.shafts):
        if b.intersection(core).area > 1e-6:
            print("WALL OVERLAPS CORE", pi, ci); ok = False

# doors on walls + fit + connectivity
adj = {j: set() for j in range(len(faces))}
for j in range(len(faces)):
    for k in range(j+1, len(faces)):
        if faces[j].boundary.intersection(faces[k].boundary).length > 0.15:
            adj[j].add(k); adj[k].add(j)

def wall_info(pt):
    best, bd = None, 1e9
    for p, th in walls:
        if th == 0: continue
        ls = LineString(p); dd = ls.distance(Point(pt))
        if dd < bd: bd, best = dd, (p, th, ls)
    return best, bd

start = set()
for dr in rdoors:
    pt = dr["at"]; w = dr["width"]
    (path, th, ls), dd = wall_info(pt)
    if dd > 0.012:
        print("DOOR OFF WALL", dr, dd); ok = False
    proj = ls.project(Point(pt))
    if proj - w/2 < -0.01 or proj + w/2 > ls.length + 0.01:
        print("DOOR OVERFLOWS WALL", dr, proj, ls.length); ok = False
    p0 = ls.interpolate(max(0, proj-0.05)); p1 = ls.interpolate(min(ls.length, proj+0.05))
    tx, ty = p1.x-p0.x, p1.y-p0.y; L = math.hypot(tx, ty); tx, ty = tx/L, ty/L
    nx, ny = -ty, tx
    off = th/2 + 0.06
    pa = Point(pt[0]+nx*off, pt[1]+ny*off); pb = Point(pt[0]-nx*off, pt[1]-ny*off)
    fa = [j for j, f in enumerate(faces) if f.contains(pa)]
    fb = [j for j, f in enumerate(faces) if f.contains(pb)]
    sa = d.stair.contains(pa) or any(s.contains(pa) for s in d.shafts)
    sb = d.stair.contains(pb) or any(s.contains(pb) for s in d.shafts)
    if fa and fb:
        adj[fa[0]].add(fb[0]); adj[fb[0]].add(fa[0])
    elif dr["kind"] == "entrance" and ((fa and sb) or (fb and sa)):
        start.add(fa[0] if fa else fb[0])
    else:
        print("DOOR CONNECTS NOTHING", dr, fa, fb, sa, sb); ok = False

seen = set(start); stack = list(start)
while stack:
    j = stack.pop()
    for k in adj[j]:
        if k not in seen: seen.add(k); stack.append(k)
for i, lb in enumerate(rlabels):
    if i in face_of and face_of[i] not in seen:
        print("UNREACHABLE", lb); ok = False

# room counts
from collections import Counter
c0 = Counter(lb["type"] for lb in rlabels if lb.get("unit") == 0)
c1 = Counter(lb["type"] for lb in rlabels if lb.get("unit") == 1)
print("unit0 types", dict(c0), "-> rooms", c0["living"] + c0["bedroom"] + 0.5 * c0["kitchen"])
print("unit1 types", dict(c1), "-> rooms", c1["living"] + c1["bedroom"] + 0.5 * c1["kitchen"])

print("ALL OK" if ok else "PROBLEMS FOUND")
if ok:
    with open("layout.json", "w") as f:
        json.dump(out, f, separators=(",", ":"))
    print("layout.json written,", len(rwalls), "walls,", len(rlabels), "labels,", len(rdoors), "doors")
