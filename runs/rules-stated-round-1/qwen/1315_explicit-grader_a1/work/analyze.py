import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
out = Polygon(d['outline'])
print('outline valid', out.is_valid, 'area', out.area, 'plate', d['plate_area'])
cores = [Polygon(c['polygon']) for c in d['cores']]
for i, c in enumerate(cores):
    print('core', i, d['cores'][i]['type'], 'area', round(c.area, 2), 'bounds', c.bounds, 'valid', c.is_valid)
print('core total', sum(c.area for c in cores))
print('outline minus cores', out.difference(unary_union(cores)).area)

# edge direction histogram mod 90, weighted by length
edges = []
pts = list(out.exterior.coords)
for a, b in zip(pts[:-1], pts[1:]):
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
total = sum(e[0] for e in edges)
print('total outline length', round(total, 1))
# cluster: for each candidate angle, weight of edges within 5 deg mod 90
def dist90(a, b):
    d = abs(a-b) % 90
    return min(d, 90-d)
cands = sorted(set(round(e[1], 1) for e in edges))
best = []
for c in cands:
    w = sum(L for L, ang, _, _ in edges if dist90(ang, c) <= 5)
    best.append((w, c))
best.sort(reverse=True)
print('top direction clusters (weight, angle mod90):')
for w, c in best[:12]:
    print(round(w, 1), round(w/total*100, 1), '%', c)
print('long edges:')
for L, ang, a, b in sorted(edges, reverse=True)[:25]:
    print(round(L, 2), round(ang, 2), a, b)

# plot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(14, 14))
ax.plot(*out.exterior.xy, 'k-', lw=1)
for c in cores:
    ax.fill(*c.exterior.xy, 'gray', alpha=0.6)
ax.set_aspect('equal')
ax.grid(True, lw=0.3)
ax.set_xticks(range(0, 40, 2)); ax.set_yticks(range(0, 39, 2))
ax.tick_params(labelsize=7)
fig.savefig('/home/agent/work/outline.png', dpi=110, bbox_inches='tight')
print('saved plot')
