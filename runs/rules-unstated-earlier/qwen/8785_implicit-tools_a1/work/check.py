import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import design as D
from frame import OUT_L, CORES_L, to_world

F = D.F

def band(o, c, u, v, t):
    return box(u, c-t/2, v, c+t/2) if o == 'h' else box(c-t/2, u, c+t/2, v)

def spaces(walls):
    solids = [OUT_L.difference(OUT_L.buffer(-F, join_style=2))]
    solids += [p for _, p in CORES_L]
    zero = []
    for o, c, u, v, t in walls:
        if t == 0:
            zero.append(LineString(D.path_of(o, c, u, v)))
        else:
            solids.append(band(o, c, u, v, t))
    solid = unary_union(solids)
    free = OUT_L.difference(solid)
    parts = list(free.geoms) if hasattr(free, 'geoms') else [free]
    faces = []
    for p in parts:
        if not zero:
            faces.append(p); continue
        lines = unary_union([p.boundary] + zero)
        for f in polygonize(lines):
            if p.contains(f.representative_point()):
                faces.append(f)
    return [f for f in faces if f.area > 1e-6], solid

def components():
    n = len(D.R)
    par = list(range(n))
    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    def uni(a, b):
        a, b = find(a), find(b)
        if a != b: par[a] = b
    for i in range(n):
        for j in range(i+1, n):
            a, b = D.R[i], D.R[j]
            if (a['unit'], a['name']) != (b['unit'], b['name']): continue
            ox = min(a['a1'], b['a1']) - max(a['a0'], b['a0'])
            oy = min(a['b1'], b['b1']) - max(a['b0'], b['b0'])
            touch = (ox > 1e-6 and oy > 1e-6) or \
                    (ox > 1e-6 and (abs(a['b1']-b['b0']) < 1e-9 or abs(a['b0']-b['b1']) < 1e-9)) or \
                    (oy > 1e-6 and (abs(a['a1']-b['a0']) < 1e-9 or abs(a['a0']-b['a1']) < 1e-9))
            if touch: uni(i, j)
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())

def label_point(idxs, faces, solid):
    cands = []
    for i in idxs:
        r = D.R[i]
        for fx in (0.5, 0.3, 0.7, 0.2, 0.8):
            for fy in (0.5, 0.3, 0.7, 0.2, 0.8):
                p = Point(r['a0'] + (r['a1']-r['a0'])*fx, r['b0'] + (r['b1']-r['b0'])*fy)
                if solid.contains(p): continue
                for f in faces:
                    if f.contains(p):
                        cands.append((f.area, p, f)); break
    if not cands: return None
    return max(cands, key=lambda c: c[0])

def analyse(verbose=True):
    walls = D.build_walls()
    faces, solid = spaces(walls)
    groups = components()
    labels, used = [], {}
    for g in groups:
        r = D.R[g[0]]
        got = label_point(g, faces, solid)
        if got is None:
            print('!! NO SPACE for', r['unit'], r['name'], g); continue
        area, p, f = got
        labels.append(dict(unit=r['unit'], typ=r['typ'], name=r['name'],
                           at=(p.x, p.y), face=f, idx=id(f)))
        used.setdefault(id(f), []).append((r['unit'], r['name']))
    net = {}
    for l in labels:
        if l['unit'] is None or l['typ'] == 'balcony': continue
        net[l['unit']] = net.get(l['unit'], 0) + l['face'].area
    if verbose:
        print('--- rooms ---')
        for l in sorted(labels, key=lambda l: (l['unit'] is not None, l['unit'] if l['unit'] is not None else -1, l['typ'], l['name'])):
            print(f"  unit {str(l['unit']):>4} {l['typ']:<10} {l['name']:<8} {l['face'].area:7.2f}  ({l['at'][0]:.2f},{l['at'][1]:.2f})")
        print('--- net areas ---')
        for u, t in zip(range(4), [120, 113, 109, 112]):
            print(f'  unit {u}: {net.get(u,0):7.2f}  target {t}  diff {net.get(u,0)-t:+.2f} ({100*(net.get(u,0)-t)/t:+.1f}%)')
        unlab = [f for f in faces if id(f) not in used]
        print('unlabelled:', len(unlab), 'area', round(sum(f.area for f in unlab), 2))
        for f in sorted(unlab, key=lambda f: -f.area)[:10]:
            print('   ', round(f.area, 2), [round(v, 2) for v in f.bounds])
        multi = {k: v for k, v in used.items() if len(v) > 1}
        if multi: print('!! spaces with several labels:', multi)
    return walls, faces, solid, labels, net, used

