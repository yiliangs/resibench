import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString
o=json.load(open('layout.json')); d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
fig,ax=plt.subplots(figsize=(16,14)); O=Polygon(d['outline'])
ax.plot(*O.exterior.xy,'k'); ax.plot(*O.buffer(-0.3,join_style=2).exterior.xy,'k')
for c in d['cores']: ax.fill(*Polygon(c['polygon']).exterior.xy,color='gray')
for w in o['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: ax.fill(*ls.buffer(w['thickness']/2,cap_style=2,join_style=2).exterior.xy,color='k')
    else: ax.plot(*ls.xy,'b--')
for l in o['labels']: ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=8,ha='center')
for dr in o['doors']: ax.plot(*dr['at'],'o',color='r' if dr['kind']=='entrance' else 'g')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=70)
