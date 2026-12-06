import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import d
o=json.load(open('layout.json'))
P=Polygon(d['outline'])
inner=P.buffer(-o['facade'],join_style=2)
ws=[]
for w in o['walls']:
    if w['thickness']>0: ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
zero=[LineString(w['path']).buffer(0.005,cap_style=2) for w in o['walls'] if w['thickness']==0]
cores=[Polygon(k['polygon']) for k in d['cores']]
free=inner.difference(unary_union(ws+cores+zero))
geoms=list(free.geoms)
tot={}
used=set()
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    a=geoms[i].area
    print(l.get('unit','-'),l['type'],round(a,1))
    if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+a
print({k:round(v,1) for k,v in sorted(tot.items())})
for i,g in enumerate(geoms):
    if i not in used and g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
# doors: check inside some wall
wall_union=unary_union(ws+[P.difference(inner)])
for dd in o['doors']:
    if not wall_union.contains(Point(dd['at'])): print('door not in wall',dd)
lab={}
for l in o['labels']:
    for i,g in enumerate(geoms):
        if g.contains(Point(l['at'])): lab[i]=(l.get('unit','-'),l['type'])
for dd in o['doors']:
    p=Point(dd['at']).buffer(0.2)
    print(dd['kind'],[lab.get(i,'?') for i,g in enumerate(geoms) if g.intersects(p) and g.area>0.5])
