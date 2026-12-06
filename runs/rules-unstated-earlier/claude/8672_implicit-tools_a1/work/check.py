import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('inp.json')); o=json.load(open('layout.json'))
OL=Polygon(d['outline']); F=o['facade']
inner=OL.buffer(-F,join_style=2)
cores=unary_union([Polygon(k['polygon']) for k in d['cores']])
wb=[]
for w in o['walls']:
    t=w['thickness']; ls=LineString(w['path'])
    wb.append(ls.buffer(max(t,0.005)/2,cap_style=2,join_style=2))
WU=unary_union(wb)
free=inner.difference(WU).difference(cores)
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
lab={}
from collections import defaultdict
ua=defaultdict(float)
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(pieces) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in lab: print('DUP',l,lab[i])
    lab[i]=l
    a=pieces[i].area
    print(f"{l.get('unit','-')} {l['type']:10s} {a:6.2f}")
    if l['type']!='balcony' and 'unit' in l: ua[l['unit']]+=a
for i,g in enumerate(pieces):
    if i not in lab and g.area>0.05: print('UNLABELED',round(g.area,2),[round(c,2) for c in g.representative_point().coords[0]])
tgt={0:64,1:46,2:97,3:46,4:46,5:97}
for u in sorted(ua): print('unit',u,round(ua[u],1),tgt[u],f"{(ua[u]/tgt[u]-1)*100:+.0f}%")
# doors
for dr in o['doors']:
    p=Point(dr['at'])
    near=[i for i,g in enumerate(pieces) if g.distance(p)<0.2]
    names=[(lab[i].get('unit','P'),lab[i]['type']) if i in lab else ('?',) for i in near]
    if len(near)!=2: print('DOOR',dr['at'],dr['kind'],names)
print('wall-core overlap', round(WU.intersection(cores).area,3))
for i,l in lab.items():
    if 'unit' in l:
        for k in d['cores']:
            if pieces[i].distance(Polygon(k['polygon']))<0.05: print('TOUCH CORE',l['unit'],l['type'],k['type'])
    g=pieces[i]
    mn=g.buffer(-0.4)
    if mn.is_empty or mn.geom_type=='MultiPolygon': print('NARROW',l)
