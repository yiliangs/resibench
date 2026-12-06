import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString
from geo import d
L=json.load(open('layout.json')); fig,ax=plt.subplots(figsize=(16,9))
x,y=Polygon(d['outline']).exterior.xy; ax.plot(x,y,'k')
for c in d['cores']: x,y=Polygon(c).exterior.xy; ax.fill(x,y,'grey')
for w in L['walls']:
    if w['thickness']>0:
        g=LineString(w['path']).buffer(w['thickness']/2,cap_style=2); x,y=g.exterior.xy; ax.fill(x,y,'k')
    else: x,y=zip(*w['path']); ax.plot(x,y,'b:')
for l in L['labels']: ax.text(*l['at'],f"{l['type'][:4]}{l.get('unit','')}",fontsize=7,ha='center')
for dd in L['doors']: ax.plot(*dd['at'],'ro' if dd['kind']=='entrance' else 'g.')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=90)
