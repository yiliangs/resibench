import json, math, collections
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(inp['outline'])
cores = []
for c in inp['cores']:
    p = c['polygon']
    cores.append(Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p))
core_union = unary_union(cores)
f = lay['facade']
interior = outline.buffer(-f, join_style=2)

def band(path, t):
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

bands = [band(w['path'], w['thickness']) for w in lay['walls'] if w['thickness'] > 0]
wu = unary_union(bands)
free = interior.difference(wu).difference(core_union)
for w in lay['walls']:
    if w['thickness'] == 0:
        free = free.difference(LineString(w['path']).buffer(0.002, cap_style=2))
spaces = [free] if free.geom_type == 'Polygon' else list(free.geoms)

labels = lay['labels']
unit_area = {}
unlabeled = 0
nodes = []
for sp in spaces:
    lab = next((l for l in labels if sp.contains(Point(l['at']))), None)
    nodes.append(('space', lab.get('unit') if lab else None, sp, lab))
    if lab is None:
        unlabeled += sp.area
    elif lab.get('unit') is not None and lab['type'] != 'balcony':
        u = lab['unit']; unit_area[u] = unit_area.get(u, 0) + sp.area
for c in cores:
    nodes.append(('core', None, c, None))

ov = sum(b.intersection(core_union).area for b in bands)
print('facade', f, 'core overlap', round(ov, 4), 'unlabeled', round(unlabeled, 2))
print('unit net areas', {k: round(v, 2) for k, v in sorted(unit_area.items())})
print('targets        {0: 99, 1: 82, 2: 81, 3: 99}')
# room counts
cnt = collections.defaultdict(lambda: collections.Counter())
for k, u, g, lab in nodes:
    if k == 'space' and lab and u is not None:
        cnt[u][lab['type']] += 1
for u in range(4):
    c = cnt[u]
    rooms = c['living'] + c['bedroom'] + 0.5*c['kitchen']
    print(f'unit {u}: rooms={rooms} types={dict(c)}')

# door connectivity
def node_at(pt):
    for i, (k, u, g, lab) in enumerate(nodes):
        if g.contains(Point(pt)):
            return i
    return None

def wall_dir(p):
    for wl in lay['walls']:
        if wl['thickness'] <= 0:
            continue
        pts = wl['path']
        for a, b in zip(pts, pts[1:]):
            seg = LineString([a, b])
            if seg.distance(Point(p)) < wl['thickness']/2 + 0.05:
                dx, dy = b[0]-a[0], b[1]-a[1]
                n = math.hypot(dx, dy)
                return (dx/n, dy/n), wl['thickness']
    return None, None

adj = collections.defaultdict(set)
issues = []
for d in lay['doors']:
    p = d['at']; dirv, t = wall_dir(p)
    if not dirv:
        issues.append(('NO WALL', p)); continue
    nx, ny = -dirv[1], dirv[0]; off = t/2 + 0.08
    a = node_at((p[0]+nx*off, p[1]+ny*off)); b = node_at((p[0]-nx*off, p[1]-ny*off))
    if a is None or b is None:
        issues.append(('SIDE', p)); continue
    adj[a].add(b); adj[b].add(a)

def reach(s):
    seen = {s}; st = [s]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); st.append(y)
    return seen

print('door issues', issues)
for u in range(4):
    un = [i for i, (k, uu, g, lab) in enumerate(nodes) if k == 'space' and uu == u]
    done = False
    for d in lay['doors']:
        if d['kind'] != 'entrance':
            continue
        p = d['at']; dirv, t = wall_dir(p)
        if not dirv: continue
        nx, ny = -dirv[1], dirv[0]; off = t/2+0.08
        a = node_at((p[0]+nx*off, p[1]+ny*off)); b = node_at((p[0]-nx*off, p[1]-ny*off))
        if {a, b} & set(un):
            r = reach(a) | reach(b)
            miss = [nodes[i][3] for i in un if i not in r]
            pub = any((nodes[i][0]=='core') or (nodes[i][0]=='space' and nodes[i][1] is None) for i in r)
            print(f'unit {u}: missing={miss} public={pub}')
            done = True; break
    if not done:
        print(f'unit {u}: NO ENTRANCE')
