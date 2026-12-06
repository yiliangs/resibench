import json,sys
from geo import *
from plan import W,L,Dr
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
F=0.3
G=lambda p:[round(v,2) for v in to_glob(p)]
out={"facade":F,"walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in W],
 "labels":[{"at":G(p),"type":ty,**({"unit":u} if u is not None else {})} for p,ty,u in L],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in Dr]}
json.dump(out,open('layout.json','w'))
# simulate
outline=Polygon(O)
inner=outline.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
ws=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in out['walls'] if w['thickness']>0]
solid=unary_union(ws+cores)
free=inner.difference(solid)
# zero walls split
zl=[LineString(w['path']) for w in out['walls'] if w['thickness']==0]
from shapely.ops import split
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    np_=[]
    for p in parts:
        try: np_+=list(split(p,z.buffer(0.001)).geoms) if False else list(split(p,z).geoms)
        except Exception: np_.append(p)
    parts=np_
tot={}
used=set()
for lb in out['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(parts) if p.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i)
    a=parts[i].area; u=lb.get('unit','pub')
    tot[u]=tot.get(u,0)+a
    print(u,lb['type'],round(a,1), [round(v,2) for v in to_local(lb['at'])])
for i,p in enumerate(parts):
    if i not in used and p.area>0.05: print('unlabeled',round(p.area,2),[round(v,1) for v in to_local(p.representative_point().coords[0])])
print({k:round(v,1) for k,v in tot.items()})
cov=sum(parts[i].area for i in used)+outline.area-inner.area+solid.intersection(inner).area
print('coverage',cov/outline.area)
