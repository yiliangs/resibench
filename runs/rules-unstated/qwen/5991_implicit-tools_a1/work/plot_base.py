import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geom import OUTLINE, CORES, DATA

fig, ax = plt.subplots(figsize=(14, 13))
x, y = OUTLINE.exterior.xy
ax.plot(x, y, 'k-', lw=1.5)
for i, (cx, cy) in enumerate(OUTLINE.exterior.coords):
    ax.annotate(str(i), (cx, cy), fontsize=6, color='blue')
for c, col in zip(CORES, ['red', 'red', 'orange', 'orange']):
    xx, yy = c.exterior.xy
    ax.fill(xx, yy, color=col, alpha=0.5)
ax.set_xticks(range(0, 43, 2))
ax.set_yticks(range(0, 40, 2))
ax.grid(True, lw=0.3, alpha=0.5)
ax.set_aspect('equal')
plt.tight_layout()
plt.savefig('/home/agent/work/base.png', dpi=110)
print('ok')
