import math, json
from shapely.geometry import Polygon, Point, LineString, MultiLineString, box
from shapely.ops import unary_union, polygonize
from shapely.strtree import STRtree
import design as DS
from geom import OUT, CORES, svg

F = DS.FACADE
inner = OUT.buffer(-F, join_style=2)
coreU = unary_union([c for t, c in CORES])
stair = unary_union([c for t, c in CORES if t == 'staircase'])

wallpolys, zerolines = [], []
for path, t in DS.walls:
    ls = LineString(path)
    if t > 0:
        wallpolys.append(ls.buffer(t / 2, cap_style=2, join_style=2))
    else:
        zerolines.append(ls)
wallU = unary_union(wallpolys)
solid = unary_union([wallU, coreU])
free = inner.difference(solid)

lines = [free.boundary] + zerolines
allines = unary_union(lines)
faces = [p for p in polygonize(allines) if p.area > 1e-6 and free.contains(p.representative_point())]

# assign labels
spaces = []  # dict: poly, type, unit
unlabeled = []
for f in faces:
    hit = None
    for x, y, ty, u in DS.labels:
        if f.contains(Point(x, y)):
            hit = (ty, u); break
    if hit:
        spaces.append({'poly': f, 'type': hit[0], 'unit': hit[1]})
    else:
        unlabeled.append(f)

def sname(s):
    return f"{s['type']}{' u'+str(s['unit']) if s['unit'] is not None else ' pub'}"

print('=== SPACES ===')
for s in sorted(spaces, key=lambda s: (s['unit'] if s['unit'] is not None else 99, s['type'])):
    print(f"{sname(s):18s} area {s['poly'].area:7.2f}")
print('unlabeled void:', round(sum(f.area for f in unlabeled), 3), [round(f.area,2) for f in unlabeled])

# doors -> adjacency
def wall_at(pt):
    for i, (path, t) in enumerate(DS.walls):
        ls = LineString(path)
        if ls.distance(pt) <= t / 2 + 0.02:
            return i, ls, t
    return None, None, None

def faces_side(opening, side):
    # offset opening perpendicular
    res = []
    for s in spaces:
        if s['poly'].distance(opening) < 0.03 and s['poly'].intersection(opening.buffer(0.06)).area > 1e-4:
            res.append(s)
    return res

adj = {id(s): set() for s in spaces}
doorinfo = []
for x, y, w, k in DS.doors:
    pt = Point(x, y)
    i, ls, t = wall_at(pt)
    if ls is None:
        print('DOOR NOT ON WALL', x, y, k); continue
    # direction of wall at pt
    d = ls.project(pt)
    p1 = ls.interpolate(max(0, d - 0.01)); p2 = ls.interpolate(min(ls.length, d + 0.01))
    dx, dy = p2.x - p1.x, p2.y - p1.y
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    seg = LineString([(x - dx * w / 2, y - dy * w / 2), (x + dx * w / 2, y + dy * w / 2)])
    nb = []
    nx, ny = -dy, dx
    probes = []
    for f in (0.2, 0.5, 0.8):
        px, py = x + dx * w * (f - 0.5), y + dy * w * (f - 0.5)
        for sgn in (1, -1):
            probes.append(Point(px + sgn * nx * (t / 2 + 0.02), py + sgn * ny * (t / 2 + 0.02)))
    for s in spaces:
        if any(s['poly'].contains(pr) for pr in probes):
            nb.append(s)
    # also cores for entrance
    oncore = stair.distance(seg) < 0.06
    doorinfo.append({'pt': pt, 'seg': seg, 'kind': k, 'nb': nb, 'onstair': oncore, 'dir': (dx, dy)})
    for a in nb:
        for b in nb:
            if a is not b:
                adj[id(a)].add(id(b))
# zero-thickness open connections
for zl in zerolines:
    nb = [s for s in spaces if s['poly'].distance(zl) < 0.02]
    for a in nb:
        for b in nb:
            if a is not b: adj[id(a)].add(id(b))

byid = {id(s): s for s in spaces}
units = {}
for s in spaces:
    if s['unit'] is not None:
        units.setdefault(s['unit'], []).append(s)
pubcorr = [s for s in spaces if s['type'] == 'corridor' and s['unit'] is None]

