import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union, polygonize, split
import design as D
from geom import OUT, INNER, CORES, DATA

FACADE = 0.30
cores_filled = [Polygon(c.exterior) for c in CORES]

# cells: (unit, type, poly)
cells = [(u, t, p) for u, t, p in D.ROOM_POLYS]
cells += [(None, t, p) for t, p in D.PUB]
for c in cores_filled:
    cells.append((None, 'core', c))

OPEN = {('kitchen','living'), ('kitchen','corridor'), ('living','corridor')}
def thick(a, b):
    ua, ta, _ = a; ub, tb, _ = b
    if ta == 'core' or tb == 'core':
        return 0.20
    if ua is None and ub is None:
        return 0.0
    if ua is None or ub is None:
        return 0.20
    if ua != ub:
        return 0.25
    if (ta, tb) in OPEN or (tb, ta) in OPEN:
        return 0.0
    return 0.12

def lines_of(g):
    if g.is_empty: return []
    if isinstance(g, LineString): return [g]
    out = []
    for gg in getattr(g, 'geoms', [g]):
        if isinstance(gg, LineString): out.append(gg)
    return out

facade_edge = INNER.boundary
from shapely.geometry import Point as Pt
import math as _m
segs = []
n = len(cells)
EPS = 0.03
def cell_at(pt):
    for idx, (u, t, p) in enumerate(cells):
        if p.contains(Pt(pt)): return idx
    return None
seen = set()
def rings_of(poly):
    parts = list(poly.geoms) if hasattr(poly, 'geoms') else [poly]
    out = []
    for g in parts:
        out.append(g.exterior); out.extend(g.interiors)
    return out
for i in range(n):
    poly = cells[i][2]
    for ring in rings_of(poly):
        cs = list(ring.coords)
        for k in range(len(cs)-1):
            p, q = cs[k], cs[k+1]
            ln = LineString([p, q])
            if ln.length < 0.08: continue
            if facade_edge.distance(ln) < 1e-6 and facade_edge.contains(ln):
                continue
            mx, my = (p[0]+q[0])/2, (p[1]+q[1])/2
            dx, dy = q[0]-p[0], q[1]-p[1]
            L = _m.hypot(dx, dy); nx, ny = -dy/L, dx/L
            a = cell_at((mx+nx*EPS, my+ny*EPS))
            b = cell_at((mx-nx*EPS, my-ny*EPS))
            if a is None and b is None: continue
            if a is not None and b is not None and a == b: continue
            if a is None or b is None:
                # edge faces a tiny tiling gap / core void: seal it
                if i not in (a, b): continue
                t = 0.20
                j = -1
            else:
                if i not in (a, b): continue
                j = b if a == i else a
                if j < i: continue
                t = thick(cells[i], cells[j])
            key = (round(p[0],2), round(p[1],2), round(q[0],2), round(q[1],2))
            keyr = (key[2], key[3], key[0], key[1])
            if key in seen or keyr in seen: continue
            seen.add(key)
            segs.append((ln, t, i, j))

# build wall list (merge later); keep raw for doors
walls_raw = segs

# ---- doors ----
doors = []
def shared_edge(i, j):
    cand = [s[0] for s in segs if {s[2], s[3]} == {i, j}]
    if not cand: return None
    return max(cand, key=lambda l: l.length)

def door_on(i, j, kind, width=0.9):
    ln = shared_edge(i, j)
    if ln is None: return False
    p = ln.interpolate(0.5, normalized=True)
    doors.append({'at': [round(p.x,2), round(p.y,2)], 'width': width, 'kind': kind, '_i': i, '_j': j})
    return True

# index cells by unit
from collections import defaultdict
byunit = defaultdict(list)
for idx, (u, t, p) in enumerate(cells):
    if u is not None: byunit[u].append(idx)
pub_idx = [idx for idx, (u, t, p) in enumerate(cells) if u is None and t == 'corridor']

