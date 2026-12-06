import json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import Polygon, LineString
from tr import d, toL
L=json.load(open('layout.json'))
fig,ax=plt.subplots(figsize=(22,8))
def pl(g,**k):
    xs,ys=zip(*[toL(p) for p in g]); ax.plot(xs,ys,**k)
o=d['outline']; pl(o+[o[0]],color='k')
for c in d['cores']:
    p=c['polygon']; xs,ys=zip(*[toL(q) for q in p]); ax.fill(xs,ys,color='grey')
for w in L['walls']:
    pl(w['path'],color='r' if w['thickness']>0 else 'c',lw=max(w['thickness']*20,0.8))
for l in L['labels']:
    x,y=toL(l['at']); ax.text(x,y,f"{l['type'][:4]}{l.get('unit','')}",fontsize=8,ha='center')
for dr in L['doors']:
    x,y=toL(dr['at']); ax.plot(x,y,'go' if dr['kind']=='room' else 'bs')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=70,bbox_inches='tight')
