import json
from geo import *
from shapely.geometry import LineString, Point
from shapely.ops import unary_union, polygonize
F=0.4
D=0.25  # demising / core walls
I=0.12
B=0.15
X0=4.665; X1=7.39; YL=7.875  # landing west wall, demising wall, landing south wall
walls=[
 # core enclosure & demising
 ([[X0,YL],[X0,14.475],[X1,14.475]],D),
 ([[X1,6.4],[X1,18.7]],D),
 ([[X0,YL],[X1,YL]],D),
 # unit 1 (west)
 ([[1.6,3.5],[1.6,10.5]],I),         # bedA east / bath west
 ([[-1.8,10.5],[4.665,10.5]],I),       # bedA/hall top
 ([[3.4,4.4],[3.4,YL]],B),           # bath / bedB
 ([[1.6,YL],[X0,YL]],B),             # bath/bedB top vs hall
 ([[2.6,10.5],[2.6,12.0],[4.665,12.0]],I),  # storeroom
 ([[3.6,16.6],[3.6,14.475],[4.7,14.475]],0),      # kitchen/living open
 # unit 0 (east)
 ([[12.39,5.6],[12.39,18.7]],I),
 ([[12.39,8.5],[14.27,8.5],[14.27,7.8]],B),
 ([[12.39,11.6],[16.8,11.6]],I),
 ([[12.39,15.0],[16.8,15.0]],I),
 ([[X1,9.6],[11.1,9.6],[11.1,16.0],[12.39,16.0]],I),
 ([[9.3,6.5],[9.3,8.3],[11.1,8.3],[11.1,6.5]],B),
 ([[X1,12.2],[11.1,12.2]],0),
]
labels=[
 ((0,9),'bedroom',1),((5.4,6.2),'bedroom',1),((2.5,6.2),'bathroom',1),((3.0,9.2),'corridor',1),
 ((3.6,11.2),'storeroom',1),((0,13.5),'living',1),((5.5,15.5),'kitchen',1),
 ((6.0,8.8),'corridor',None),
 ((13.3,7.0),'bathroom',0),((14.5,10),'bedroom',0),((14.5,13.3),'bedroom',0),((14.5,16.8),'bedroom',0),
 ((11.7,12),'corridor',0),((10.2,7.4),'bathroom',0),((9.3,11),'kitchen',0),((9.3,15),'living',0),
]
doors=[
 ((X0,8.85),1.0,'entrance'),((X1,8.75),1.0,'entrance'),
 ((1.6,9.2),0.8,'room'),((2.5,YL),0.7,'room'),((4.0,YL),0.8,'room'),((3.6,10.5),0.7,'room'),((2.1,10.5),0.8,'room'),
 ((12.39,7.6),0.8,'room'),((12.39,10.4),0.8,'room'),((12.39,12.3),0.8,'room'),((12.39,15.5),0.8,'room'),
 ((11.1,13.6),0.9,'room'),((10.2,8.3),0.7,'room'),((8.3,9.6),0.9,'room'),
]
inner=OL.buffer(-F,join_style=2)
wp=[LineString(p).buffer(t/2,cap_style=3,join_style=2) for p,t in walls if t>0]
free=inner.difference(CL).difference(unary_union(wp))
lines=[LineString(p) for p,t in walls if t==0]
pieces=[free]
from shapely.ops import split
for ln in lines:
    new=[]
    for pc in pieces:
        for g in getattr(pc,'geoms',[pc]):
            new+=list(split(g,ln).geoms)
    pieces=new
pieces=[g for pc in pieces for g in getattr(pc,'geoms',[pc])]
tot={}
used=set()
for (pt,ty,u) in labels:
    hit=[i for i,g in enumerate(pieces) if g.contains(Point(pt))]
    if not hit: print('LABEL MISS',pt,ty);continue
    i=hit[0];used.add(i);g=pieces[i]
    print(f'{ty:10s} u{u} {g.area:6.2f}  bbox {[round(v,2) for v in g.bounds]}')
    tot[u]=tot.get(u,0)+g.area
for i,g in enumerate(pieces):
    if i not in used and g.area>0.05: print('UNLABELED',round(g.area,2),g.bounds)
print({k:round(v,1) for k,v in tot.items()})
out={"facade":F,
 "walls":[{"path":[list(G(p)) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict({"at":list(G(pt)),"type":ty},**({"unit":u} if u is not None else {})) for pt,ty,u in labels],
 "doors":[{"at":list(G(pt)),"width":w,"kind":k} for pt,w,k in doors]}
json.dump(out,open('layout.json','w'))
