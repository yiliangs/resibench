import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
from geo import d
o=json.load(open('layout.json'))
out=Polygon(d['outline']); F=o['facade']
inner=out.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
wl=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in o['walls'] if w['thickness']>0]
zl=[LineString(w['path']) for w in o['walls'] if w['thickness']==0]
free=inner.difference(unary_union(wl+[cores]))
# split by zero walls
from shapely.ops import split
geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    ng=[]
    for g in geoms:
        try: ng+=list(split(g,z).geoms)
        except Exception: ng.append(g)
    geoms=ng
areas={}; used=set()
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    k=(l.get('unit'),l['type']); areas.setdefault(l.get('unit'),[]).append((l['type'],round(geoms[i].area,1)))
for u,v in areas.items():
    tot=sum(a for t,a in v if t!='balcony')
    print(u, round(tot,1), v)
unl=[g for i,g in enumerate(geoms) if i not in used]
print('unlabelled', round(sum(g.area for g in unl),2), [round(g.area,2) for g in unl if g.area>0.05])
cov=sum(geoms[i].area for i in used)+out.intersection(unary_union(wl+[cores])).area+(out.area-inner.area)
print('coverage approx', cov/out.area)
for dd in o['doors']:
    p=Point(dd['at']); 
    if not any(g.buffer(0.01).contains(p) for g in wl): print('door not in wall',dd)
