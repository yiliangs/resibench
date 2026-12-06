import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
outline = Polygon(INP['outline'])
FAC = None

def wall_band(w):
    t = w['thickness']
    if t <= 0:
        return None
    ls = LineString(w['path'])
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

def build(layout):
    fac = layout['facade']
    interior = outline.buffer(-fac)
    bands = [wall_band(w) for w in layout['walls'] if w['thickness'] > 0]
    band_u = unary_union([b for b in bands if b is not None])
    cores = [core_poly(c) for c in INP['cores']]
    core_u = unary_union(cores)
    free = interior.difference(band_u).difference(core_u)
    # split by zero-thickness walls
    zero = [LineString(w['path']) for w in layout['walls'] if w['thickness'] <= 0]
    polys = []
    geoms = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    for g in geoms:
        if g.is_empty or g.area < 1e-6:
            continue
        parts = [g]
        for z in zero:
            np = []
            for p in parts:
                if p.intersects(z):
                    try:
                        from shapely.ops import split
                        r = split(p, z)
                        np.extend([q for q in r.geoms if q.area > 1e-6])
                    except Exception:
                        np.append(p)
                else:
                    np.append(p)
            parts = np
        polys.extend(parts)
    return polys, band_u, core_u, cores, interior

def assign(layout, polys, band_u, core_u):
    labels = layout['labels']
    spaces = []
    for p in polys:
        lab = None
        for L in labels:
            pt = Point(L['at'])
            if p.covers(pt):
                lab = L
                break
        spaces.append({'poly': p, 'label': lab, 'area': p.area})
    return spaces

def report(layout):
    polys, band_u, core_u, cores, interior = build(layout)
    spaces = assign(layout, polys, band_u, core_u)
    print('=== spaces ===')
    unit_areas = {}
    unit_rooms = {}
    unused = 0.0
    unlabeled = []
    for s in spaces:
        L = s['label']
        c = s['poly'].centroid
        if L is None:
            unused += s['area']
            unlabeled.append((round(c.x,2), round(c.y,2), round(s['area'],2)))
            continue
        u = L.get('unit')
        t = L['type']
        if u is not None:
            unit_areas[u] = unit_areas.get(u, 0) + s['area']
            unit_rooms.setdefault(u, []).append(t)
        print(f"u={u} {t:10s} area={s['area']:6.2f} at=({c.x:5.2f},{c.y:5.2f}) label={L['at']}")
    print('=== unused (unlabeled) ===', round(unused,2))
    for u in unlabeled:
        print('   ', u)
    print('=== unit summary ===')
    for pr in INP['programme']:
        u = pr['unit_index']
        a = unit_areas.get(u, 0)
        rs = unit_rooms.get(u, [])
        nroom = sum(1 for t in rs if t in ('living','bedroom')) + (0.5 if 'kitchen' in rs else 0)
        print(f"unit {u}: net={a:6.2f} target={pr['net_area']:5.1f} diff={a-pr['net_area']:+6.2f} ({100*(a-pr['net_area'])/pr['net_area']:+5.1f}%) rooms={nroom} target={pr['rooms']} types={rs}")
    # label validity: not inside band/core/facade
    print('=== label validity ===')
    facband = outline.difference(interior)
    for L in layout['labels']:
        pt = Point(L['at'])
        if band_u.covers(pt) or core_u.covers(pt) or facband.covers(pt) or not outline.covers(pt):
            print('  BAD label inside band/core/facade/outside:', L)
    # door on wall check
    print('=== door checks ===')
    walls = layout['walls']
    for d in layout['doors']:
        pt = Point(d['at'])
        on = None
        for w in walls:
            ls = LineString(w['path'])
            if ls.distance(pt) <= max(w['thickness']/2.0, 0.02) + 1e-6:
                on = w
                break
        if on is None:
            print('  DOOR not on any wall:', d)
    # core adjacency for unit spaces
    print('=== core adjacency (unit spaces touching core) ===')
    for s in spaces:
        L = s['label']
        if L is None or L.get('unit') is None:
            continue
        for c in cores:
            if s['poly'].distance(c) < 0.02:
                print('  unit', L['unit'], L['type'], 'touches core', c.bounds)
    return spaces

