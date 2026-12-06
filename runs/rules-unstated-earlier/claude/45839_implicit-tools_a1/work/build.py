import json
from inp import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
F=0.3; D=0.25; T=0.12
W=[ # local walls
 ([(0.15,7.5),(11.35,7.5)],D),
 ([(4.0,7.5),(4.0,12.85),(11.35,12.85)],D),
 # south
 ([(4.0,0.15),(4.0,7.5)],T),
 ([(0.15,3.8),(4.0,3.8)],T),
 ([(4.0,2.3),(7.8,2.3)],T),
 ([(5.6,2.3),(5.6,6.2),(7.8,6.2)],T),
 ([(5.6,4.0),(7.8,4.0)],T),
 ([(7.8,2.3),(7.8,7.5)],T),
 ([(7.8,3.4),(11.35,3.4)],T),
 ([(6.6,-2.3),(6.6,2.3)],0),
 # north
 ([(0.15,11.3),(4.0,11.3)],T),
 ([(2.3,11.3),(2.3,14.2)],T),
 ([(0.15,14.2),(4.0,14.2),(4.0,17.8)],T),
 ([(0.15,17.8),(4.0,17.8)],T),
 ([(4.0,16.5),(11.35,16.5)],T),
 ([(5.8,12.85),(5.8,14.6),(7.8,14.6)],T),
 ([(7.8,12.85),(7.8,16.5)],T),
 ([(8.4,16.5),(8.4,20.95)],0),
]
L=[((2,5.6),'bedroom',0),((2,2),'bedroom',0),((4.8,5.5),'corridor',0),
 ((6.7,5.1),'bathroom',0),((6.7,3.1),'bathroom',0),((9.5,5.5),'bedroom',0),((5.5,0.5),'kitchen',0),((8.8,0.5),'living',0),
 ((5.5,10.5),'corridor',None),
 ((2,9.4),'bedroom',1),((1.3,12.7),'bathroom',1),((3.2,13.5),'corridor',1),((6.8,13.7),'bathroom',1),
 ((9.5,14.7),'bedroom',1),((2,16),'bedroom',1),((5,19.3),'living',1),((9.8,18.6),'kitchen',1)]
Dr=[((4.8,7.5),1.0,'entrance'),((5.0,12.85),1.0,'entrance'),
 ((4.0,5.0),0.8,'room'),((4.0,3.0),0.8,'room'),((5.0,2.3),0.9,'room'),((5.6,5.1),0.8,'room'),((5.6,3.2),0.8,'room'),((7.8,6.8),0.8,'room'),
 ((3.2,11.3),0.8,'room'),((2.3,12.6),0.8,'room'),((4.0,15.3),0.8,'room'),((6.8,14.6),0.8,'room'),((7.8,15.5),0.8,'room'),((5.0,16.5),0.9,'room')]
r=lambda p:[round(v,2) for v in back(p)]
out={"facade":F,
 "walls":[{"path":[r(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=r(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":r(p),"width":w,"kind":k} for p,w,k in Dr]}
json.dump(out,open('layout.json','w'))
# check
O=Polygon(outline); inner=O.buffer(-F,join_style=2)
ws=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in out['walls']]
free=inner.difference(unary_union(ws+[Polygon(core)]))
tot={}
for l in out['labels']:
    pt=Point(l['at']); g=[g for g in free.geoms if g.contains(pt)]
    a=g[0].area if g else None
    print(l['type'],l.get('unit'),round(a,2) if a else 'NONE')
    tot[l.get('unit')]=tot.get(l.get('unit'),0)+(a or 0)
print(tot, 'pieces',len(free.geoms), sorted(round(g.area,2) for g in free.geoms))
