import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union, split
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('layout.json'))
O=Polygon(d['outline'])
band=O.difference(O.buffer(-o['facade'],join_style=2))
solids=[band]+[Polygon(c['polygon']) for c in d['cores']]
zero=[]
for w in o['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.001,cap_style=2))
free=O.difference(unary_union(solids+zero))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
units={}
used=set()
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('LABEL IN WALL',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    a=polys[i].area
    print(l.get('unit','pub'),l['type'],round(a,1))
    units[l.get('unit','pub')]=units.get(l.get('unit','pub'),0)+a
for i,g in enumerate(polys):
    if i not in used and g.area>0.3: print('unlabeled',round(g.area,2),g.centroid)
for k,v in sorted(units.items(),key=str): print('UNIT',k,round(v,1),[p['net_area'] for p in d['programme'] if p['unit_index']==k])
# doors: check door segment intersects two labeled spaces
walls=o['walls']
for dr in o['doors']:
    p=Point(dr['at']); near=[g for g in polys if g.distance(p)<0.2]
    print('door',dr['kind'],len(near), 'core' if any(Polygon(c['polygon']).distance(p)<0.2 for c in d['cores']) else '')