for u, idxs in byunit.items():
    halls = [i for i in idxs if cells[i][1] == 'corridor']
    livs = [i for i in idxs if cells[i][1] == 'living']
    # entrance: hall to public corridor
    done = False
    for h in halls:
        for pi in pub_idx:
            if cells[h][2].distance(cells[pi][2]) < 1e-6:
                ln = shared_edge(h, pi)
                if ln is not None and ln.length > 0.8:
                    door_on(h, pi, 'entrance', 1.0); done = True; break
        if done: break
    # room doors
    for i in idxs:
        if cells[i][1] == 'corridor': continue
        ti = cells[i][1]
        placed = False
        for target in halls + livs + idxs:
            if target == i: continue
            tj = cells[target][1]
            if (ti, tj) in OPEN or (tj, ti) in OPEN:
                placed = True; break  # open connection
            if cells[i][2].distance(cells[target][2]) < 1e-6:
                ln = shared_edge(i, target)
                if ln is not None and ln.length > 0.7:
                    door_on(i, target, 'room', 0.85); placed = True; break
        # fallback: any neighbor
        if not placed:
            for target in idxs:
                if target == i: continue
                if cells[i][2].distance(cells[target][2]) < 1e-6:
                    ln = shared_edge(i, target)
                    if ln is not None and ln.length > 0.6:
                        door_on(i, target, 'room', 0.8); break

# ---- merge wall segments into paths ----
# group by thickness, union lines, then extract
wall_paths = []
for t in sorted(set(s[1] for s in segs)):
    if t == 0: continue
    ls = [s[0] for s in segs if s[1] == t]
    merged = unary_union(ls)
    for ln in lines_of(merged):
        coords = [[round(x,2), round(y,2)] for x, y in ln.coords]
        wall_paths.append({'path': coords, 'thickness': round(t,2)})
zero_paths = []
merged0 = unary_union([s[0] for s in segs if s[1] == 0])
for ln in lines_of(merged0):
    coords = [[round(x,2), round(y,2)] for x, y in ln.coords]
    zero_paths.append({'path': coords, 'thickness': 0})

# ---- compute regions / net areas ----
solid = OUT.difference(INNER)  # facade band
for w in wall_paths:
    solid = solid.union(LineString(w['path']).buffer(w['thickness']/2, cap_style=1, join_style=1))
solid = solid.union(unary_union(cores_filled))
if zero_paths:
    solid = solid.union(unary_union([LineString(w['path']).buffer(0.01, cap_style=1) for w in zero_paths]))
free = OUT.difference(solid)
free = list(free.geoms) if hasattr(free, 'geoms') else [free]
free = [g for g in free if g.area > 0.05]

# label regions: match to cells by representative point
labels = []
region_area = []
for g in free:
    rp = g.representative_point()
    best = None
    for idx, (u, t, p) in enumerate(cells):
        if t == 'core': continue
        if p.contains(rp):
            best = (u, t); break
    if best is None:
        region_area.append((g.area, None, None)); continue
    u, t = best
    lp = rp
    if solid.contains(lp):
        gb = g.buffer(-0.12)
        if not gb.is_empty:
            lp = gb.representative_point()
    labels.append({'at': [round(lp.x,2), round(lp.y,2)], 'type': t, **({'unit': u} if u is not None else {})})
    region_area.append((g.area, u, t))

net = {u: 0.0 for u in range(6)}
for a, u, t in region_area:
    if u is not None and t != 'balcony': net[u] += a

if __name__ == '__main__':
    targets = [p['net_area'] for p in DATA['programme']]
    for u in range(6):
        print('unit %d net %.1f target %d  diff %+.1f (%.1f%%)' % (u, net[u], targets[u], net[u]-targets[u], 100*(net[u]-targets[u])/targets[u]))
    pub = sum(a for a, u, t in region_area if u is None)
    unl = sum(a for a, u, t in region_area if u is None and t is None)
    print('public corridor area %.1f' % pub)
    print('unlabeled %.2f' % unl)
    print('n regions', len(free), 'n labels', len(labels), 'n walls', len(wall_paths)+len(zero_paths), 'n doors', len(doors))
    cov = solid.area + sum(a for a,_,_ in region_area)
    print('coverage %.1f%%' % (100*cov/OUT.area))
