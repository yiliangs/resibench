from geo import *
from shapely.geometry import Polygon
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,16))
o=[L(p) for p in d['outline']]
ax.plot(*zip(*(o+[o[0]])),'k-')
for cr in d['cores']:
    P=[L(p) for p in cr['polygon']]
    poly=Polygon(P)
    print(cr['type'], [tuple(round(v,2) for v in p) for p in P], round(poly.area,2))
    ax.fill(*zip(*P), color={'shaft':'gray','staircase':'orange','elevator':'red'}[cr['type']])
ax.set_aspect('equal'); ax.grid(True); ax.set_xticks(range(0,17)); ax.set_yticks(range(0,37))
plt.savefig('base.png',dpi=60)
