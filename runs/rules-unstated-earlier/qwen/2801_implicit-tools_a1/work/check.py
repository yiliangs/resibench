import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from geom import OUT, CORES, DATA

L = json.load(open('/home/agent/work/layout.json'))
FAC = L['facade']
interior = OUT.buffer(-FAC, join_style=2)
facade_band = OUT.difference(interior)

wall_polys = []
zero_lines = []
wall_info = []
for w in L['walls']:
    ln = LineString(w['path'])
    th = w['thickness']
    wall_info.append((ln, th))
    if th > 0:
        wall_polys.append(ln.buffer(th/2, cap_style=2, join_style=2))
    else:
        zero_lines.append(ln)

cores_xy = []
for c in DATA['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        cores_xy.append(Polygon(p['exterior'], p.get('holes', [])))
    else:
        cores_xy.append(Polygon(p))

solid = unary_union(wall_polys + cores_xy + [facade_band])
free = OUT.difference(solid)
pieces = list(free.geoms) if hasattr(free, 'geoms') else [free]
# split by zero-thickness lines
final = []
for poly in pieces:
    stack = [poly]
    for zl in zero_lines:
        nxt = []
        for pp in stack:
            if pp.intersects(zl):
                try:
                    parts = split(pp, zl)
                    nxt.extend([g for g in parts.geoms if g.area > 1e-6])
                except Exception:
                    nxt.append(pp)
            else:
                nxt.append(pp)
        stack = nxt
    final.extend(stack)

# match labels
spaces = []
for poly in final:
    lab = None
    for lb in L['labels']:
        if poly.covers(Point(lb['at'])):
            lab = lb; break
    spaces.append((poly, lab))

print('=== spaces ===')
unit_area = {}
unlabeled = []
for poly, lab in spaces:
    if lab is None:
        if poly.area > 0.05:
            unlabeled.append(poly)
        continue
    u = lab.get('unit')
    if u is not None:
        unit_area[u] = unit_area.get(u, 0) + poly.area
print('unlabeled pieces >0.05:', len(unlabeled))
for p in unlabeled:
    print('  area %.3f bounds %s' % (p.area, tuple(round(v,2) for v in p.bounds)))
for u in sorted(unit_area):
    tgt = DATA['programme'][u]['net_area']
    print('unit %d net %.2f target %d  diff %+.2f (%+.1f%%)' % (u, unit_area[u], tgt, unit_area[u]-tgt, 100*(unit_area[u]-tgt)/tgt))

# room counts
from collections import defaultdict
cnt = defaultdict(lambda: defaultdict(int))
for poly, lab in spaces:
    if lab and lab.get('unit') is not None:
        cnt[lab['unit']][lab['type']] += 1
for u in sorted(cnt):
    c = cnt[u]
    rooms = c['living'] + c['bedroom'] + 0.5*c['kitchen']
    print('unit', u, dict(c), 'room-count', rooms)

# label validity: each label in exactly one space, type sanity
print('=== labels ===')
for lb in L['labels']:
    n = sum(1 for poly, _ in spaces if poly.covers(Point(lb['at'])))
    if n != 1:
        print('  BAD label', lb, 'in', n, 'spaces')

# doors
print('=== doors ===')
def space_at(q):
    for poly, lab in spaces:
        if poly.covers(q):
            return (poly, lab)
    return None
def core_at(q):
    for c in cores_xy:
        if c.covers(q):
            return True
    return False
for d in L['doors']:
    p = Point(d['at'])
    on = [(ln, th) for ln, th in wall_info if ln.distance(p) < 0.06]
    if not on:
        print('  DOOR not on wall', d); continue
    best = None
    for ln, th in on:
        cs = list(ln.coords)
        dx, dy = cs[1][0]-cs[0][0], cs[1][1]-cs[0][1]
        for i in range(len(cs)-1):
            seg = LineString([cs[i], cs[i+1]])
            if seg.distance(p) < 0.06:
                dx, dy = cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]; break
        lnlen = math.hypot(dx, dy); nx, ny = -dy/lnlen, dx/lnlen
        for off in (th/2+0.12, th/2+0.25, th/2+0.4):
            qA = Point(p.x+nx*off, p.y+ny*off); qB = Point(p.x-nx*off, p.y-ny*off)
            sA = space_at(qA); sB = space_at(qB)
            cA = core_at(qA); cB = core_at(qB)
            la = sA[1] if sA else None; lb2 = sB[1] if sB else None
            ua = la.get('unit') if la else ('core' if cA else '??')
            ub = lb2.get('unit') if lb2 else ('core' if cB else '??')
            ta = la['type'] if la else ('core' if cA else '??')
            tb = lb2['type'] if lb2 else ('core' if cB else '??')
            ok = (sA is not None or cA) and (sB is not None or cB)
            if ok:
                if d['kind'] == 'entrance':
                    ok = ((ua is None) != (ub is None)) and 'core' not in (ua,ub)
                else:
                    ok = (ua == ub) or ('core' in (ua,ub))
            if ok:
                best = (ta, ua, tb, ub); break
        if best: break
    if best:
        ta, ua, tb, ub = best
        print('  %s w%.2f (%s u%s) <-> (%s u%s)' % (d['kind'], d['width'], ta, ua, tb, ub))
    else:
        print('  <<< CHECK', d)

