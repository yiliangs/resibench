import json, math
from collections import defaultdict
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import generate as G, design as D
from geom import OUT, INNER, CORES, DATA, R

cells = G.cells
# room convention check
lab = defaultdict(lambda: defaultdict(int))
for l in G.labels:
    if 'unit' in l: lab[l['unit']][l['type']] += 1
print('--- room convention ---')
for u in range(6):
    t = lab[u]
    rooms = t['living'] + t['bedroom'] + 0.5*t['kitchen']
    print('unit', u, 'rooms', rooms, 'target', DATA['programme'][u]['rooms'], dict(t))

# adjacency graph from segs (doors + open)
adj = defaultdict(set)
for ln, t, i, j in G.segs:
    if j < 0: continue
    if t == 0:
        adj[i].add(j); adj[j].add(i)
doorpairs = set()
for d in G.doors:
    i, j = d['_i'], d['_j']
    adj[i].add(j); adj[j].add(i); doorpairs.add((i, j))
print('--- connectivity ---')
for u in range(6):
    idxs = [i for i, c in enumerate(cells) if c[0] == u]
    halls = [i for i in idxs if cells[i][1] == 'corridor']
    # BFS from halls within unit
    seen = set(halls); stack = list(halls)
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y in idxs and y not in seen:
                seen.add(y); stack.append(y)
    missing = [cells[i][1] for i in idxs if i not in seen]
    ent = [d for d in G.doors if d['kind'] == 'entrance' and (d['_i'] in idxs or d['_j'] in idxs)]
    print('unit', u, 'unreachable', missing, 'entrance doors', len(ent))
# public connectivity to cores
pub = [i for i, c in enumerate(cells) if c[0] is None and c[1] == 'corridor']
seen = set(pub[:1]); stack = list(pub[:1])
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y in pub and y not in seen: seen.add(y); stack.append(y)
print('public cells', len(pub), 'connected', len(seen))

# doors on walls?
wallbands = unary_union([LineString(w['path']).buffer(w['thickness']/2+0.01, cap_style=1) for w in G.wall_paths])
bad = [d for d in G.doors if not wallbands.contains(Point(d['at']))]
print('doors not on wall:', len(bad))
# labels clear of walls?
solid = G.solid
badl = [l for l in G.labels if solid.contains(Point(l['at']))]
print('labels in solid:', len(badl))
print('max wall thickness', max(w['thickness'] for w in G.wall_paths))
print('n doors', len(G.doors), 'entrance', sum(1 for d in G.doors if d['kind']=='entrance'))

# ---- render ----
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
fig, ax = plt.subplots(figsize=(18, 16))
ox, oy = OUT.exterior.xy; ax.plot(ox, oy, 'k-', lw=2)
for w in G.wall_paths:
    xs, ys = zip(*w['path']); ax.plot(xs, ys, '-', color='0.2', lw=max(1, w['thickness']*18))
for w in G.zero_paths:
    xs, ys = zip(*w['path']); ax.plot(xs, ys, '-', color='0.5', lw=0.6, ls=':')
for c in CORES:
    cx, cy = c.exterior.xy; ax.fill(cx, cy, color='0.75'); ax.plot(cx, cy, 'r-', lw=1)
cols = {0:'#f4a', 1:'#fa0', 2:'#0a6', 3:'#08f', 4:'#a4f', 5:'#f44'}
for g, (a, u, t) in zip(G.free, G.region_area):
    if u is None:
        col = '#dde'
    else:
        col = cols[u]
    xs, ys = g.exterior.xy
    ax.fill(xs, ys, color=col, alpha=0.25)
    rp = g.representative_point()
    ax.text(rp.x, rp.y, ('%s' % t[:4]) + ('' if u is None else str(u)), fontsize=6, ha='center', color=col if u is not None else '0.3')
for d in G.doors:
    ax.plot(d['at'][0], d['at'][1], 'o', ms=3, color='g' if d['kind']=='entrance' else 'b')
ax.set_aspect('equal'); ax.grid(True, lw=0.2)
plt.savefig('/home/agent/work/layout.png', dpi=110, bbox_inches='tight')
print('rendered')
