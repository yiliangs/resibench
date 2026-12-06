import sys
sys.argv=['plan']+sys.argv[1:]
import plan as PL
from build import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import LineString, Polygon
fig,ax=plt.subplots(figsize=(30,8))
x,y=OUTL.exterior.xy; ax.plot(x,y,'k')
x,y=OUTL.buffer(-F,join_style=2).exterior.xy; ax.plot(x,y,'k',lw=.5)
for co in D['cores']:
    p=Polygon([toL(q) for q in co['polygon']]); x,y=p.exterior.xy; ax.fill(x,y,color='gray')
for p,t in PL.walls:
    if t==0: xs,ys=zip(*p); ax.plot(xs,ys,'b--',lw=.8)
    else:
        g=LineString(p).buffer(t/2,cap_style=2,join_style=2); x,y=g.exterior.xy; ax.fill(x,y,color='k')
for p,t,u in PL.labels: ax.text(p[0],p[1],f'{t[:4]}{"" if u is None else u}',fontsize=7,ha='center')
for p,w,k in PL.doors: ax.plot(*p,'o',color='r' if k=='entrance' else 'g',ms=5)
ax.set_aspect('equal'); plt.tight_layout(); plt.savefig('plan.png',dpi=70)
