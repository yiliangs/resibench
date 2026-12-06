import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,split
d=json.load(open('in.json'));o=json.load(open('layout.json'))
P=Polygon(d['outline']);inner=P.buffer(-o['facade'],join_style=2)
solid=[]; zero=[]
for w in o['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.001,cap_style=2))
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
for c in d['cores']:
    cp=Polygon(c['polygon'])
    ov=unary_union(solid).intersection(cp).area
    if ov>1e-4: print('wall overlaps core',c['type'],ov)
free=inner.difference(unary_union(solid+zero)).difference(cores)
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for l in o['labels']:
    pt=Point(l['at'])
    hit=[i for i,p in enumerate(parts) if p.contains(pt)]
    if not hit: print('label not in space',l);continue
    i=hit[0]
    if i in used: print('dup label',l)
    used.add(i)
    a=parts[i].area
    print(l['type'],l.get('unit'),round(a,2))
    if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+a
for i,p in enumerate(parts):
    if i not in used and p.area>0.05: print('unlabeled',round(p.area,2),p.representative_point())
print(tot)
