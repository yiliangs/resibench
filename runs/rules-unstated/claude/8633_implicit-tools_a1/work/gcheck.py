import json
from inp import D
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
L=json.load(open('layout.json')); O=Polygon(D['outline'])
band=O.difference(O.buffer(-L['facade'],join_style=2))
wg=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
cores=[Polygon(c['polygon']) for c in D['cores']]
free=O.difference(unary_union([band]+wg+cores))
regs=list(free.geoms)
for w in L['walls']:
    if w['thickness']==0:
        z=LineString(w['path']); nr=[]
        for g in regs: nr+=list(split(g,z).geoms)
        regs=nr
used={};tot={}
for l in L['labels']:
    h=[i for i,g in enumerate(regs) if g.contains(Point(l['at']))]
    if len(h)!=1 or h[0] in used: print('BAD',l); continue
    used[h[0]]=l; u=l.get('unit')
    if u is not None and l['type']!='balcony': tot[u]=tot.get(u,0)+regs[h[0]].area
print({u:round(a,1) for u,a in sorted(tot.items())})
un=sum(g.area for i,g in enumerate(regs) if i not in used)
print('unlabeled',round(un,2),'cov',1-un/O.area, 'nlabels',len(L['labels']),len(used))
for d in L['doors']:
    if not any(g.buffer(0.02).contains(Point(d['at'])) for g in wg): print('door?',d)
