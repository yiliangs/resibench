import build as b, rooms as r, emit as e
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import math
regs = b.regions(b.P); walls = r.all_walls(regs)
inner = b.ROUT.buffer(-b.P['F'])
cuts = [LineString(c).buffer(t/2, cap_style=2, join_style=2) for c, t, tag in walls if t > 0]
cores = unary_union([g for t, g in b.CORES])
free = inner.difference(unary_union(cuts)).difference(cores)
parts = [p for p in (free.geoms if hasattr(free, 'geoms') else [free]) if p.area > 0.2]
def fid(pt):
    for i, f in enumerate(parts):
        if f.contains(pt): return i
    return None
adj = {i: set() for i in range(len(parts))}
for x, y, w, k, u in e.DOORS:
    pt = Point(x, y); best = None
    for c, t, tag in walls:
        ls = LineString(c); d = ls.distance(pt)
        if d < 0.06 and (best is None or d < best[0]): best = (d, ls, t)
    if best is None: continue
    d, ls, t = best; coords = list(ls.coords); proj = ls.interpolate(ls.project(pt)); seg = None
    for i in range(len(coords)-1):
        if LineString([coords[i], coords[i+1]]).distance(proj) < 1e-6: seg = (coords[i], coords[i+1]); break
    if seg is None: seg = (coords[0], coords[1])
    dx = seg[1][0]-seg[0][0]; dy = seg[1][1]-seg[0][1]; L = math.hypot(dx, dy) or 1
    nx, ny = -dy/L, dx/L; off = t/2+0.06
    f1 = fid(Point(x+nx*off, y+ny*off)); f2 = fid(Point(x-nx*off, y-ny*off))
    if f1 is not None and f2 is not None: adj[f1].add(f2); adj[f2].add(f1)
def reach(s):
    seen = {s}; st = [s]
    while st:
        n = st.pop()
        for m in adj[n]:
            if m not in seen: seen.add(m); st.append(m)
    return seen
corr = fid(Point(22, 12.5)); R = reach(corr)
print('corridor face', corr, 'area', round(parts[corr].area, 1), 'reachable', len(R), 'of', len(parts))
allok = True
for u in r.ROOMS:
    rp = r.room_polys(u, regs); hall = None; rooms = []
    for typ, poly in rp:
        if poly.is_empty or poly.area < 0.3: continue
        i = fid(poly.representative_point())
        if typ == 'corridor': hall = i
        rooms.append((typ, i))
    bad = [(typ, i) for typ, i in rooms if i is not None and i not in R]
    ok = hall in R and not bad
    allok &= ok
    print(f'u{u} hall_in_reach {hall in R} rooms_ok {not bad}')
    for typ, i in bad: print('   UNREACHABLE', typ, 'bounds', [round(v,2) for v in parts[i].bounds])
print('ALL CONNECTED:', allok)
