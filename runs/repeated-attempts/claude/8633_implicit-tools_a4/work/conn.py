import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import D
L=json.load(open('layout.json'))
O=Polygon(D['outline']); inner=O.buffer(-0.3,join_style=2)
cores=[Polygon(c['polygon']) for c in D['cores']]
ws=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
free=inner.difference(unary_union(ws+cores))
pcs=list(free.geoms)
names={}
for i,lb in enumerate(L['labels']):
    for j,p in enumerate(pcs):
        if p.contains(Point(lb['at'])): names[j]=f"{lb.get('unit','P')}:{lb['type']}#{i}"
par={j:j for j in names}
def f(a):
    while par[a]!=a: a=par[a]
    return a
for d in L['doors']:
    near=[j for j in names if pcs[j].distance(Point(d['at']))<0.16]
    if len(near)!=2: print('door touches',[names[j] for j in near],d)
    for j in near[1:]: par[f(j)]=f(near[0])
groups={}
for j in names: groups.setdefault(f(j),[]).append(names[j])
for g in groups.values(): print(sorted(g))
