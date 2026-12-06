import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, split

DATA = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
P = Polygon(DATA['outline'])
F = L['facade']

cores = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        cores.append(Polygon(poly['exterior']))  # treat stair solid incl. well void
    else:
        cores.append(Polygon(poly))
core_solid = unary_union(cores)

wall_polys, wall_lines, zero_lines = [], [], []
for w in L['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        wall_polys.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
        wall_lines.append((ls, w['thickness']))
    else:
        zero_lines.append(ls)

band = P.difference(P.buffer(-F))
free = P.difference(unary_union([band, core_solid] + wall_polys))
pieces = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
for zl in zero_lines:
    new = []
    for pc in pieces:
        new.extend(list(split(pc, zl).geoms) if pc.intersects(zl) else [pc])
    pieces = new
pieces = [pc for pc in pieces if pc.area > 0.05]

# label matching
assign = {}
problems = []
for lab in L['labels']:
    pt = Point(lab['at'])
    hits = [i for i, pc in enumerate(pieces) if pc.contains(pt)]
    if len(hits) != 1:
        problems.append(('label not in exactly one piece', lab, len(hits)))
        continue
    i = hits[0]
    if i in assign:
        problems.append(('two labels in one piece', lab, assign[i]))
    assign[i] = lab
    # clear of walls/facade
    if band.contains(pt) or any(wp.contains(pt) for wp in wall_polys):
        problems.append(('label inside wall band', lab))
unlabeled = [(round(pieces[i].area, 2), [round(z, 2) for z in pieces[i].bounds])
             for i in range(len(pieces)) if i not in assign]

nets, rooms = {}, {}
for i, lab in assign.items():
    un = lab.get('unit'); ty = lab['type']; a = pieces[i].area
    if un is not None:
        rooms.setdefault(un, []).append(ty)
        if ty != 'balcony':
            nets[un] = nets.get(un, 0) + a

print('=== pieces', len(pieces), 'labeled', len(assign), 'unlabeled', unlabeled)
print('=== problems', problems)
tgt = {d['unit_index']: d['net_area'] for d in DATA['programme']}
for un in sorted(tgt):
    print(f'unit {un}: net {nets.get(un,0):.2f} target {tgt[un]}  rooms {rooms.get(un)}')

# core clearance
for w in L['walls']:
    if w['thickness'] > 0:
        wp = LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
        ov = wp.intersection(core_solid).area
        if ov > 0.02:
            print('WALL ENCROACHES CORE', w['path'], round(ov, 3))

# connectivity graph
n = len(pieces)
adj = {i: set() for i in range(n)}
# open edges across zero lines
for i in range(n):
    for j in range(i+1, n):
        shared = pieces[i].boundary.intersection(pieces[j].boundary)
        if shared.length > 0.05:
            if any(shared.distance(zl) < 0.02 and zl.distance(shared) < 0.02 for zl in zero_lines):
                # shared edge lies on a zero line -> open
                if shared.length > 0.05 and any(shared.buffer(0.03).contains(zl) or zl.buffer(0.03).contains(shared) for zl in zero_lines):
                    adj[i].add(j); adj[j].add(i)
# door edges
def piece_at(pt):
    for i, pc in enumerate(pieces):
        if pc.contains(pt) or pc.distance(pt) < 0.02:
            return i
    return None
for d in L['doors']:
    at = Point(d['at'])
    # find wall
    best = None
    for ls, th in wall_lines:
        if ls.distance(at) <= th/2 + 0.03:
            best = (ls, th); break
    if best is None:
        print('DOOR NOT ON WALL', d); continue
    ls, th = best
    # direction via nearest segment
    proj = ls.interpolate(ls.project(at))
    eps = 0.05
    p1 = ls.interpolate(max(0, ls.project(at)-eps))
    p2 = ls.interpolate(min(ls.length, ls.project(at)+eps))
    dx, dy = p2.x-p1.x, p2.y-p1.y
    nn = math.hypot(dx, dy) or 1
    px, py = -dy/nn, dx/nn
    off = th/2 + 0.10
    a = piece_at(Point(at.x+px*off, at.y+py*off))
    b = piece_at(Point(at.x-px*off, at.y-py*off))
    if a is None or b is None:
        # one side may be a core (staircase door)
        side_core = core_solid.contains(Point(at.x+px*off, at.y+py*off)) or core_solid.contains(Point(at.x-px*off, at.y-py*off))
        if side_core:
            a = a if a is not None else 'CORE'
            b = b if b is not None else 'CORE'
        else:
            print('DOOR SIDE MISSING', d, a, b); continue
    adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)

def comp(start):
    seen = {start}; stack = [start]
    while stack:
        x = stack.pop()
        for y in adj.get(x, ()):
            if y not in seen:
                seen.add(y); stack.append(y)
    return seen

corridor_idx = [i for i, lab in assign.items() if lab['type'] == 'corridor' and lab.get('unit') is None]
print('=== corridor pieces', corridor_idx)
if corridor_idx:
    c = comp(corridor_idx[0])
    print('corridor reaches CORE:', 'CORE' in c)
    for un in sorted(tgt):
        idxs = [i for i, lab in assign.items() if lab.get('unit') == un]
        ok = all(i in c for i in idxs)
        # also internal connectivity of unit
        ucomp = comp(idxs[0]) if idxs else set()
        internal = all(i in ucomp for i in idxs)
        print(f'unit {un}: all rooms reachable from corridor={ok}, internally connected={internal}')

# corridor width check
for i in corridor_idx:
    er = pieces[i].buffer(-0.60)
    print('corridor min half-width>=0.60:', not er.is_empty, 'area', round(pieces[i].area, 2))
