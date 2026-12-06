import json, sys, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union, polygonize, split
from geom import OUT, CORES, inner, DATA

def wall_band(walls):
    bands = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=1)
             for w in walls if w['thickness'] > 0]
    return unary_union(bands) if bands else Polygon()

def compute_spaces(layout):
    facade = layout['facade']
    inn = inner(facade)
    wb = wall_band(layout['walls'])
    base = inn.difference(wb)
    for c in CORES:
        base = base.difference(c)
    zero = [LineString(w['path']) for w in layout['walls'] if w['thickness'] == 0]
    spaces = list(base.geoms) if base.geom_type == 'MultiPolygon' else [base]
    for ls in zero:
        nxt = []
        for p in spaces:
            if p.intersects(ls):
                try:
                    nxt.extend(list(split(p, ls).geoms))
                except Exception:
                    nxt.append(p)
            else:
                nxt.append(p)
        spaces = nxt
    spaces = [s for s in spaces if s.area > 0.01]
    return spaces, wb, inn

def find_space(spaces, pt):
    p = Point(pt)
    for i, s in enumerate(spaces):
        if s.covers(p):
            return i
    return None

def door_edge(layout, spaces, d):
    at = Point(d['at'])
    best = None; bestd = 1e9
    for w in layout['walls']:
        if w['thickness'] <= 0: continue
        ls = LineString(w['path'])
        dist = ls.distance(at)
        if dist < w['thickness']/2 + 0.02 and dist < bestd:
            bestd = dist; best = w
    if best is None:
        return None, 'door not on any wall'
    ls = LineString(best['path'])
    proj = ls.project(at)
    p0 = ls.interpolate(max(0, proj-0.05)); p1 = ls.interpolate(min(ls.length, proj+0.05))
    dx, dy = p1.x-p0.x, p1.y-p0.y
    n = math.hypot(dx, dy)
    if n == 0: return None, 'degenerate wall'
    nx, ny = -dy/n, dx/n
    off = best['thickness']/2 + 0.06
    a = Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
    b = Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
    def node(p):
        for i, c in enumerate(CORES):
            if c.covers(p): return ('core', i)
        si = find_space(spaces, p)
        return ('space', si) if si is not None else None
    na, nb = node(a), node(b)
    if na is None or nb is None:
        return None, f'door sides unresolved {na} {nb}'
    return (na, nb), None

