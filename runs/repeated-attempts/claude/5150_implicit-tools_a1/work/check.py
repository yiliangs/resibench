import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
L=json.load(open('layout.json'))
OL=Polygon(D['outline']); f=L['facade']
inner=OL.buffer(-f,join_style=2)
cores=[]
for c in D['cores']:
    p=c['polygon']
    cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
wg=[]
for w in L['walls']:
    t=max(w['thickness'],0.002)
    wg.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(wg)
free=inner.difference(WU).difference(unary_union([Polygon(c.exterior) for c in cores]))
faces=list(free.geoms) if hasattr(free,'geoms') else [free]
lab={}
tot={}
for i,l in enumerate(L['labels']):
    p=Point(l['at']); hit=[j for j,fc in enumerate(faces) if fc.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    j=hit[0]
    if j in lab: print('DUP label face',l,lab[j])
    lab[j]=l
for j,fc in enumerate(faces):
    if j in lab:
        l=lab[j]; u=l.get('unit','pub')
        tot.setdefault(u,0)
        if l['type']!='balcony': tot[u]+=fc.area
        b=fc.minimum_rotated_rectangle; 
        print(f"{u} {l['type']:10s} {fc.area:6.2f}  verts={len(fc.exterior.coords)-1}")
    elif fc.area>0.05: print('UNLABELLED face area',round(fc.area,2),fc.representative_point())
print({k:round(v,1) for k,v in tot.items()})
# doors
import collections
adj=collections.defaultdict(set)
for d in L['doors']:
    p=Point(d['at'])
    inw=[k for k,g in enumerate(wg) if g.buffer(1e-6).contains(p)]
    if not inw: print('DOOR not in wall',d); continue
    # find faces near door
    near=[j for j,fc in enumerate(faces) if fc.distance(p)<0.2]
    names=[(lab[j].get('unit','pub'),lab[j]['type']) if j in lab else ('?',j) for j in near]
    if len(near)!=2: print('DOOR touches',names,d)
    for a in near:
        for b in near:
            if a!=b: adj[a].add(b)
for k,w in enumerate(L['walls']):
    if w['thickness']==0:
        g=LineString(w['path']).buffer(0.01,cap_style=2)
        near=[j for j,fc in enumerate(faces) if fc.distance(g)<1e-3 and fc.intersection(g.buffer(0.01)).area>0.01]
        for a_ in near:
            for b_ in near:
                if a_!=b_: adj[a_].add(b_)
# connectivity from public
pub=[j for j in lab if 'unit' not in lab[j]]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
for j in lab:
    if j not in seen: print('UNREACHABLE',lab[j])
# core contact: unit faces touching cores
for j in lab:
    if 'unit' in lab[j]:
        for c in cores:
            if faces[j].distance(c)<0.01: print('UNIT TOUCHES CORE',lab[j])