def door_checks(walls, faces, labels, verbose=True):
    byidx = {l['idx']: l for l in labels}
    faces_by_id = {id(f): f for f in faces}
    links = []
    problems = []
    for o, c, s, w, kind in D.DOORS:
        # wall containing this point
        hit = None
        for oo, cc, u, v, t in walls:
            if oo != o or abs(cc-c) > 1e-6: continue
            if u-1e-6 <= s <= v+1e-6:
                hit = (oo, cc, u, v, t); break
        if hit is None:
            problems.append(('no wall', o, c, s)); continue
        t = hit[4]
        off = max(t/2 + 0.06, 0.10)
        if o == 'h':
            p1, p2 = Point(s, c-off), Point(s, c+off)
            e1, e2 = Point(s-w/2+0.02, c), Point(s+w/2-0.02, c)
        else:
            p1, p2 = Point(c-off, s), Point(c+off, s)
            e1, e2 = Point(c, s-w/2+0.02), Point(c, s+w/2-0.02)
        core_u = unary_union([p for _, p in CORES_L])
        def side(p):
            f = next((f for f in faces if f.contains(p)), None)
            if f is not None: return id(f)
            if core_u.contains(p): return 'core'
            return None
        s1, s2 = side(p1), side(p2)
        if s1 is None or s2 is None:
            problems.append(('side not a room', o, c, s, s1 is None, s2 is None)); continue
        links.append((s1, s2, kind, (o, c, s)))
        continue
        # opening must fit inside the wall segment
        if o == 'h':
            fits = hit[2]-1e-6 <= s-w/2 and s+w/2 <= hit[3]+1e-6
        else:
            fits = hit[2]-1e-6 <= s-w/2 and s+w/2 <= hit[3]+1e-6
        if not fits: problems.append(('opening overruns wall', o, c, s, w))
        links.append((id(f1), id(f2), kind, (o, c, s)))
    # connectivity graph
    adj = {}
    for a, b, kind, _ in links:
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    def reach(start):
        seen = {start}; st = [start]
        while st:
            x = st.pop()
            for y in adj.get(x, []):
                if y not in seen: seen.add(y); st.append(y)
        return seen
    pub = [l for l in labels if l['unit'] is None]
    report = []
    for u in range(4):
        rooms = [l for l in labels if l['unit'] == u]
        ent = [lk for lk in links if lk[2] == 'entrance' and
               (byidx.get(lk[0], {}).get('unit') == u or byidx.get(lk[1], {}).get('unit') == u)]
        if not ent:
            problems.append(('no entrance', u)); continue
        start = ent[0][0] if byidx.get(ent[0][0], {}).get('unit') == u else ent[0][1]
        seen = reach(start)
        missing = [l['name'] for l in rooms if l['idx'] not in seen]
        report.append((u, len(rooms), missing))
    if verbose:
        print('--- doors ---', len(links), 'links')
        for p in problems: print('  !!', p)
        for u, n, missing in report:
            print(f'  unit {u}: {n} rooms, unreachable: {missing}')
        # public corridor connected to both stairs?
        print('  public corridor spaces:', len(pub), [round(l['face'].area, 2) for l in pub])
    return problems, report, links

if __name__ == '__main__':
    walls, faces, solid, labels, net, used = analyse()
    door_checks(walls, faces, labels)
