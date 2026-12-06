import json
from geo import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
o=json.load(open('layout.json'))
P=Polygon(d['outline']); F=o['facade']
inner=P.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
C=unary_union(cores)
wp=[]
for w_ in o['walls']:
    ls=LineString(w_['path'])
    wp.append(ls.buffer(max(w_['thickness'],0.001)/2,cap_style=2,join_style=2))
WU=unary_union(wp)
free=inner.difference(WU).difference(C)
geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for lb in o['labels']:
    pt=Point(lb['at']); hit=[i for i,g in enumerate(geoms) if g.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); a=geoms[i].area
    print(lb['type'],lb.get('unit'),round(a,2))
    tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
print({k:round(v,2) for k,v in tot.items()})
for i,g in enumerate(geoms):
    if i not in used: print('unused',round(g.area,3),g.representative_point())
# endpoints
band=P.difference(inner)
for j,w_ in enumerate(o['walls']):
    for e in (w_['path'][0],w_['path'][-1]):
        p=Point(e)
        ok=band.buffer(0.005).contains(p) or any(wp[k].buffer(0.005).contains(p) for k in range(len(wp)) if k!=j) or C.buffer(0.01).contains(p)
        if not ok: print('dangling',j,e)
        if not P.contains(p): print('outside',j,e)
# walls overlapping cores
for j,g in enumerate(wp):
    a=g.intersection(C).area
    if a>0.01: print('wall in core',j,round(a,3))
