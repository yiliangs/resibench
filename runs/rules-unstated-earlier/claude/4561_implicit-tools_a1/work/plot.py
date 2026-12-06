import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
from geo import outline, cores
lay=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(22,14))
O=Polygon(outline); band=O.difference(O.buffer(-lay['facade'],join_style=2))
def fill(g,c):
    for p in (g.geoms if hasattr(g,'geoms') else [g]): ax.fill(*p.exterior.xy,color=c)
fill(band,'k')
for w in lay['walls']:
    ls=LineString(w['path'])
    if w['thickness']==0: ax.plot(*ls.xy,'r:')
    else: fill(ls.buffer(w['thickness']/2,cap_style=2,join_style=2),'gray')
for c in cores: ax.fill(*Polygon(c['polygon']).exterior.xy,color='orange',alpha=.6)
for l in lay['labels']: ax.text(*l['at'],f"{l['type'][:4]}{l.get('unit','P')}",fontsize=8,ha='center')
for d in lay['doors']: ax.plot(*d['at'],'go' if d['kind']=='room' else 'bs',ms=6)
ax.set_aspect('equal'); plt.savefig('plot.png',dpi=60,bbox_inches='tight')
