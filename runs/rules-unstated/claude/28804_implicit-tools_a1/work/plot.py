import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString,Point
exec(open('gen.py').read().split('# local layout')[0])
d=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(10,10))
x,y=Polygon(O).exterior.xy;ax.plot(x,y,'k')
x,y=Polygon(O).buffer(-d['facade'],join_style=2).exterior.xy;ax.plot(x,y,'k')
x,y=Polygon(C).exterior.xy;ax.fill(x,y,'gray')
for w in d['walls']:
    p=LineString(w['path'])
    if w['thickness']>0: x,y=p.buffer(w['thickness']/2,cap_style=2,join_style=2).exterior.xy;ax.fill(x,y,'k')
    else: x,y=p.xy;ax.plot(x,y,'b--')
for l in d['labels']: ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=8,ha='center')
for dd in d['doors']: ax.plot(*dd['at'],'ro')
ax.set_aspect('equal');plt.savefig('p.png',dpi=80)
