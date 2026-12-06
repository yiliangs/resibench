import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import d
L=json.load(open('layout.json'))
P=Polygon(d['outline'])
fac=P.difference(P.buffer(-L['facade'],join_style=2))
ws=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
ws0=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
cores=[Polygon(c) for c in d['cores']]
free=P.difference(unary_union([fac]+ws+cores))
free=free.difference(unary_union([l.buffer(0.001) for l in ws0]))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
from collections import defaultdict
ua=defaultdict(float); cov=0
used=set()
for lab in L['labels']:
    pt=Point(lab['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',lab); continue
    i=hit[0]; 
    if i in used: print('DUP',lab)
    used.add(i); a=polys[i].area; cov+=a
    print(lab['type'],lab.get('unit'),round(a,1))
    ua[lab.get('unit')]+=a
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('unlabeled',round(p.area,2),p.representative_point())
print({k:round(v,1) for k,v in ua.items()})
tot=cov+sum(c.area for c in cores)+fac.area+unary_union(ws).difference(fac).area
print('coverage',tot/P.area)
