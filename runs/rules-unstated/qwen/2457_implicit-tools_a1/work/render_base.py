import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from geom import *

o = fwd_poly(OUTLINE)
fig, ax = plt.subplots(figsize=(16, 13))
ax.add_patch(MPoly(list(o.exterior.coords), closed=True, fill=False, ec='k', lw=2))
inner = o.buffer(-0.3)
for g in ([inner] if inner.geom_type == 'Polygon' else inner.geoms):
    ax.add_patch(MPoly(list(g.exterior.coords), closed=True, fill=False, ec='0.6', lw=1, ls='--'))
for i, c in enumerate(CORES):
    rc = fwd_poly(c)
    ax.add_patch(MPoly(list(rc.exterior.coords), closed=True, fc='#ffb3b3', ec='r', lw=1))
    for h in rc.interiors:
        ax.add_patch(MPoly(list(h.coords), closed=True, fc='w', ec='r', lw=1))
    cx, cy = rc.centroid.x, rc.centroid.y
    ax.text(cx, cy, str(i), ha='center', va='center', fontsize=9, color='r')
ax.set_xticks(np.arange(6, 33, 1))
ax.set_yticks(np.arange(-6, 16, 1))
ax.grid(True, which='both', lw=0.3, color='0.85')
ax.set_aspect('equal')
ax.set_xlim(5, 33)
ax.set_ylim(-7, 16)
fig.savefig('/home/agent/work/base.png', dpi=110, bbox_inches='tight')
print('facade band area', o.area - inner.area)
print('core total', sum(c.area for c in CORES))
