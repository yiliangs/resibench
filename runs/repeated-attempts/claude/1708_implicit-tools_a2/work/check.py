import json
from inp import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
lay=json.load(open('layout.json'))
out=Polygon(d['outline'])
inner=out.buffer(-lay['facade'],join_style=2)
cores=[]
for co in d['cores']:
    P=co['polygon']
    cores.append(Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P))
ws=[]
for w in lay['walls']:
    t=max(w['thickness'],0.01)
    ws.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
wu=unary_union(ws)
free=inner.difference(wu).difference(unary_union(cores))
regs=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for l in lay['labels']:
    p=Point(l['at']); hit=[i for i,r in enumerate(regs) if r.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP region',l)
    used.add(i)
    r=regs[i]; print(l.get('unit'),l['type'],round(r.area,2), 'bbox',[round(b,2) for b in r.bounds])
    if l['type']!='balcony': tot[l.get('unit')]=tot.get(l.get('unit'),0)+r.area
print({k:round(v,1) for k,v in tot.items()})
for i,r in enumerate(regs):
    if i not in used and r.area>0.05: print('unlabeled',round(r.area,3),r.representative_point())
# core touching rooms check
for i in used:
    for c in cores:
        if regs[i].distance(c)<0.01: print('touch core region',i,round(regs[i].area,1))
# doors: in wall?
for dr in lay['doors']:
    p=Point(dr['at'])
    if not wu.contains(p): print('door not in wall',dr)
