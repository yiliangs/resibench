import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geom import *
import sys

ang = float(sys.argv[1]) if len(sys.argv)>1 else 0.0
origin = (12.85, 0.0)
fig, ax = plt.subplots(figsize=(16,14))
o = R(OUT, math.radians(ang), origin)
xs, ys = o.exterior.xy
ax.plot(xs, ys, 'k-', lw=1.5)
ix, iy = R(INNER, math.radians(ang), origin).exterior.xy
ax.plot(ix, iy, 'b-', lw=0.8)
for i,c in enumerate(CORES):
    cc = R(c, math.radians(ang), origin)
    x,y = cc.exterior.xy
    ax.fill(x,y, color='0.6')
    ax.plot(x,y,'r-',lw=1)
    for h in cc.interiors:
        hx,hy = h.xy; ax.plot(hx,hy,'r-',lw=1)
    cx,cy = cc.centroid.x, cc.centroid.y
    ax.text(cx,cy,str(i),color='r',fontsize=12,ha='center')
    print(i, DATA['cores'][i]['type'], [tuple(round(v,2) for v in p) for p in cc.exterior.coords])
ax.set_aspect('equal')
ax.grid(True, which='both', lw=0.3)
ax.set_xticks(np.arange(-10,60,1)); ax.set_yticks(np.arange(-10,60,1))
ax.tick_params(labelsize=6)
print('rot bounds', o.bounds)
plt.savefig('/home/agent/work/plan_%s.png'%sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/plan_0.png', dpi=110, bbox_inches='tight')
