import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import Polygon
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
def poly(p):
    if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
outline = poly(inp['outline'])
cores = [poly(c['polygon']) for c in inp['cores']]

fig, ax = plt.subplots(figsize=(8, 16))
xo, yo = outline.exterior.xy
ax.plot(xo, yo, 'k-', lw=2)
for c, g in zip(inp['cores'], cores):
    col = 'red' if c['type']=='staircase' else 'blue'
    xe, ye = g.exterior.xy
    ax.fill(xe, ye, col, alpha=0.4)
    for h in g.interiors:
        hx, hy = h.xy
        ax.fill(hx, hy, 'white')
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
ax.set_xticks(range(0,19))
ax.set_yticks(range(0,45,2))
plt.tight_layout()
plt.savefig('/home/agent/work/geom.png', dpi=90)
print('saved')