# reachability: graph of spaces via doors + open-plan zero walls
print('=== reachability ===')
idx_of = {}
for i, (poly, lab) in enumerate(spaces):
    idx_of[id(poly)] = i
def space_idx(q):
    for i, (poly, lab) in enumerate(spaces):
        if poly.covers(q):
            return i
    return None
adj = {i: set() for i in range(len(spaces))}
# open plan zero-thickness walls
for zl in zero_lines:
    cs = list(zl.coords)
    dx, dy = cs[-1][0]-cs[0][0], cs[-1][1]-cs[0][1]
    l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
    mid = zl.interpolate(0.5, normalized=True)
    a = space_idx(Point(mid.x+nx*0.05, mid.y+ny*0.05))
    b = space_idx(Point(mid.x-nx*0.05, mid.y-ny*0.05))
    if a is not None and b is not None:
        adj[a].add(b); adj[b].add(a)
for d in L['doors']:
    p = Point(d['at'])
    on = [(ln, th) for ln, th in wall_info if ln.distance(p) < 0.06]
    done = False
    for ln, th in on:
        cs = list(ln.coords)
        dx, dy = cs[1][0]-cs[0][0], cs[1][1]-cs[0][1]
        for i in range(len(cs)-1):
            if LineString([cs[i], cs[i+1]]).distance(p) < 0.06:
                dx, dy = cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]; break
        l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
        for off in (th/2+0.12, th/2+0.25, th/2+0.4):
            a = space_idx(Point(p.x+nx*off, p.y+ny*off))
            b = space_idx(Point(p.x-nx*off, p.y-ny*off))
            if a is not None and b is not None:
                adj[a].add(b); adj[b].add(a); done = True; break
        if done: break
starts = [i for i, (poly, lab) in enumerate(spaces) if lab and lab.get('unit') is None]
seen = set(starts); stack = list(starts)
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y); stack.append(y)
bad = []
for i, (poly, lab) in enumerate(spaces):
    if lab and lab.get('unit') is not None and i not in seen:
        bad.append(lab)
print('unreachable rooms:', bad if bad else 'none')

# walls outside outline?
print('=== wall containment ===')
for w in L['walls']:
    if w['thickness'] > 0:
        b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
        if not OUT.buffer(0.01).covers(b):
            print('  wall outside outline:', w['path'])
# core overlap by rooms
print('=== core clearance ===')
for poly, lab in spaces:
    if lab is None: continue
    for c in cores_xy:
        if poly.intersection(c).area > 0.01:
            print('  room overlaps core', lab)
print('total net', round(sum(unit_area.values()), 2))
