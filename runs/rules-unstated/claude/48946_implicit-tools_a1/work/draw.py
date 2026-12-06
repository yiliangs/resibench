import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from geo import *
from shapely.geometry import Polygon,LineString
out=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(16,9))
def P(g,**k):
    xs,ys=zip(*[to_local(p) for p in g.exterior.coords]); ax.fill(xs,ys,**k)
P(Polygon(O),fc='#ddd'); P(Polygon(O).buffer(-0.3,join_style=2),fc='white')
for c in d['cores']: P(Polygon(c['polygon']),fc='#888')
for w in out['walls']:
    if w['thickness']>0: P(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2),fc='k')
    else:
        xs,ys=zip(*[to_local(p) for p in w['path']]); ax.plot(xs,ys,'b:',lw=1)
for l in out['labels']:
    x,y=to_local(l['at']); ax.text(x,y,f"{l['type'][:4]}{l.get('unit','')}",ha='center',fontsize=8)
for dr in out['doors']:
    x,y=to_local(dr['at']); ax.plot(x,y,'o',color='r' if dr['kind']=='entrance' else 'g',ms=6)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80,bbox_inches='tight')
