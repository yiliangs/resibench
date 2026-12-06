import json,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geo import *
from shapely.ops import unary_union
from shapely.affinity import rotate
o=json.load(open('layout.json'))
G=Polygon(d['outline']); f=o['facade']
band=G.difference(G.buffer(-f,join_style=2))
WU=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.01)/2,cap_style=2,join_style=2) for w in o['walls']])
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
free=G.difference(band).difference(WU).difference(cores)
fig,ax=plt.subplots(figsize=(36,11))
def T(g): return rotate(g,-ang,origin=(0,0),use_radians=True)
cols={'living':'#f6d','kitchen':'#fa6','bedroom':'#9cf','bathroom':'#6dd','corridor':'#ddd','storeroom':'#bb9','balcony':'#9e9'}
ax.plot(*T(G).exterior.xy,'k')
for p in free.geoms:
    ls=[l for l in o['labels'] if p.contains(Point(l['at']))]
    c=cols[ls[0]['type']] if ls else 'red'
    if ls and 'unit' not in ls[0]: c='#888'
    q=T(p); ax.fill(*q.exterior.xy,color=c,ec='k',lw=0.5)
    if ls: ax.text(q.centroid.x,q.centroid.y,f"{ls[0]['type'][:4]}{ls[0].get('unit','')}\n{p.area:.1f}",fontsize=9,ha='center',va='center')
for p in getattr(cores,'geoms',[cores]): ax.fill(*T(p).exterior.xy,color='orange')
for dd in o['doors']:
    p=T(Point(dd['at'])); ax.plot(p.x,p.y,'o',color='red' if dd['kind']=='entrance' else 'blue',ms=6)
ax.set_aspect('equal'); plt.tight_layout(); plt.savefig('plan.png',dpi=55)