print('\n=== PROGRAMME ===')
targets = {0: (3.5, 95), 1: (1.5, 36), 2: (1.5, 37), 3: (2.5, 63)}
for u, ss in sorted(units.items()):
    cnt = sum(1 for s in ss if s['type'] in ('bedroom', 'living')) + 0.5 * sum(1 for s in ss if s['type'] == 'kitchen')
    net = sum(s['poly'].area for s in ss if s['type'] != 'balcony')
    rc, ta = targets[u]
    ok = abs(cnt - rc) < 1e-6 and abs(net - ta) <= 0.1 * ta
    has = {t: sum(1 for s in ss if s['type'] == t) for t in ('bathroom', 'kitchen', 'living')}
    print(f"unit {u}: rooms {cnt} (want {rc}) net {net:.2f} (want {ta} +-10%) {'OK' if ok else 'FAIL'} {has}")

print('\n=== TILING ===')
covered = unary_union([s['poly'] for s in spaces] + [wallU, coreU, OUT.difference(inner)]).intersection(OUT)
print('coverage', round(covered.area / OUT.area * 100, 2), '%')

print('\n=== DEMISING ===')
for u, ss in units.items():
    uu = unary_union([s['poly'] for s in ss])
    for v, vv in units.items():
        if v <= u: continue
    # vs other units
    for v, vv in units.items():
        if v == u: continue
        ov = unary_union([s['poly'] for s in vv])
        if uu.buffer(0.02).intersection(ov).area > 1e-6:
            print(f'FAIL units {u}/{v} touch without wall')
    pc = unary_union([s['poly'] for s in pubcorr])
    touch = uu.buffer(0.02).intersection(pc)
    if touch.area > 1e-6 and not wallU.contains(touch):
        print(f'FAIL unit {u} touches public corridor w/o wall', round(touch.area,3))
    ct = uu.buffer(0.02).intersection(coreU)
    if ct.area > 1e-6 and not wallU.buffer(0.01).contains(ct):
        print(f'FAIL unit {u} touches core w/o wall', round(ct.area,3))
    # connectivity
    seen = {id(ss[0])}
    stack = [ss[0]]
    while stack:
        cur = stack.pop()
        for nid in adj[id(cur)]:
            if nid not in seen and byid[nid]['unit'] == u:
                seen.add(nid); stack.append(byid[nid])
    if len(seen) != len(ss):
        print(f'FAIL unit {u} disconnected: {[sname(s) for s in ss if id(s) not in seen]}')

print('\n=== ENTRANCES ===')
for u, ss in units.items():
    ents = [d for d in doorinfo if d['kind'] == 'entrance' and any(s['unit'] == u for s in d['nb'])]
    for d in ents:
        onto = [sname(s) for s in d['nb']]
        ok = len(ents) == 1 and (any(s['unit'] is None for s in d['nb']) or d['onstair'])
        print(f'unit {u}: {len(ents)} entrance(s) onto {onto} stair={d["onstair"]} {"OK" if ok else "FAIL"}')

print('\n=== CORRIDOR WIDTH / ESCAPE ===')
pcU = unary_union([s['poly'] for s in pubcorr])
print('corridor area', round(pcU.area, 2), 'limit', round(0.087 * OUT.area, 2))
er = pcU.buffer(-0.6, join_style=2)
erparts = list(er.geoms) if er.geom_type == 'MultiPolygon' else ([er] if not er.is_empty else [])
for d in doorinfo:
    if d['kind'] != 'entrance': continue
    near = [i for i, p in enumerate(erparts) if p.distance(d['pt']) < 0.85]
    stnear = [i for i, p in enumerate(erparts) if p.distance(stair) < 0.85]
    ok = near and stnear and set(near) & set(stnear)
    print('entrance', [round(v,2) for v in d['pt'].coords[0]], 'disc-route', 'OK' if ok else 'FAIL', near, stnear)

# escape length graph (weighted by door distances)
import heapq
nodes = spaces[:]
def center(s): return s['poly'].representative_point()
edge_w = {}
for d in doorinfo:
    for a in d['nb']:
        for b in d['nb']:
            if a is not b:
                w = center(a).distance(d['pt']) + center(b).distance(d['pt'])
                key = (id(a), id(b))
                edge_w[key] = min(edge_w.get(key, 1e9), w)
for zl in zerolines:
    nb = [s for s in spaces if s['poly'].distance(zl) < 0.02]
    for a in nb:
        for b in nb:
            if a is not b:
                m = zl.interpolate(0.5, normalized=True)
                w = center(a).distance(m) + center(b).distance(m)
                edge_w[(id(a), id(b))] = min(edge_w.get((id(a), id(b)), 1e9), w)
