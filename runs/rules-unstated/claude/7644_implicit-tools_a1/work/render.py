import sys
from lib import *
import layout as LY
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(30,11))
def pp(g,**k):
    if g.geom_type=='Polygon': gs=[g]
    else: gs=list(g.geoms)
    for q in gs:
        x,y=q.exterior.xy; ax.fill(x,y,**k)
ax.plot(*OL.exterior.xy,'k-',lw=.8); ax.plot(*INN.exterior.xy,'k-',lw=.8)
for c in CORES: pp(c,color='r',alpha=.5)
for p,t in LY.W:
    for seg in clipw(p):
        if t>0: pp(LineString(seg).buffer(t/2,cap_style=2,join_style=2),color='k')
        else:
            xs,ys=zip(*seg); ax.plot(xs,ys,'b--',lw=1)
for (pt,t,u) in LY.L:
    ax.text(pt[0],pt[1],f'{t[:4]}{u}',fontsize=9,ha='center')
for (pt,w,k) in LY.D:
    ax.plot(pt[0],pt[1],'o',color='g' if k=='room' else 'm',ms=6)
ax.set_aspect('equal'); ax.set_xticks(range(-16,40)); ax.set_yticks(range(21,40)); ax.grid(alpha=.3)
plt.savefig(sys.argv[1] if len(sys.argv)>1 else 'r.png',dpi=55,bbox_inches='tight')
