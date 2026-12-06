# verify from layout.json in GLOBAL coords
import json
from data import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
J=json.load(open('layout.json'))
OL=Polygon(d['outline']); F=J['facade']; INN=OL.buffer(-F,join_style=2)
CORES=[Polygon(c['polygon']) for c in d['cores']]
wp=[LineString(w['path']).buffer(max(w['thickness'],0.004)/2,cap_style=2,join_style=2) for w in J['walls']]
for i,(w,p) in enumerate(zip(J['walls'],wp)):
    for c in CORES:
        if p.intersection(c).area>1e-4: print('wall overlaps core',i,round(p.intersection(c).area,4))
    if w['thickness']>0.45: print('thick')
solid=unary_union(wp+CORES)
free=INN.difference(solid); sp=list(free.geoms)
res={}; used=set()
for l in J['labels']:
    P=Point(l['at']); h=[i for i,g in enumerate(sp) if g.contains(P)]
    if not h: print('MISS',l); continue
    if h[0] in used: print('DUP',l)
    used.add(h[0]); res.setdefault(l.get('unit'),[]).append((l['type'],round(sp[h[0]].area,2)))
un=sum(g.area for i,g in enumerate(sp) if i not in used)
for u,v in sorted(res.items(),key=lambda x:-1 if x[0] is None else x[0]):
    s=sum(a for _,a in v); print(u, round(s,1), d['programme'][u]['net_area'] if u is not None else '', v)
# coverage: rooms+cores+walls+doors vs outline
print('unlabelled',round(un,3),'coverage',round(1-un/OL.area,4))
# check all walls points have <=2 decimals
print('n walls',len(J['walls']),'labels',len(J['labels']),'doors',len(J['doors']))
