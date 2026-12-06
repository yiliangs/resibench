import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from inp import d
o=json.load(open('layout.json'))
P=Polygon(d['outline']); F=o['facade']
inner=P.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
ws=[];zs=[]
for w in o['walls']:
    ls=LineString(w['path'])
    if w['thickness']==0: zs.append(ls.buffer(0.002,cap_style=2))
    else: ws.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
walls=unary_union(ws)
free=inner.difference(walls).difference(cores).difference(unary_union(zs))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
from collections import defaultdict
ua=defaultdict(float); used=set(); cov=0
fig,ax=plt.subplots(figsize=(16,12))
for g in parts:
    labs=[l for l in o['labels'] if g.contains(Point(l['at']))]
    if g.area>0.05: 
        x,y=g.exterior.xy; ax.fill(x,y,alpha=0.4 if labs else 0.9,color=None if labs else 'red')
    if not labs:
        if g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
        continue
    if len(labs)>1: print('multi',labs)
    l=labs[0]; cov+=g.area
    ua[l.get('unit')]+=g.area
    print(l.get('unit'),l['type'],round(g.area,2))
    ax.text(*g.representative_point().coords[0],f"{l['type'][:4]}{l.get('unit','')}\n{g.area:.1f}",fontsize=7)
for l in o['labels']:
    if not any(g.contains(Point(l['at'])) for g in parts): print('label in wall',l)
print({k:round(v,1) for k,v in ua.items()})
tot=cov+walls.union(cores).union(P.difference(inner)).intersection(P).area
print('coverage',tot/P.area)
x,y=P.exterior.xy; ax.plot(x,y,'k')
for g in [walls,cores]:
    for q in (g.geoms if hasattr(g,'geoms') else [g]): ax.fill(*q.exterior.xy,color='gray')
for dd in o['doors']: ax.plot(*dd['at'],'o',color='blue' if dd['kind']=='room' else 'green')
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
