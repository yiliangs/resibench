import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString
from geo import O,C
d=json.load(open('layout.json'))
f,ax=plt.subplots(figsize=(10,10))
x,y=Polygon(O).exterior.xy; ax.plot(x,y,'k')
for v in C.values(): x,y=Polygon(v).exterior.xy; ax.fill(x,y,'gray')
for w in d['walls']:
    p=LineString(w['path']).buffer(max(w['thickness']/2,0.01),cap_style=2,join_style=2); x,y=p.exterior.xy; ax.fill(x,y,'b')
for l in d['labels']: ax.text(*l['at'],f"{l['type'][:4]}{l.get('unit','')}",fontsize=8)
for dd in d['doors']: ax.plot(*dd['at'],'ro')
ax.set_aspect('equal'); plt.savefig('p.png',dpi=80)
