import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from data import outline, cores
L=json.load(open('layout.json'))
P=Polygon(outline); inner=P.buffer(-L['facade'],join_style=2)
cp=[Polygon(c) for t,c in cores]
wb=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in L['walls']]
Wu=unary_union(wb)
free=inner.difference(Wu).difference(unary_union(cp))
faces=list(free.geoms)
tot={}; used={}
for l in L['labels']:
    pt=Point(l['at']); h=[i for i,f in enumerate(faces) if f.contains(pt)]
    if len(h)!=1: print('BAD LABEL',l); continue
    if h[0] in used: print('DUP',l,used[h[0]])
    used[h[0]]=l
    if l['type']!='balcony': tot[l.get('unit','P')]=tot.get(l.get('unit','P'),0)+faces[h[0]].area
print({k:round(v,1) for k,v in tot.items()})
un=[f.area for i,f in enumerate(faces) if i not in used]
print('unlabelled',sum(un), 'coverage',1-sum(un)/P.area)
for d in L['doors']:
    if not Wu.contains(Point(d['at'])): print('door not in wall',d)
# walls crossing cores
for w,b in zip(L['walls'],wb):
    for c in cp:
        if b.intersection(c).area>0.01: print('wall overlaps core',w,b.intersection(c).area)
print(max(w['thickness'] for w in L['walls']))
for i,l in used.items():
    if 'unit' in l:
        for c in cp:
            if faces[i].distance(c)<0.05: print('unit face touches core',l, faces[i].distance(c))
    else:
        print('public face touches core', [round(faces[i].distance(c),3) for c in cp], round(faces[i].area,2))
