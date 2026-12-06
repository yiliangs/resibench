import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString,Point
d=json.load(open('in.json')); o=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(14,14)); ax.set_aspect('equal')
x,y=Polygon(d['outline']).exterior.xy; ax.plot(x,y,'k')
for c in d['cores']:
    x,y=Polygon(c['polygon']).exterior.xy; ax.fill(x,y,color='grey')
for w in o['walls']:
    g=LineString(w['path']).buffer(max(w['thickness']/2,0.01),cap_style=2,join_style=2); x,y=g.exterior.xy; ax.fill(x,y,color='k' if w['thickness'] else 'c')
for l in o['labels']: ax.text(*l['at'],f"{l['type'][:4]}{l.get('unit','')}",fontsize=7,ha='center')
for dd in o['doors']: ax.plot(*dd['at'],'ro' if dd['kind']=='entrance' else 'go',ms=4)
plt.savefig('plan.png',dpi=80)
