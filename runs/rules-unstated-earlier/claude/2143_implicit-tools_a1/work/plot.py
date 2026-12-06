import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from inp import D
from shapely.geometry import LineString,Polygon
L=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(14,14))
x,y=zip(*D['outline']); ax.fill(x,y,fc='#eee',ec='k')
for c in D['cores']:
    x,y=zip(*c['polygon']); ax.fill(x,y,fc={'staircase':'#f99','elevator':'#99f','shaft':'#999'}[c['type']])
for w in L['walls']:
    ln=LineString(w['path'])
    if w['thickness']>0:
        g=ln.buffer(w['thickness']/2,cap_style=2,join_style=2); x,y=g.exterior.xy; ax.fill(x,y,fc='k')
    else: x,y=ln.xy; ax.plot(x,y,'k:')
for l in L['labels']: ax.text(*l['at'],f"{l['type']}{l.get('unit','')}",fontsize=7,ha='center',color='b')
for d in L['doors']: ax.plot(*d['at'],'o',color='r' if d['kind']=='entrance' else 'g')
ax.set_aspect('equal'); plt.savefig('plot.png',dpi=80)
