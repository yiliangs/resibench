import json
from geo import D
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
o=json.load(open('layout.json'))
P=Polygon(D['outline']); inner=P.buffer(-o['facade'],join_style=2)
cores=[]
for c in D['cores']:
    g=c['polygon']; cores.append(Polygon(g['exterior'],g['holes']) if isinstance(g,dict) else Polygon(g))
wl=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) if w['thickness']>0 else LineString(w['path']).buffer(0.001,cap_style=2) for w in o['walls']]
WU=unary_union(wl)
sp=inner.difference(WU).difference(unary_union([Polygon(c.exterior) for c in cores]))
parts=list(sp.geoms)
units={}
used=set()
for lb in o['labels']:
    pt=Point(lb['at']); hit=[i for i,g in enumerate(parts) if g.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i)
    a=parts[i].area; u=lb.get('unit','pub')
    units.setdefault(u,[]).append((lb['type'],round(a,1)))
for u,v in sorted(units.items(),key=lambda x:str(x[0])):
    print(u, round(sum(a for _,a in v),1), v)
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print('unlabeled',round(g.area,2),g.representative_point())
# doors: check each door touches two distinct spaces
for dr in o['doors']:
    pt=Point(dr['at']); near=[i for i,g in enumerate(parts) if g.distance(pt)<0.3 and g.area>0.5]
    print(dr['kind'],dr['at'],near) if len(near)!=2 else None
# core contact with unit spaces
for i in used:
    for c in cores:
        if parts[i].distance(c)<0.01: print('touch core',i,[lb for lb in o['labels'] if parts[i].contains(Point(lb['at']))][0])
