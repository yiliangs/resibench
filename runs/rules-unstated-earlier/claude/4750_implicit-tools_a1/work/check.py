import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
exec(open('build.py').read().split("a=math.atan2")[0].split("import math, json")[1].split("from shapely")[0]) if False else None
from build import O, CORES
L=json.load(open('layout.json'))
outline=Polygon(O)
inner=outline.buffer(-L['facade'],join_style=2)
ws=[]
for w in L['walls']:
    ls=LineString(w['path'])
    t=w['thickness']
    ws.append(ls.buffer(max(t,0.001)/2,cap_style=2,join_style=2))
cores=unary_union([Polygon(p) for p in CORES])
free=inner.difference(unary_union(ws)).difference(cores)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
res={}
used=set()
for lab in L['labels']:
    pt=Point(lab['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',lab); continue
    i=hit[0]
    if i in used: print('DUP label',lab)
    used.add(i)
    u=lab.get('unit'); a=polys[i].area
    res.setdefault(u,[]).append((lab['type'],round(a,1)))
for u,v in res.items(): print(u, round(sum(x[1] for x in v),1), v)
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('unlabelled',round(p.area,2),p.representative_point())
# doors: check each door point lies in a wall and both sides spaces
for dd in L['doors']:
    pt=Point(dd['at'])
    inw=[i for i,w in enumerate(ws) if w.buffer(0.01).contains(pt)]
    near=[i for i,p in enumerate(polys) if p.distance(pt)<0.25]
    print(dd['kind'],dd['at'],'walls',inw,'spaces',[ (L['labels'][[j for j,l in enumerate(L['labels']) if polys[i].contains(Point(l['at']))][0]]['type'] if any(polys[i].contains(Point(l['at'])) for l in L['labels']) else 'NONE') for i in near])
