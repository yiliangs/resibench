import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('in.json')); o=json.load(open('layout.json'))
P=Polygon(d['outline']); f=o['facade']
inner=P.buffer(-f,join_style=2)
ws=[]
for w in o['walls']:
    ls=LineString(w['path']); th=w['thickness']
    ws.append(ls.buffer(max(th/2,0.002),cap_style=2,join_style=2))
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
free=inner.difference(unary_union(ws)).difference(cores)
faces=list(free.geoms) if hasattr(free,'geoms') else [free]
from collections import defaultdict
ua=defaultdict(float); used=set()
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,fc in enumerate(faces) if fc.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP face',l)
    used.add(i); a=faces[i].area
    print(l.get('unit','-'),l['type'],round(a,1))
    ua[l.get('unit','pub')]+=a
for k,v in ua.items(): print('UNIT',k,round(v,1))
for i,fc in enumerate(faces):
    if i not in used and fc.area>0.05: print('unlabelled',round(fc.area,2),fc.representative_point())
wu=unary_union(ws+[P.difference(inner)])
for dd in o['doors']:
    if not wu.contains(Point(dd['at'])): print('door not in wall',dd)
names={}
for l in o['labels']:
    for i,fc in enumerate(faces):
        if fc.contains(Point(l['at'])): names[i]=f"{l['type']}{l.get('unit','P')}"
for dd in o['doors']:
    b=Point(dd['at']).buffer(0.25)
    print(dd['kind'],[names.get(i,'?') for i,fc in enumerate(faces) if fc.intersects(b)])