def check(layout, verbose=True):
    spaces, wb, inn = compute_spaces(layout)
    facade = layout['facade']
    fband = OUT.difference(inn)
    errs = []; warns = []
    labels = layout['labels']
    lab_of = [None]*len(spaces)
    for l in labels:
        p = Point(l['at'])
        if wb.covers(p) or fband.covers(p) or any(c.covers(p) for c in CORES):
            errs.append(f'label {l} inside wall/facade/core'); continue
        si = find_space(spaces, l['at'])
        if si is None:
            errs.append(f'label {l} in no space'); continue
        if lab_of[si] is not None:
            errs.append(f'two labels in one space at {l["at"]} and {lab_of[si]["at"]}')
        lab_of[si] = l
    # areas per unit
    nets = {}
    roomcounts = {}
    for i, s in enumerate(spaces):
        l = lab_of[i]
        if l is None: continue
        u = l.get('unit')
        if u is None: continue
        if l['type'] != 'balcony':
            nets[u] = nets.get(u, 0) + s.area
        roomcounts.setdefault(u, []).append(l['type'])
    for prog in DATA['programme']:
        u = prog['unit_index']
        got = nets.get(u, 0)
        d = got - prog['net_area']
        if abs(d) > 1.0:
            errs.append(f'unit {u} net {got:.2f} vs target {prog["net_area"]} (diff {d:+.2f})')
        elif abs(d) > 0.3:
            warns.append(f'unit {u} net {got:.2f} vs {prog["net_area"]} (diff {d:+.2f})')
        types = roomcounts.get(u, [])
        conv = types.count('living') + types.count('bedroom') + 0.5*types.count('kitchen')
        if conv != prog['rooms']:
            errs.append(f'unit {u} room convention {conv} vs {prog["rooms"]} types={types}')
        if types.count('living') != 1 or types.count('kitchen') != 1:
            errs.append(f'unit {u} needs 1 living + 1 kitchen, has {types}')
        if 'bathroom' not in types:
            errs.append(f'unit {u} no bathroom')
    # daylight
    facade_line = inn.boundary
    for i, s in enumerate(spaces):
        l = lab_of[i]
        if l is None: continue
        if l['type'] in ('living', 'bedroom', 'kitchen', 'dining'):
            inter = s.boundary.intersection(facade_line.buffer(0.02))
            if inter.length < 0.6:
                errs.append(f'unit {l.get("unit")} {l["type"]} at {l["at"]} no facade window (len {inter.length:.2f})')
    # core demising
    for i, s in enumerate(spaces):
        l = lab_of[i]
        if l is None or l.get('unit') is None: continue
        for ci, c in enumerate(CORES):
            inter = s.boundary.intersection(c.boundary)
            if inter.length > 0.05 and not wb.buffer(0.02).covers(inter):
                errs.append(f'unit {l["unit"]} {l["type"]} touches core {ci} without wall')
    # walls vs cores
    for w in layout['walls']:
        if w['thickness'] > 0:
            b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
            for ci, c in enumerate(CORES):
                if b.intersection(c).area > 0.02:
                    errs.append(f'wall {w["path"][0]}.. eats core {ci} ({b.intersection(c).area:.2f})')
    # connectivity
    nodes = [('space', i) for i in range(len(spaces))] + [('core', i) for i in range(len(CORES))]
    adj = {n: set() for n in nodes}
    public = set()
    for i, s in enumerate(spaces):
        l = lab_of[i]
        if l is not None and l['type'] == 'corridor' and l.get('unit') is None:
            public.add(('space', i))
    for ci in range(len(CORES)):
        public.add(('core', ci))
    entrance_units = set()
    for d in layout['doors']:
        e, msg = door_edge(layout, spaces, d)
        if e is None:
            errs.append(f'door {d["at"]}: {msg}'); continue
        a, b = e
        if a == b:
            warns.append(f'door {d["at"]} both sides same node'); continue
        adj[a].add(b); adj[b].add(a)
        if d['kind'] == 'entrance':
            for n in (a, b):
                if n[0] == 'space':
                    l = lab_of[n[1]]
                    if l is not None and l.get('unit') is not None:
                        entrance_units.add(l['unit'])
        else:
            ua = lab_of[a[1]].get('unit') if a[0]=='space' and lab_of[a[1]] else None
            ub = lab_of[b[1]].get('unit') if b[0]=='space' and lab_of[b[1]] else None
            if ua is not None and ub is not None and ua != ub:
                errs.append(f'room door {d["at"]} connects units {ua} and {ub}')
    for w in layout['walls']:
        if w['thickness'] == 0:
            ls = LineString(w['path'])
            for t in (0.25, 0.5, 0.75):
                p = ls.interpolate(t*ls.length)
                dx, dy = ls.coords[1][0]-ls.coords[0][0], ls.coords[1][1]-ls.coords[0][1]
                n = math.hypot(dx, dy)
                if n == 0: continue
                nx, ny = -dy/n, dx/n
                a = find_space(spaces, (p.x+nx*0.06, p.y+ny*0.06))
                b = find_space(spaces, (p.x-nx*0.06, p.y-ny*0.06))
                if a is not None and b is not None and a != b:
                    adj[('space',a)].add(('space',b)); adj[('space',b)].add(('space',a))
    seen = set(public); stack = list(public)
    while stack:
        n = stack.pop()
        for m in adj[n]:
            if m not in seen:
                seen.add(m); stack.append(m)
    for i, s in enumerate(spaces):
        l = lab_of[i]
        if l is None: continue
        if ('space', i) not in seen:
            errs.append(f'space {l["type"]} unit {l.get("unit")} at {l["at"]} unreachable from public circulation')
    for prog in DATA['programme']:
        if prog['unit_index'] not in entrance_units:
            errs.append(f'unit {prog["unit_index"]} has no entrance door')
    unused = sum(s.area for i, s in enumerate(spaces) if lab_of[i] is None)
    if verbose:
        print(f'spaces: {len(spaces)}, labeled: {sum(1 for l in lab_of if l)}, unused area: {unused:.2f}')
        for i, s in enumerate(spaces):
            l = lab_of[i]
            rp = s.representative_point()
            if l is None:
                print(f'  UNLABELED space {i}: area {s.area:.2f} at ({rp.x:.2f},{rp.y:.2f}) bounds {tuple(round(v,2) for v in s.bounds)}')
        for prog in DATA['programme']:
            u = prog['unit_index']
            print(f'unit {u}: net {nets.get(u,0):.2f} / {prog["net_area"]}')
            for i, s in enumerate(spaces):
                l = lab_of[i]
                if l and l.get('unit') == u:
                    print(f'   {l["type"]:9s} {s.area:6.2f}  bounds {tuple(round(v,2) for v in s.bounds)}')
        for w in warns: print('WARN:', w)
        for e in errs: print('ERR:', e)
        print(f'{len(errs)} errors, {len(warns)} warnings')
    return errs, warns, spaces, lab_of, nets

if __name__ == '__main__':
    layout = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json'))
    errs, warns, spaces, lab_of, nets = check(layout)
    from raster import render
    render(layout, '/home/agent/work/dev/layout.png', rooms=list(zip(spaces, lab_of)))
