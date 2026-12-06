from loc import *
import json
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
F=0.3
W=[]
def w(path,t): W.append((path,t))
# unit1 (south)
w([(-0.1,10.28),(12.6,10.28)],0.2)
w([(7.6,3.8),(7.6,10.28)],0.12)
w([(7.6,0.15),(7.6,3.8)],0)
w([(7.6,3.8),(12.3,3.8)],0.12)
w([(7.6,7.0),(12.5,7.0)],0.12)
w([(0.15,5.9),(7.6,5.9)],0.12)
w([(3.8,5.9),(3.8,10.28)],0.12)
w([(3.8,7.6),(6.0,7.6)],0.12)
w([(6.0,7.6),(6.0,10.28)],0.12)
# unit0 (north)
w([(0.3,13.07),(8.6,13.07),(8.6,14.6),(12.45,14.6)],0.2)
w([(6.6,13.07),(6.6,18.0)],0.12)
w([(8.6,14.6),(8.6,21.7)],0.12)
w([(4.6,18.0),(8.6,18.0)],0.12)
w([(1.28,18.0),(4.6,18.0)],0)
w([(4.6,18.0),(4.6,21.7)],0.12)
w([(8.6,17.0),(12.0,17.0)],0.12)
LB=[((4.5,3),'living',1),((9.7,2),'kitchen',1),((9.7,5.4),'bedroom',1),((9.9,8.6),'bedroom',1),
((2,8),'bedroom',1),((4.9,9),'bathroom',1),((6.8,8.8),'corridor',1),
((3,15.5),'living',0),((3,19.8),'kitchen',0),((6.6,19.8),'bedroom',0),((10.2,19.3),'bedroom',0),
((10.3,15.8),'bathroom',0),((7.6,16),'corridor',0),((5,11.7),'corridor',None)]
D=[((6.8,10.28),1.0,'entrance'),((7.6,13.07),1.0,'entrance'),
((6.8,5.9),0.9,'room'),((3.8,6.75),0.8,'room'),((4.9,7.6),0.8,'room'),((7.6,6.45),0.8,'room'),((7.6,8.6),0.8,'room'),
((6.6,15.5),0.9,'room'),((8.6,15.8),0.8,'room'),((8.6,17.5),0.8,'room'),((7.6,18.0),0.8,'room')]
out={"facade":F,"walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=G(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in LB],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# check in local
band=OL.exterior.buffer(F,cap_style=2,join_style=2).intersection(OL)
solids=[band,CL]+[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0]
free=OL.difference(unary_union(solids))
lines=unary_union([LineString(p) for p,t in W if t==0])
from shapely.ops import split
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
pp=[]
pp=parts
for p,t in W:
    if t: continue
    ln=LineString(p); new=[]
    for g in pp:
        r=split(g,ln); new+=list(r.geoms)
    pp=new
tot={}
for p,ty,u in LB:
    hit=[g for g in pp if g.contains(Point(p))]
    a=hit[0].area if hit else None
    print(ty,u,round(a,2) if a else 'NONE')
    if u is not None and a: tot[u]=tot.get(u,0)+a
print(tot)
for g in pp:
    if not any(g.contains(Point(p)) for p,_,_ in LB): print('unlabeled',round(g.area,3),g.representative_point())
