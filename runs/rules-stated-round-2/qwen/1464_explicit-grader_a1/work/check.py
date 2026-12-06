import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import numpy as np
D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(D['outline']); FAC=L['facade']
facade=OUT.difference(OUT.buffer(-FAC,join_style=2))
wp=[]
for w in L['walls']:
    t=w['thickness']; pts=w['path']
    if t<=0: continue
    wp.append(LineString(pts).buffer(t/2,cap_style=2,join_style=2))
wu=unary_union(wp)
cores=unary_union([Polygon(c['polygon']) for c in D['cores']])
free=OUT.difference(facade).difference(wu).difference(cores)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
# label components
lab={}
for l in L['labels']:
    pt=Point(l['at'])
    for j,p in enumerate(polys):
        if p.contains(pt): lab[j]=(l['type'],l.get('unit')); break
# door adjacency: a door connects components whose boundary it lies on
from shapely.strtree import STRtree
def comps_at(pt):
    res=[]
    for j,p in enumerate(polys):
        if p.distance(pt)<0.26: res.append(j)
    return res
adj={j:set() for j in range(len(polys))}
ent={u:0 for u in range(6)}
for dr in L['doors']:
    pt=Point(dr['at']); cs=comps_at(pt)
    for a in cs:
        for b in cs:
            if a!=b: adj[a].add(b); adj[b].add(a)
    if dr['kind']=='entrance':
        for c in cs:
            if c in lab and lab[c][1] is not None: ent[lab[c][1]]+=1
# connectivity per unit via doors (rooms of same unit)
unit_comps={u:[] for u in range(6)}
for j,(typ,u) in lab.items():
    if u is not None: unit_comps[u].append(j)
for u in range(6):
    cs=unit_comps[u]
    if not cs: print('unit',u,'NO ROOMS'); continue
    seen={cs[0]}; stack=[cs[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in cs and y not in seen: seen.add(y); stack.append(y)
    net=sum(polys[j].area for j in cs if lab[j][0]!='balcony')
    print('unit',u,'rooms',len(cs),'connected',len(seen)==len(cs),'entrances',ent[u],'net %.1f'%net)
# core contact check: any unit room touching core without wall
print('components',len(polys),'unlabeled',sum(1 for j in range(len(polys)) if j not in lab))
