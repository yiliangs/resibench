import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from shapely.geometry import Polygon,LineString
exec(open('gen.py').read().split('# check')[0])
d=json.load(open('/home/agent/work/layout.json'))
fig,ax=plt.subplots(figsize=(10,10))
x,y=Polygon(O).exterior.xy;ax.plot(x,y,'k')
x,y=Polygon(O).buffer(-0.3,join_style=2).exterior.xy;ax.plot(x,y,'k')
x,y=Polygon(CORE).exterior.xy;ax.fill(x,y,'gray')
for w in d['walls']:
    g=LineString(w['path']).buffer(max(w['thickness'],0.01)/2,cap_style=2,join_style=2);x,y=g.exterior.xy;ax.fill(x,y,'k' if w['thickness'] else 'c')
for l in d['labels']: ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=8)
for dd in d['doors']: ax.plot(*dd['at'],'ro' if dd['kind']=='entrance' else 'go')
ax.set_aspect('equal');plt.savefig('p.png',dpi=80)
