import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(data['outline'])
CORES = [Polygon(c['polygon']) for c in data['cores']]
fac = L['facade']
band = OUT.difference(OUT.buffer(-fac))
wb = [LineString(w['path']).buffer(w['thickness']/2, cap_style=2) for w in L['walls'] if w['thickness'] > 0]
wu = unary_union(wb)
free = OUT.difference(band).difference(wu)
for c in CORES:
    free = free.difference(c)
regs = [g for g in getattr(free, 'geoms', [free]) if g.area > 0.02]

lab_of = {}
for lab in L['labels']:
    pt = Point(lab['at'])
    hit = [i for i, r in enumerate(regs) if r.contains(pt)]
    if len(hit) != 1:
        print('LABEL PROBLEM', lab, hit)
    else:
        lab_of[hit[0]] = lab
unlab = [(i, round(r.area, 3)) for i, r in enumerate(regs) if i not in lab_of]
print('unlabeled regions:', unlab)

def side(p):
    for i, r in enumerate(regs):
        if r.contains(Point(p)):
            return ('reg', i)
    for j, c in enumerate(CORES):
        if c.contains(Point(p)):
            return ('core', j)
    if not OUT.contains(Point(p)):
        return ('out', -1)
    return ('wall', -1)

# door graph
edges = []
for d in L['doors']:
    p = np.array(d['at'])
    best = None
    for w in L['walls']:
        ls = LineString(w['path'])
        if ls.distance(Point(p)) < 0.06:
            best = w
            break
    if best is None:
        print('DOOR NOT ON WALL', d)
        continue
    # local direction
    cs = list(best['path'])
    seg = None
    for a, b in zip(cs[:-1], cs[1:]):
        if LineString([a, b]).distance(Point(p)) < 0.06:
            seg = (np.array(a), np.array(b))
            break
    dv = seg[1] - seg[0]; dv /= np.linalg.norm(dv)
    n = np.array([-dv[1], dv[0]])
    off = best['thickness']/2 + 0.12
    s1 = side(p + n*off); s2 = side(p - n*off)
    edges.append((s1, s2, d))
    if s1[0] == 'wall' or s2[0] == 'wall' or s1[0] == 'out' or s2[0] == 'out':
        print('DOOR SIDE PROBLEM', d, s1, s2)

adj = {}
for s1, s2, d in edges:
    adj.setdefault(s1, []).append((s2, d))
    adj.setdefault(s2, []).append((s1, d))

# unit reachability
units = sorted({lab['unit'] for lab in L['labels'] if 'unit' in lab})
for u in units:
    rids = [i for i, lab in lab_of.items() if lab.get('unit') == u]
    # entrance doors
    ent = []
    for s1, s2, d in edges:
        if d['kind'] != 'entrance':
            continue
        a = s1[0] == 'reg' and s1[1] in rids
        b = s2[0] == 'reg' and s2[1] in rids
        other = s2 if a else s1
        if (a or b) and (other[0] == 'core' or (other[0] == 'reg' and lab_of.get(other[1], {}).get('unit') is None)):
            ent.append((s1, s2, d))
    if not ent:
        print('UNIT', u, 'NO ENTRANCE DOOR')
    # BFS within unit from entrance room
    start = None
    for s1, s2, d in ent:
        start = s1[1] if s1[0] == 'reg' and s1[1] in rids else s2[1]
    seen = {start}
    stack = [start]
    while stack:
        cur = stack.pop()
        for nb, d in adj.get(('reg', cur), []):
            if nb[0] == 'reg' and nb[1] in rids and nb[1] not in seen:
                seen.add(nb[1]); stack.append(nb[1])
    missing = [lab_of[i]['type'] for i in rids if i not in seen]
    if missing:
        print('UNIT', u, 'UNREACHABLE ROOMS', missing)
    # public reachability to core
    pub = [i for i, lab in lab_of.items() if lab.get('unit') is None]
    reach_core = False
    for s1, s2, d in edges:
        if (s1[0] == 'core' and s2[0] == 'reg' and s2[1] in pub) or (s2[0] == 'core' and s1[0] == 'reg' and s1[1] in pub):
            reach_core = True
    print('unit', u, 'rooms', len(rids), 'entrances', len(ent), 'ok' if not missing else 'BAD')

print('public hall reaches stair core:', reach_core)

# facade adjacency for living / bedroom
inner = OUT.buffer(-fac)
facband = OUT.exterior.buffer(fac + 0.05).difference(OUT.exterior.buffer(fac - 0.05))
for i, lab in lab_of.items():
    if lab['type'] in ('living', 'bedroom', 'kitchen'):
        r = regs[i]
        touch = r.boundary.intersection(facband)
        if touch.length < 0.8:
            print('NO DAYLIGHT', lab, round(touch.length, 2))

# areas
prog = {p['unit_index']: p for p in data['programme']}
tot = {}
for i, lab in lab_of.items():
    u = lab.get('unit')
    if u is not None and lab['type'] != 'balcony':
        tot[u] = tot.get(u, 0) + regs[i].area
for u in units:
    t = prog[u]['net_area']
    print('unit', u, 'rooms', prog[u]['rooms'], 'net', round(tot[u], 2), 'target', t, 'dev', round(100*(tot[u]-t)/t, 1), '%')
    types = [lab_of[i]['type'] for i in lab_of if lab_of[i].get('unit') == u]
    nroom = types.count('living') + types.count('bedroom') + 0.5*types.count('kitchen') + 0.5*types.count('dining')
    if abs(nroom - prog[u]['rooms']) > 1e-6:
        print('  ROOM COUNT MISMATCH', nroom, types)
    small = [(lab_of[i]['type'], round(regs[i].area, 2)) for i in lab_of
             if lab_of[i].get('unit') == u and regs[i].area < {'bedroom': 9.5, 'living': 15, 'bathroom': 3.8, 'kitchen': 4.0}.get(lab_of[i]['type'], 0)]
    if small:
        print('  SMALL ROOMS', small)
print('coverage', round(100*(OUT.area - sum(regs[i].area for i, _ in unlab))/OUT.area, 2))
