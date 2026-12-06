from rot import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon
import numpy as np,sys
FAC=0.4
O=Polygon([toL(p) for p in D['outline']]);I=O.buffer(-FAC,join_style=2)
u0,u1,v0,v1=map(float,sys.argv[1:5])
fig,ax=plt.subplots(figsize=((u1-u0)*0.9,(v1-v0)*0.9))
ax.plot(*O.exterior.xy,'k');ax.plot(*I.exterior.xy,'k--')
for cc in D['cores']:
  q=[toL(p) for p in core_ext(cc['polygon'])]
  ax.fill(*zip(*q),alpha=.5,color={'staircase':'r','elevator':'b','shaft':'g'}[cc['type']])
for x,y in I.exterior.coords: ax.annotate(f'{x:.2f},{y:.2f}',(x,y),fontsize=7)
ax.set_xlim(u0,u1);ax.set_ylim(v0,v1);ax.set_aspect('equal')
ax.set_xticks(np.arange(u0,u1,0.5));ax.set_yticks(np.arange(v0,v1,0.5));ax.grid(True,lw=.3)
plt.xticks(fontsize=6,rotation=90);plt.yticks(fontsize=6)
plt.savefig(sys.argv[5],dpi=70,bbox_inches='tight')
