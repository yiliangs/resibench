import json
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
F=0.4
W=[ # (path, t)
 ([(-1.49,12.1),(14.3,12.1)],0.24),
 ([(14.3,7.1),(14.3,18.99)],0.24),
 ([(11.53,13.91),(14.3,13.91)],0.24),
 ([(11.53,13.91),(11.53,18.99)],0.24),
 ([(6.92,12.1),(6.92,15.44)],0.24),
 ([(6.92,13.65),(8.66,13.65)],0.34),
 ([(8.66,13.65),(8.66,18.99)],0.36),
 ([(6.92,15.44),(8.66,15.44)],0.38),
 ([(7.73,15.44),(7.73,16.58)],0.24),
 ([(7.73,16.58),(8.66,16.58)],0.24),
 # unit0
 ([(-1.49,15.44),(6.92,15.44)],0.1),
 ([(2.45,12.1),(2.45,15.44)],0.1),
 ([(4.55,12.1),(4.55,15.44)],0.1),
 ([(2.45,14.55),(4.55,14.55)],0.1),
 ([(5.8,15.44),(5.8,18.99)],0),
 # unit2
 ([(1.25,7.1),(1.25,12.1)],0.15),
 ([(1.25,10.55),(6.65,10.55)],0.15),
 ([(4.85,7.1),(4.85,10.55)],0.15),
 ([(6.65,7.1),(6.65,10.55)],0.15),
 ([(6.65,10.55),(8.65,10.55),(8.65,12.1)],0),
 ([(11.85,7.1),(11.85,12.1)],0),
 # unit1
 ([(14.3,11.85),(19.05,11.85)],0.1),
 ([(15.85,11.85),(15.85,13.98)],0.1),
 ([(17.8,11.85),(17.8,13.98)],0.1),
 ([(15.85,13.98),(19.05,13.98)],0.1),
 ([(19.05,10.95),(19.05,15.3)],0.1),
 ([(19.05,10.95),(22.8,10.95)],0.1),
 ([(14.3,15.3),(21.66,15.3)],0.1),
 ([(18.0,15.3),(18.0,18.99)],0.1),
]
L=[
 ((0.5,13.8),'bedroom',0),((3.5,13.3),'bathroom',0),((3.5,15.0),'storeroom',0),((5.7,13.8),'corridor',0),((2.0,17.2),'living',0),((6.8,17.5),'kitchen',0),
 ((0,9.0),'bedroom',2),((3.0,8.8),'bedroom',2),((5.75,8.8),'bathroom',2),((4.0,11.3),'corridor',2),((9.5,9.0),'living',2),((13.0,9.5),'kitchen',2),
 ((12.9,16.4),'bedroom',1),((16.2,17.0),'bedroom',1),((19.7,17.0),'bedroom',1),((15.1,12.6),'corridor',1),((16.8,12.9),'bathroom',1),((18.4,12.9),'bathroom',1),((20.2,13.0),'kitchen',1),((17.0,9.0),'living',1),
]
D=[((6.92,12.85),1.0,'entrance'),((7.9,12.1),1.0,'entrance'),((14.3,13.0),1.0,'entrance'),
 ((1.0,15.44),0.8,'room'),((4.55,14.0),0.8,'room'),((4.55,15.0),0.7,'room'),((5.2,15.44),0.9,'room'),
 ((1.25,11.29),0.8,'room'),((3.0,10.55),0.8,'room'),((5.75,10.55),0.8,'room'),
 ((15.1,11.85),0.9,'room'),((16.8,13.98),0.8,'room'),((18.42,13.98),0.7,'room'),((14.3,14.64),0.8,'room'),((16.0,15.3),0.8,'room'),((18.5,15.3),0.8,'room'),((20.3,10.95),0.9,'room'),
]
def g(p): x,y=bw(p); return [round(x,2),round(y,2)]
out={"facade":F,
 "walls":[{"path":[g(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=g(p),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in L],
 "doors":[{"at":g(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
# approximate area check in local frame
P=Polygon([fw(p) for p in O])
inner=P.buffer(-F,join_style=2)
solid=unary_union([Polygon([fw(p) for p in v]) for v in cores.values()]+[LineString(path).buffer(t/2,cap_style=2,join_style=2) for path,t in W if t>0])
free=inner.difference(solid)
# split by zero walls
from shapely.ops import split
for path,t in W:
    if t==0: free=free.difference(LineString(path).buffer(0.001))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for p,ty,u in L:
    pt=Point(p); hit=[i for i,q in enumerate(parts) if q.contains(pt)]
    a=parts[hit[0]].area if hit else None
    if hit: used.add(hit[0])
    print(u,ty,round(a,2) if a else 'MISS')
    if a: tot[u]=tot.get(u,0)+a
print(tot)
print('unused',[round(parts[i].area,2) for i in range(len(parts)) if i not in used and parts[i].area>0.05])
