import numpy as np
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
import build as B

res, unlab, net, cov = B.evaluate(False)
WALLS, LABELS, DOORS = B.WALLS, B.LABELS, B.DOORS
bands = unary_union([B.wall_poly(p, t) for p, t in WALLS if t > 0])
core_u = unary_union(B.CORE)
faces = [(typ, u, f) for typ, u, a, f in res]

def face_at(pt):
    p = Point(pt)
    for typ, u, f in faces:
        if f.contains(p):
            return (typ, u)
    return None

print('--- doors ---')
for pt, w, kind in DOORS:
    # find wall containing point
    on = [(i, t) for i, (p, t) in enumerate(WALLS) if t > 0 and B.wall_poly(p, t).distance(Point(pt)) < 1e-6]
    if not on:
        print('DOOR NOT ON WALL', pt); continue
    i, t = on[0]
    path = WALLS[i][0]
    # direction of wall at the door: find nearest segment
    best = None
    for a, b in zip(path[:-1], path[1:]):
        seg = LineString([a, b])
        d = seg.distance(Point(pt))
        if best is None or d < best[0]:
            best = (d, a, b)
    _, a, b = best
    v = np.array(b) - np.array(a); v = v / np.linalg.norm(v)
    n = np.array([-v[1], v[0]])
    off = t/2 + 0.06
    s1 = face_at(np.array(pt) + n*off)
    s2 = face_at(np.array(pt) - n*off)
    # also check along-wall ends of opening stay in same wall
    e1 = np.array(pt) + v*(w/2); e2 = np.array(pt) - v*(w/2)
    ok_end = all(B.wall_poly(path, t).distance(Point(e)) < 1e-6 for e in (e1, e2))
    print(f'{str(pt):18} w={w} {kind:8} wall#{i} t={t} ends_ok={ok_end} sides={s1} | {s2}')

print('--- adjacency (faces sharing a boundary not covered by wall/core) ---')
allf = faces + [(None, None, f) for f in unlab]
prob = []
for i in range(len(allf)):
    for j in range(i+1, len(allf)):
        t1, u1, f1 = allf[i]; t2, u2, f2 = allf[j]
        shared = f1.boundary.intersection(f2.boundary)
        if shared.is_empty or shared.length < 0.05:
            continue
        # is the shared boundary covered by walls or cores?
        uncovered = shared.difference(bands.buffer(1e-6)).difference(core_u.buffer(1e-6))
        if uncovered.length > 0.05:
            # zero-thickness wall allowed only within same unit
            zero_ok = False
            for p, t in WALLS:
                if t == 0 and LineString(p).distance(uncovered) < 1e-6 and uncovered.length > 0:
                    if uncovered.difference(LineString(p).buffer(1e-6)).length < 0.05:
                        zero_ok = (u1 == u2 and u1 is not None)
            if not zero_ok:
                prob.append((t1, u1, t2, u2, round(uncovered.length, 3)))
for p in prob:
    print('  UNWALLED ADJACENCY', p)
if not prob:
    print('  none')

print('--- unit faces touching cores without wall ---')
for typ, u, f in faces:
    if u is None:
        continue
    sh = f.boundary.intersection(core_u.boundary)
    if sh.length > 0.05:
        unc = sh.difference(bands.buffer(1e-6))
        if unc.length > 0.05:
            print('  CORE TOUCH', typ, u, round(unc.length, 3))

print('--- room counts ---')
for u in range(4):
    types = [t for t, uu, f in faces if uu == u]
    rooms = sum(1 for t in types if t in ('living', 'bedroom')) + 0.5*sum(1 for t in types if t == 'kitchen')
    print(u, types, 'rooms=', rooms, 'net=', round(net[u], 2))
