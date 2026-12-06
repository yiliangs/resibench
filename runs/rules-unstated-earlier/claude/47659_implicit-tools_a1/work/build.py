import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(-0.82,3.76)
c,s=math.cos(ang),math.sin(ang)
def g(p): return [round(c*p[0]-s*p[1],2), round(s*p[0]+c*p[1],2)]
F=0.45; T=0.3; t=0.15
W=[]
def w(path,th): W.append((path,th))
# demising/core
w([(8.76,17.22),(8.76,12.71),(8.16,12.71),(8.16,7.9),(12.13,7.9),(12.13,12.67),(11.55,12.67),(11.55,17.23)],T)
w([(10.3,6.0),(10.3,7.9)],T)
w([(9.05,11.28),(11.23,11.28)],0.36)
# west
XLD=2.8; YB=10.8
w([(XLD,4.77),(XLD,YB)],0)
w([(-1.7,YB),(5.4,YB)],t)
w([(5.4,9.0),(5.4,YB)],t)
w([(5.4,6.0),(5.4,9.0)],0)
w([(5.4,9.0),(8.16,9.0)],t)
w([(3.6,YB),(3.6,17.02)],t)
w([(3.6,12.71),(8.16,12.71)],t)
w([(6.3,12.71),(6.3,17.2)],t)
# east
XLD2=17.5
w([(XLD2,4.81),(XLD2,YB)],0)
w([(14.9,YB),(22.0,YB)],t)
w([(14.9,9.0),(14.9,YB)],t)
w([(14.9,6.03),(14.9,9.0)],0)
w([(12.13,9.0),(14.9,9.0)],t)
w([(16.7,YB),(16.7,17.0)],t)
w([(12.13,12.67),(16.7,12.67)],t)
w([(14.0,12.67),(14.0,17.23)],t)
L=[((1.0,8),'living',0),((4.1,8),'dining',0),((6.8,7.5),'kitchen',0),((6.8,10.5),'corridor',0),
   ((1.5,13.5),'bedroom',0),((4.9,14.5),'bathroom',0),((7.4,14.5),'storeroom',0),
   ((19.5,8),'living',1),((16.2,8),'dining',1),((13.5,7.5),'kitchen',1),((13.5,10.5),'corridor',1),
   ((19,13.5),'bedroom',1),((15.3,14.5),'bathroom',1),((12.8,14.5),'storeroom',1),
   ((10.15,8.6),'corridor',None)]
D=[((8.16,10.2),1.0,'entrance'),((12.13,10.2),1.0,'entrance'),
   ((6.8,9.0),0.9,'room'),((5.4,9.9),0.9,'room'),((3.6,11.75),0.9,'room'),((4.95,12.71),0.8,'room'),((7.2,12.71),0.8,'room'),
   ((13.5,9.0),0.9,'room'),((14.9,9.9),0.9,'room'),((16.7,11.75),0.9,'room'),((15.35,12.67),0.8,'room'),((13.0,12.67),0.8,'room')]
out={"facade":F,"walls":[{"path":[g(p) for p in pa],"thickness":th} for pa,th in W],
 "labels":[dict(at=g(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":g(p),"width":wd,"kind":k} for p,wd,k in D]}
open('layout.json','w').write(json.dumps(out))
# eval
O=Polygon(d['outline'])
inner=O.buffer(-F,join_style=2)
solids=[O.difference(inner)]
for wd in out['walls']:
    if wd['thickness']>0: solids.append(LineString(wd['path']).buffer(wd['thickness']/2,cap_style=2,join_style=2))
    else: solids.append(LineString(wd['path']).buffer(0.001,cap_style=2,join_style=2))
for co in d['cores']: solids.append(Polygon(co['polygon']))
free=O.difference(unary_union(solids))
pieces=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for lb in out['labels']:
    P=Point(lb['at']); hit=[i for i,pc in enumerate(pieces) if pc.contains(P)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]; used.add(i); pc=pieces[i]
    mrr=pc.minimum_rotated_rectangle
    print(lb['type'],lb.get('unit'),round(pc.area,2))
    tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+pc.area
print({k:round(v,2) for k,v in tot.items()})
for i,pc in enumerate(pieces):
    if i not in used: print('unused piece',round(pc.area,3),pc.representative_point())