for u, ss in units.items():
    worst = 0
    for s in ss:
        if s['type'] == 'balcony': continue
        dist = {id(s): 0}; pq = [(0, id(s))]
        best = 1e9
        while pq:
            dd, nid = heapq.heappop(pq)
            if dd > dist.get(nid, 1e9): continue
            cur = byid[nid]
            if cur['unit'] is None and cur['poly'].distance(stair) < 0.1:
                best = min(best, dd + center(cur).distance(stair)); continue
            for (a, b), w in edge_w.items():
                if a == nid:
                    nd = dd + w
                    if nd < dist.get(b, 1e9):
                        dist[b] = nd; heapq.heappush(pq, (nd, b))
        worst = max(worst, best)
    print(f'unit {u} max escape ~{worst:.1f} m (limit 35)')

print('\n=== ROOM RULES ===')
def minrect(p):
    r = p.minimum_rotated_rectangle
    cs = list(r.exterior.coords)
    sides = [math.hypot(cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]) for i in range(4)]
    return min(sides[:2]), max(sides[:2]), r

def facade_len(s):
    L = 0
    own_balc = [t['poly'] for t in spaces if t['type'] == 'balcony' and t['unit'] == s['unit']]
    cs = list(s['poly'].exterior.coords)
    for i in range(len(cs) - 1):
        a, b = Point(cs[i]), Point(cs[i+1])
        seg = LineString([a, b])
        if seg.length < 0.05: continue
        m = seg.interpolate(0.5, normalized=True)
        if OUT.boundary.distance(m) < F + 0.03:
            L += seg.length
        elif any(bp.boundary.distance(m) < 0.06 for bp in own_balc):
            L += seg.length
    return L

for s in spaces:
    ty, u = s['type'], s['unit']
    p = s['poly']; a = p.area
    if ty in ('bedroom', 'living'):
        sh, lo, r = minrect(p)
        fl = facade_len(s)
        msgs = []
        if a < 10: msgs.append('AREA<10')
        if sh < 0.37 * lo: msgs.append(f'PROPORTION {sh/lo:.2f}')
        if fl < 1.0: msgs.append(f'FACADE {fl:.2f}<1')
        if fl * 1.4 < a / 10: msgs.append('GLAZING')
        # interior angles
        cs = list(p.exterior.coords)[:-1]
        n = len(cs)
        for i in range(n):
            p0, p1, p2 = Point(cs[(i-1)%n]), Point(cs[i]), Point(cs[(i+1)%n])
            v1 = (p0.x-p1.x, p0.y-p1.y); v2 = (p2.x-p1.x, p2.y-p1.y)
            ang = math.degrees(math.atan2(v1[0]*v2[1]-v1[1]*v2[0], v1[0]*v2[0]+v1[1]*v2[1]))
            interior = ang % 360
            if interior > 180: interior = 360 - interior  # reflex check separately
            # compute proper interior via polygon orientation
            if interior < 45 and p.contains(p1.buffer(0.01).centroid) is False:
                pass
        if msgs: print(f'{sname(s)} area {a:.2f}:', ' '.join(msgs))
        else: print(f'{sname(s)} area {a:.2f} facade {fl:.2f} prop {sh/lo:.2f} OK')
    if ty == 'kitchen':
        sh, lo, r = minrect(p)
        msgs = []
        if a < 3.2: msgs.append('AREA<3.2')
        if a / r.area < 0.759: msgs.append(f'FILL {a/r.area:.2f}')
        if lo > 2 * sh: msgs.append(f'PROP {lo/sh:.2f}')
        print(f'{sname(s)} area {a:.2f}:', ' '.join(msgs) or 'OK')
    if ty == 'bathroom':
        sh, lo, r = minrect(p)
        print(f'{sname(s)} area {a:.2f} short {sh:.2f}', 'AREA<1.2' if a < 1.2 else '')

for u, ss in units.items():
    baths = [s for s in ss if s['type'] == 'bathroom']
    if baths:
        big = max(baths, key=lambda s: s['poly'].area)
        sh, lo, r = minrect(big['poly'])
        if sh < 1.26: print(f'unit {u} largest bath short {sh:.2f} <1.26 FAIL')
    beds = [s['poly'].area for s in ss if s['type'] == 'bedroom']
    stores = [s['poly'].area for s in ss if s['type'] == 'storeroom']
    if stores and beds and max(stores) > 0.72 * min(beds):
        print(f'unit {u} storeroom too big FAIL')
    livs = [s['poly'].area for s in ss if s['type'] == 'living']
    kits = [s['poly'].area for s in ss if s['type'] == 'kitchen']
    if kits and livs and max(kits) > max(livs): print(f'unit {u} kitchen>living FAIL')

