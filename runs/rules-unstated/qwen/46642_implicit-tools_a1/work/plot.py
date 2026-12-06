import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon
from matplotlib.patches import Polygon as MPoly
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
fig, ax = plt.subplots(figsize=(14,14))
xs, ys = outline.exterior.xy
ax.plot(xs, ys, 'k-', lw=2)
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        poly = Polygon(p['exterior'], p.get('holes', []))
    else:
        poly = Polygon(p)
    xs, ys = poly.exterior.xy
    ax.plot(xs, ys, 'r-', lw=2)
    for h in poly.interiors:
        hx, hy = h.xy
        ax.plot(hx, hy, 'r--', lw=1)
    cx, cy = poly.representative_point().xy
    ax.text(cx[0], cy[0], c['type'], color='red', fontsize=8, ha='center')
ax.set_aspect('equal')
ax.grid(True, which='both', alpha=0.3)
ax.set_xticks(range(0,38,1))
ax.set_yticks(range(0,36,1))
ax.tick_params(labelsize=6)
plt.tight_layout()
plt.savefig('/home/agent/work/plate.png', dpi=110)
print('saved')
