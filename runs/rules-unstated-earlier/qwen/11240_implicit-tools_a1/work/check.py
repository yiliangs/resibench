import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
lay = json.load(open('/home/agent/work/layout.json'))
outline = data['outline']; cores = [Polygon(c['polygon']) for c in data['cores']]
dx, dy = 8.04-12.78, 0.01-3.84
L = math.hypot(dx, dy); a = (-dx/L, -dy/L); b = (-a[1], a[0])
def to_st(p): return (p[0]*a[0]+p[1]*a[1], p[0]*b[0]+p[1]*b[1])

outer = Polygon(outline)
inner = outer.buffer(-lay['facade'], join_style=2)
bands = []; zero = []
for w in lay['walls']:
    ls = LineString(w['path'])
    assert outer.buffer(0.02).contains(ls), ('wall outside outline', w)
    if w['thickness'] > 0:
        bd = ls.buffer(w['thickness']/2, cap_style=2, join_style=2)
        for c in cores:
            inter = bd.intersection(c).area
            assert inter < 0.02, ('wall encroaches core', w, inter)
        bands.append(bd)
    else:
        zero.append(ls)
solid = unary_union(bands + cores)
polys = list(polygonize(unary_union([inner.boundary, solid.boundary] + zero)))
spaces = [p for p in polys if inner.contains(p.representative_point()) and not solid.contains(p.representative_point())]

lab_of = {}
for lab in lay['labels']:
    pt = Point(lab['at'])
    hit = [i for i, p in enumerate(spaces) if p.contains(pt)]
    assert len(hit) == 1, ('label', lab, hit)
    lab_of[hit[0]] = lab

# slivers
for i, p in enumerate(spaces):
    if i not in lab_of and p.area > 0.02:
        sts = [to_st(q) for q in p.exterior.coords]
        ss = [q[0] for q in sts]; tt = [q[1] for q in sts]
        print('UNLABELED', round(p.area, 3), 's[%.2f,%.2f] t[%.2f,%.2f]' % (min(ss), max(ss), min(tt), max(tt)))

# door adjacency graph (nodes: space indices + core indices as 'C0','C1')
def node_at(pt):
    for i, p in enumerate(spaces):
        if p.contains(pt): return i
    for j, c in enumerate(cores):
        if c.contains(pt): return 'C%d' % j
    return None

adj = {}
door_nodes = []
for d in lay['doors']:
    pt = Point(d['at'])
    on = [w for w in lay['walls'] if w['thickness'] > 0 and LineString(w['path']).distance(pt) < 0.02]
    assert on, ('door not on wall', d)
    w = on[0]; coords = list(LineString(w['path']).coords)
    nrm = None
    for i in range(len(coords)-1):
        seg = LineString(coords[i:i+2])
        if seg.distance(pt) < 0.03:
            vx, vy = coords[i+1][0]-coords[i][0], coords[i+1][1]-coords[i][1]
            n = math.hypot(vx, vy); nrm = (-vy/n, vx/n); break
    assert nrm, ('door seg', d)
    off = w['thickness']/2 + 0.05
    n1 = node_at(Point(d['at'][0]+nrm[0]*off, d['at'][1]+nrm[1]*off))
    n2 = node_at(Point(d['at'][0]-nrm[0]*off, d['at'][1]-nrm[1]*off))
    assert n1 is not None and n2 is not None, ('door sides', d, n1, n2)
    adj.setdefault(n1, set()).add(n2); adj.setdefault(n2, set()).add(n1)
    door_nodes.append((d, n1, n2))
    # door width fits within wall segment extent (rough): check opening endpoints stay on wall
    ls = LineString(w['path'])
    tang = (nrm[1], -nrm[0])
    for sgn in (-1, 1):
        e = Point(d['at'][0]+sgn*tang[0]*d['width']/2, d['at'][1]+sgn*tang[1]*d['width']/2)
        assert ls.distance(e) < 0.03, ('door opening off wall end', d)

# open-plan adjacency across zero-thickness walls
for ls in zero:
    p = ls.interpolate(0.5, normalized=True)
    coords = list(ls.coords)
    vx, vy = coords[-1][0]-coords[0][0], coords[-1][1]-coords[0][1]
    n = math.hypot(vx, vy); nx, ny = -vy/n, vx/n
    n1 = node_at(Point(p.x+nx*0.05, p.y+ny*0.05))
    n2 = node_at(Point(p.x-nx*0.05, p.y-ny*0.05))
    if n1 is not None and n2 is not None:
        adj.setdefault(n1, set()).add(n2); adj.setdefault(n2, set()).add(n1)

# reachability from stairs
seen = set(); stack = ['C0', 'C1']
while stack:
    n = stack.pop()
    if n in seen: continue
    seen.add(n)
    stack.extend(adj.get(n, ()))
for i, lab in lab_of.items():
    assert i in seen, ('unreachable', lab)
print('all %d labeled spaces reachable from stairs' % len(lab_of))

# per-unit room convention + entrance check
from collections import defaultdict
cnt = defaultdict(lambda: defaultdict(int))
for lab in lab_of.values():
    if 'unit' in lab: cnt[lab['unit']][lab['type']] += 1
for u, prog in [(p['unit_index'], p) for p in data['programme']]:
    c = cnt[u]
    need_bed = int(prog['rooms'] - 1.5)
    assert c['living'] == 1 and c['kitchen'] == 1 and c['bedroom'] == need_bed, (u, dict(c))
    assert c['bathroom'] >= 1
    print('unit', u, dict(c), 'OK')
ent = [d for d in lay['doors'] if d['kind'] == 'entrance']
assert len(ent) == 4
# per-unit internal reachability from its entrance
unit_nodes = defaultdict(set)
for i, lab in lab_of.items():
    if 'unit' in lab: unit_nodes[lab['unit']].add(i)
for d, n1, n2 in door_nodes:
    if d['kind'] != 'entrance': continue
    labs = [lab_of.get(n) for n in (n1, n2)]
    us = [l['unit'] for l in labs if l and 'unit' in l]
    assert len(us) == 1, ('entrance between units?', d)
    u = us[0]
    start = n1 if lab_of.get(n1, {}).get('unit') == u else n2
    other = n2 if start == n1 else n1
    assert other not in unit_nodes[u], ('entrance not to public', d)
    seen2 = set(); st2 = [start]
    while st2:
        n = st2.pop()
        if n in seen2 or n not in unit_nodes[u]: continue
        seen2.add(n)
        st2.extend(adj.get(n, ()))
    assert seen2 == unit_nodes[u], ('unit not internally connected', u, unit_nodes[u]-seen2)
    print('unit', u, 'internally connected from entrance OK')
print('entrance doors:', len(ent))
print('ALL CHECKS PASSED')
