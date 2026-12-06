import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import *
o=json.load(open('layout.json'))
outl=Polygon(d['outline'])
inner=outl.buffer(-o['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
wallgeoms=[]
for wl in o['walls']:
    ls=LineString(wl['path']); t=wl['thickness']
    wallgeoms.append(ls.buffer(max(t/2,0.002),cap_style=2,join_style=2))
solid=unary_union(wallgeoms+cores)
free=inner.difference(solid)
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
units={}
used=set()
tot=0
for lb in o['labels']:
    p=Point(lb['at'])
    hit=[i for i,g in enumerate(parts) if g.contains(p)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP label',lb)
    used.add(i)
    a=parts[i].area
    u=lb.get('unit','pub')
    units.setdefault(u,[]).append((lb['type'],round(a,1)))
for u,rs in sorted(units.items(),key=lambda x:str(x[0])):
    s=sum(a for _,a in rs)
    tgt=d['programme'][u]['net_area'] if u!='pub' else 0
    print(u,round(s,1),tgt, rs)
un=[(round(g.area,2),[round(c,1) for c in L(g.representative_point().coords[0])]) for i,g in enumerate(parts) if i not in used]
print('unlabelled',[x for x in un if x[0]>0.05], 'tiny total',round(sum(x[0] for x in un),2))
# overlap walls with cores
wu=unary_union(wallgeoms)
for c in cores: 
    ov=wu.intersection(c).area
    if ov>0.01: print('wall-core overlap',round(ov,3))
# doors: check spaces on either side
lab_parts={}
for lb in o['labels']:
    p=Point(lb['at'])
    for i,g in enumerate(parts):
        if g.contains(p): lab_parts[i]=lb
for dr in o['doors']:
    p=Point(dr['at'])
    near=[lab_parts.get(i,{'type':'?'}) for i,g in enumerate(parts) if g.distance(p)<0.35]
    print(dr['kind'],[ (n['type'],n.get('unit','pub')) for n in near], [round(c,2) for c in L(dr['at'])])
print('--- core contact')
for i,g in enumerate(parts):
    lb=lab_parts.get(i)
    if not lb: continue
    for c in cores:
        if g.distance(c)<0.005: print(lb['type'],lb.get('unit','pub'),'touches core', round(g.intersection(c.buffer(0.005)).length if False else g.distance(c),4))
for i,g in enumerate(parts):
    lb=lab_parts.get(i)
    if not lb or 'unit' not in lb: continue
    for k,c in enumerate(cores):
        x=g.intersection(c.buffer(0.01))
        if x.area>0: print(lb['type'],lb['unit'],d['cores'][k]['type'],round(x.area,4),[round(v,2) for v in L(x.centroid.coords[0])])
