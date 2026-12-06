import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geom import *
import sys

ang = float(sys.argv[1]); ox=float(sys.argv[2]); oy=float(sys.argv[3]); name=sys.argv[4]
xlim=(float(sys.argv[5]),float(sys.argv[6])); ylim=(float(sys.argv[7]),float(sys.argv[8]))
origin=(ox,oy); a=math.radians(ang)
fig, ax = plt.subplots(figsize=(18,12))
o = R(OUT, a, origin)
xs, ys = o.exterior.xy
ax.plot(xs, ys, 'k-', lw=1.5)
ii = R(INNER, a, origin)
ix, iy = ii.exterior.xy
ax.plot(ix, iy, 'b-', lw=0.8)
for i,c in enumerate(CORES):
    cc = R(c, a, origin)
    x,y = cc.exterior.xy
    ax.fill(x,y, color='0.6'); ax.plot(x,y,'r-',lw=1)
    for h in cc.interiors:
        hx,hy = h.xy; ax.plot(hx,hy,'r-',lw=1)
    ax.text(cc.centroid.x, cc.centroid.y, str(i), color='r', fontsize=14, ha='center')
ax.set_aspect('equal'); ax.grid(True, lw=0.3)
ax.set_xticks(np.arange(-20,60,1)); ax.set_yticks(np.arange(-20,60,1))
ax.set_xlim(*xlim); ax.set_ylim(*ylim)
ax.tick_params(labelsize=7)
plt.savefig('/home/agent/work/%s.png'%name, dpi=110, bbox_inches='tight')