print('\n=== CIRCULATION ===')
public = ('corridor', 'living', 'dining')
for u, ss in units.items():
    ent = [d for d in doorinfo if d['kind'] == 'entrance' and any(s['unit'] == u for s in d['nb'])]
    if not ent: continue
    ef = [s for s in ent[0]['nb'] if s['unit'] == u][0]
    if ef['type'] not in public: print(f'unit {u} entrance opens into {ef["type"]} FAIL')
    # BFS public-only from entrance face
    seen = {id(ef)}; stack = [ef]
    while stack:
        cur = stack.pop()
        for nid in adj[id(cur)]:
            nxt = byid[nxt_id] if False else byid[nid]
            if nid not in seen and nxt['unit'] == u and nxt['type'] in public:
                seen.add(nid); stack.append(nxt)
    for s in ss:
        if s['type'] in ('balcony', 'storeroom') or id(s) in seen: continue
        # private room OK if adjacent to a public-reached room
        if any(nid in seen for nid in adj[id(s)]): continue
        if s['type'] == 'bathroom':
            other_public = any(t['type'] == 'bathroom' and (id(t) in seen or any(nid in seen for nid in adj[id(t)])) for t in ss if t is not s)
            if other_public and any(id(s) in adj[id(b)] for b in ss if b['type'] == 'bedroom'):
                continue
        print(f'unit {u} {sname(s)} not public-reached FAIL')
    # bedroom entries
    for b in [s for s in ss if s['type'] == 'bedroom']:
        for nid in adj[id(b)]:
            nxt = byid[nid]
            if nxt['unit'] != u: continue
            if nxt['type'] in public: continue
            if nxt['type'] in ('bathroom', 'storeroom'):
                # must be reached only through this bedroom
                others = [m for m in adj[id(nxt)] if byid[m] is not b and byid[m]['unit'] == u]
                if not others: continue
            if nxt['type'] == 'balcony': continue
            print(f'unit {u} bedroom door to {sname(nxt)} FAIL')

print('\n=== ANGLES / PINCH ===')
from shapely.geometry import MultiPolygon
for s in spaces:
    if s['type'] not in ('bedroom', 'living', 'kitchen'): continue
    p = s['poly']
    cs = list(p.exterior.coords)[:-1]
    n = len(cs)
    orient = 1 if p.exterior.is_ccw else -1
    for i in range(n):
        p0, p1, p2 = cs[(i-1)%n], cs[i], cs[(i+1)%n]
        v1 = (p0[0]-p1[0], p0[1]-p1[1]); v2 = (p2[0]-p1[0], p2[1]-p1[1])
        cross = v1[0]*v2[1]-v1[1]*v2[0]; dot = v1[0]*v2[0]+v1[1]*v2[1]
        ang = math.degrees(math.atan2(cross, dot)) * orient
        interior = ang % 360
        if interior < 45:
            print(f'{sname(s)} sharp angle {interior:.1f} at {p1} FAIL')
    if s['type'] == 'living':
        er = p.buffer(-0.75, join_style=2)
        parts = list(er.geoms) if er.geom_type == 'MultiPolygon' else ([er] if not er.is_empty else [])
        big = [q.area for q in parts if q.area >= 4]
        if len(big) > 1: print(f'{sname(s)} pinched: {len(big)} parts >=4m2 FAIL')

print('\n=== ANGLE REGULARITY ===')
for main in (0.0, 0.74):
    tot = 0; bad = 0
    for s in spaces:
        if s['unit'] is None: continue
        cs = list(s['poly'].exterior.coords)
        for i in range(len(cs) - 1):
            seg = LineString([cs[i], cs[i+1]])
            if seg.length <= 0.5: continue
            ang = math.degrees(math.atan2(cs[i+1][1]-cs[i][1], cs[i+1][0]-cs[i][0])) % 90
            d = abs(ang - main % 90); d = min(d, 90 - d)
            tot += seg.length
            if d > 2: bad += seg.length
    print(f'main {main}: compliant {100*(1-bad/tot):.1f}% (need 73.2)')

# render
cols = {'living': '#ffe9a8', 'bedroom': '#cfe8ff', 'kitchen': '#ffd6d6', 'bathroom': '#d6f5d6',
        'corridor': '#eeeeee', 'storeroom': '#e8d6f5', 'balcony': '#f5e0c0'}
geoms = [(OUT, '#fff', 'black')]
for s in spaces:
    geoms.append((s['poly'], cols.get(s['type'], '#fff'), 'black'))
for f in unlabeled:
    geoms.append((f, '#ff00ff', 'black'))
geoms += [(c, '#999', 'black') for t, c in CORES]
for x, y, w, k in DS.doors:
    geoms.append((Point(x, y), 'none', 'red' if k == 'entrance' else 'blue'))
svg(geoms, '/home/agent/work/layout.svg')
print('\nrendered layout.svg')
