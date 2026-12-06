import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString
d=json.load(open('in.json')); o=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(12,12)); ax.set_aspect('equal')
x,y=Polygon(d['outline']).exterior.xy; ax.plot(x,y,'k')
for k in d['cores']:
    x,y=Polygon(k['polygon']).exterior.xy; ax.fill(x,y,'grey')
for w in o['walls']:
    p=LineString(w['path']).buffer(max(w['thickness'],0.02)/2,cap_style=2,join_style=2)
    x,y=p.exterior.xy; ax.fill(x,y,'k' if w['thickness']>0 else 'r')
for l in o['labels']: ax.text(*l['at'],f"{l['type'][:4]}{l.get('unit','')}",fontsize=7,ha='center')
for dr in o['doors']: ax.plot(*dr['at'],'o',color='g' if dr['kind']=='room' else 'b',ms=5)
plt.savefig('plan.png',dpi=80)
