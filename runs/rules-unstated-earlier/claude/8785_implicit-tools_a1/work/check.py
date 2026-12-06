import json,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
D=json.load(open('/home/agent/work/in.json')); L=json.load(open('/home/agent/work/layout.json'))
out=Polygon(D['outline']); F=L['facade']
inner=out.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in D['cores']])
bands=[];zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.002,cap_style=2))
free=inner.difference(unary_union(bands+[cores]+zero))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
used=set();ua={}
rooms=[]
for l in L['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('LABEL IN WALL',l); continue
    i=hit[0]
    if i in used: print('DUP LABEL',l)
    used.add(i); a=polys[i].area
    rooms.append((l.get('unit'),l['type'],round(a,1),i))
    if l['type']!='balcony' and 'unit' in l: ua[l['unit']]=ua.get(l['unit'],0)+a
for r in sorted(rooms,key=lambda r:(str(r[0]),r[1])): print(r)
print({k:round(v,1) for k,v in sorted(ua.items())})
for i,g in enumerate(polys):
    if i not in used and g.area>0.3: print('UNLABELLED',round(g.area,2),g.representative_point())
# doors
lab_of={}
for r in rooms: lab_of[r[3]]=r
for d in L['doors']:
    p=Point(d['at'])
    near=[i for i,g in enumerate(polys) if g.distance(p)<0.2]
    names=[(lab_of[i][0],lab_of[i][1]) if i in lab_of else ('?',i) for i in near]
    print(d['kind'],d['at'],names)
