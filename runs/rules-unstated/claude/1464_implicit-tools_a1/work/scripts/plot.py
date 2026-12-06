import json,sys
sys.path.insert(0,'scripts')
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString
from local import d, toL
L=json.load(open('local_layout.json'))
fig,ax=plt.subplots(figsize=(40,9))
O=Polygon([toL(p) for p in d['outline']])
ax.plot(*O.exterior.xy,'k-')
x,y=O.buffer(-0.25,join_style=2).exterior.xy; ax.plot(x,y,'k-',lw=0.5)
for c in d['cores']:
    P=Polygon([toL(p) for p in c['polygon']]); ax.fill(*P.exterior.xy,color='orange' if c['type']=='shaft' else 'lightblue')
for pts,t in L['walls']:
    if t==0: ax.plot(*zip(*pts),'g--',lw=1); continue
    g=LineString(pts).buffer(t/2,cap_style=2,join_style=2)
    ax.fill(*g.exterior.xy,color='gray')
for p,typ,u in L['labels']:
    ax.text(p[0],p[1],f'{typ[:4]}\n{u}',ha='center',va='center',fontsize=9)
for p,w,k in L['doors']:
    ax.plot(p[0],p[1],'ro' if k=='entrance' else 'bs',ms=6)
ax.set_aspect('equal'); ax.set_xlim(-0.5,63.5); ax.set_ylim(-0.5,13.7)
ax.set_xticks(range(0,64,1)); ax.grid(lw=0.2)
plt.savefig(sys.argv[1] if len(sys.argv)>1 else 'plan.png',dpi=50,bbox_inches='tight')
