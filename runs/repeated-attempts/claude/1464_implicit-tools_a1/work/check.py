import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('inp.json')); L=json.load(open('layout.json'))
outl=Polygon(d['outline']); inner=outl.buffer(-L['facade'],join_style=2)
cores=[Polygon(k['polygon']) for k in d['cores']]
sol=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in L['walls']]
for i,s in enumerate(sol):
    for c in cores:
        if s.intersection(c).area>0.001: print('wall',i,'overlaps core',round(s.intersection(c).area,3))
    if s.difference(outl).area>0.001: print('wall',i,'outside outline',round(s.difference(outl).area,3))
free=inner.difference(unary_union(sol+cores)); polys=list(free.geoms)
tot={}
for l in L['labels']:
    h=[q for q in polys if q.contains(Point(l['at']))]
    if len(h)!=1: print('label problem',l); continue
    if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+h[0].area
print({k:round(v,1) for k,v in sorted(tot.items())}, len(L['walls']),len(L['labels']),len(L['doors']))
for dr in L['doors']:
    if not any(s.buffer(0.01).contains(Point(dr['at'])) for s in sol): print('door off wall',dr)
