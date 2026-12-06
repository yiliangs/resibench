import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('layout.json'))
P=Polygon(d['outline'])
inner=P.buffer(-o['facade'],join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
ws=[]
for wl in o['walls']:
    t=max(wl['thickness'],0.01)
    ws.append(LineString(wl['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(ws)
free=inner.difference(WU).difference(cores)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
fig,ax=plt.subplots(figsize=(14,14))
for p in polys: ax.fill(*p.exterior.xy,color='#ddeeff',ec='k',lw=0.5)
for c in d['cores']: ax.fill(*Polygon(c['polygon']).exterior.xy,color='orange')
ax.plot(*P.exterior.xy,'b-')
used=set()
for lb in o['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); a=polys[i].area
    tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
    ax.text(*lb['at'],f"{lb['type'][:4]}{lb.get('unit','')}\n{a:.1f}",fontsize=7,ha='center')
    print(lb.get('unit'),lb['type'],round(a,2))
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('unlabeled',round(p.area,3),p.centroid)
for dr in o['doors']:
    ax.plot(*dr['at'],'r^' if dr['kind']=='entrance' else 'g.')
print(tot)
cov=(sum(polys[i].area for i in used)+WU.intersection(P).union(cores).area+ (P.area-inner.area))
print('cov approx',cov/P.area)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
lab={}
for lb in o['labels']:
    for i,p in enumerate(polys):
        if p.contains(Point(lb['at'])): lab[i]=f"{lb['type']}{lb.get('unit','')}"
for dr in o['doors']:
    pt=Point(dr['at'])
    near=[lab.get(i,'?') for i,p in enumerate(polys) if p.distance(pt)<0.2]
    nc=[c['type'] for c in d['cores'] if Polygon(c['polygon']).distance(pt)<0.2]
    print(dr['kind'],near,nc)
