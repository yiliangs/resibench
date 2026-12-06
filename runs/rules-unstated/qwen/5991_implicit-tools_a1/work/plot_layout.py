import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Point, LineString
import geom
from geom import OUTLINE, CORES

L = json.load(open('/home/agent/work/layout.json'))
comps, solid = geom.compute(L)
hit = {}
for li, l in enumerate(L['labels']):
    for i, c in enumerate(comps):
        if c.contains(Point(l['at'])):
            hit[i] = l
cols = {0: '#f4a259', 1: '#5b8e7d', 2: '#7fb3d5', 3: '#bc6c25', None: '#d9d9d9'}
fig, ax = plt.subplots(figsize=(15, 14))
for i, c in enumerate(comps):
    l = hit.get(i)
    col = cols[l.get('unit')] if l else '#ff00ff'
    if l and l['type'] == 'balcony':
        col = '#e8e4c9'
    x, y = c.exterior.xy
    ax.fill(x, y, color=col, alpha=0.85, ec='k', lw=0.4)
    if l:
        ax.annotate(l['type'][:4] + ('' if l.get('unit') is None else str(l['unit'])), l['at'], fontsize=6, ha='center')
for c in CORES:
    x, y = c.exterior.xy
    ax.fill(x, y, color='#888888', ec='k', lw=0.6)
for w in L['walls']:
    ls = LineString(w['path'])
    x, y = ls.xy
    ax.plot(x, y, 'k-', lw=max(0.4, w['thickness'] * 4))
for d in L['doors']:
    ax.plot(*d['at'], 'r+', ms=6)
x, y = OUTLINE.exterior.xy
ax.plot(x, y, 'b-', lw=1)
ax.set_aspect('equal')
ax.grid(True, lw=0.2, alpha=0.4)
plt.tight_layout()
plt.savefig('/home/agent/work/plan.png', dpi=110)
# door corner distance check
for di, d in enumerate(L['doors']):
    p = Point(d['at'])
    for w in L['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) < 0.02:
            t = ls.project(p)
            if min(t, ls.length - t) < d['width'] / 2 + 0.05:
                print('DOOR NEAR WALL END', di, d, round(min(t, ls.length - t), 2))
print('plot ok')
