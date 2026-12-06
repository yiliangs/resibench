import json,sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'.'); from frame import *
from shapely.geometry import Polygon, LineString
L=json.load(open('layout.json'))
def tl(p): return toL(p)
fig,ax=plt.subplots(figsize=(30,7))
O=[tl(p) for p in d['outline']]; ax.fill(*zip(*O),fc='none',ec='k')
for c in d['cores']: ax.fill(*zip(*[tl(p) for p in c['polygon']]),fc='gray')
for w in L['walls']:
    g=LineString([tl(p) for p in w['path']])
    if w['thickness']>0: ax.fill(*g.buffer(w['thickness']/2,cap_style=2).exterior.xy,fc='k')
    else: ax.plot(*g.xy,'c--')
for l in L['labels']:
    p=tl(l['at']); ax.text(p[0],p[1],f"{l['type'][:4]}{l.get('unit','')}",fontsize=8,ha='center')
for dd in L['doors']:
    p=tl(dd['at']); ax.plot(p[0],p[1],'ro' if dd['kind']=='room' else 'g^')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=60,bbox_inches='tight')
