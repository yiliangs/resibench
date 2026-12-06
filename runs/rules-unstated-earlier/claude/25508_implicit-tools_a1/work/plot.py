import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from shapely.geometry import LineString,Polygon
from geo import O,S,ST
d=json.load(open('layout.json'));f,ax=plt.subplots(figsize=(10,11))
for P in [O,S,ST]: x,y=Polygon(P).exterior.xy; ax.plot(x,y,'k')
for w in d['walls']:
  g=LineString(w['path']).buffer(max(w['thickness'],0.02)/2,cap_style=3)
  ax.fill(*g.exterior.xy,color='gray' if w['thickness'] else 'orange')
for l in d['labels']: ax.text(*l['at'],f"{l['type']}{l.get('unit','')}",fontsize=7,ha='center')
for o in d['doors']: ax.plot(*o['at'],'ro')
ax.set_aspect('equal');plt.savefig('p.png',dpi=80)
