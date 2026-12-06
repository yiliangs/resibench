import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geo import D
L=json.load(open('layout.json'))
O=Polygon(D['outline']); inner=O.buffer(-L['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in D['cores']]
ws=[]
for w in L['walls']:
    if w['thickness']>0: ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: ws.append(LineString(w['path']).buffer(0.005,cap_style=2))
free=inner.difference(unary_union(ws+cores))
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
from collections import defaultdict
ua=defaultdict(float); used=set()
for lb in L['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(pieces) if p.contains(pt)]
    if not hit: print('LABEL IN WALL',lb); continue
    i=hit[0]
    if i in used: print('DUP label piece',lb)
    used.add(i)
    a=pieces[i].area
    print(lb.get('unit','-'),lb['type'],round(a,1))
    if lb['type']!='balcony' and 'unit' in lb: ua[lb['unit']]+=a
for i,p in enumerate(pieces):
    if i not in used and p.area>0.05: print('unlabelled',round(p.area,2),[round(v,2) for v in p.representative_point().coords[0]])
tgt={p['unit_index']:p['net_area'] for p in D['programme']}
for u in sorted(ua): print('unit',u,round(ua[u],1),'target',tgt[u])
# overlaps of walls with cores
for w,wl in zip(ws,L['walls']):
    for c in cores:
        a=w.intersection(c).area
        if a>0.005: print('wall overlaps core',round(a,3),wl['path'])
# doors: check wall contains
for d in L['doors']:
    pt=Point(d['at'])
    if not any(w.buffer(0.01).contains(pt) for w in ws): print('door not in wall',d)