def door_graph(layout, spaces):
    import math
    edges = []
    door_info = []
    for d in layout['doors']:
        pt = Point(d['at'])
        best = None
        for w in layout['walls']:
            if w['thickness'] <= 0:
                continue
            path = w['path']
            for i in range(len(path)-1):
                a = Point(path[i]); b = Point(path[i+1])
                seg = LineString([a,b])
                dist = seg.distance(pt)
                if dist <= w['thickness']/2.0 + 0.03:
                    if best is None or dist < best[0]:
                        best = (dist, a, b, w)
        if best is None:
            door_info.append((d, None, None)); continue
        _, a, b, w = best
        dx = b.x-a.x; dy = b.y-a.y
        ln = math.hypot(dx,dy) or 1
        nx, ny = -dy/ln, dx/ln
        off = w['thickness']/2.0 + 0.06
        p1 = Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
        p2 = Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
        cores = [core_poly(c) for c in INP['cores']]
        def node(p):
            for idx, s in enumerate(spaces):
                if s['poly'].covers(p): return idx
            for ci, c in enumerate(cores):
                if c.covers(p): return ('core', ci)
            return None
        s1 = node(p1); s2 = node(p2)
        door_info.append((d, s1, s2))
        if s1 is not None and s2 is not None and s1 != s2:
            edges.append((s1, s2))
    return edges, door_info

def connectivity(layout, spaces):
    import collections
    edges, door_info = door_graph(layout, spaces)
    adj = collections.defaultdict(set)
    for a,b in edges:
        adj[a].add(b); adj[b].add(a)
    print('=== connectivity ===')
    for d, s1, s2 in door_info:
        if s1 is None or s2 is None:
            print('  door with missing side:', d['at'], s1, s2)
    def is_u(n, u):
        return isinstance(n, int) and spaces[n]['label'] and spaces[n]['label'].get('unit')==u
    def is_corr(n):
        return isinstance(n, int) and spaces[n]['label'] and spaces[n]['label']['type']=='corridor' and spaces[n]['label'].get('unit') is None
    def is_core(n):
        return isinstance(n, tuple)
    for u in range(INP['units']):
        rooms = [i for i,s in enumerate(spaces) if s['label'] and s['label'].get('unit')==u]
        ent = [(s1,s2) for d,s1,s2 in door_info if d['kind']=='entrance' and (is_u(s1,u) or is_u(s2,u))]
        if not ent:
            print(f'  unit {u}: NO entrance door'); continue
        start=set(); ok_other=True
        for s1,s2 in ent:
            if is_u(s1,u): start.add(s1); other=s2
            else: start.add(s2); other=s1
            if not (is_corr(other) or is_core(other)): ok_other=False
        seen=set(start); stack=list(start)
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); stack.append(y)
        missing=[i for i in rooms if i not in seen]
        msg = f'  unit {u}: all {len(rooms)} rooms reachable' if not missing else f'  unit {u}: UNREACHABLE '+str([(spaces[i]['label']['type'], spaces[i]['label']['at']) for i in missing])
        if not ok_other: msg += ' (entrance not to corridor/stair!)'
        print(msg)
    # public corridor reaches both stairs
    corr = [i for i,s in enumerate(spaces) if is_corr(i)]
    stair_idx = [ci for ci,c in enumerate(INP['cores']) if c['type']=='staircase']
    for ci in stair_idx:
        target=('core',ci)
        seen=set(corr); stack=list(corr); found=False
        while stack:
            x=stack.pop()
            if x==target: found=True; break
            for y in adj[x]:
                if y not in seen: seen.add(y); stack.append(y)
        print(f'  corridor -> staircase core {ci}:', 'OK' if found else 'NOT CONNECTED')

if __name__ == '__main__':
    layout = json.load(open('/home/agent/work/layout.json'))
    spaces = report(layout)
    connectivity(layout, spaces)
