import json
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
W=18.62
F=0.3
walls=[];labels=[];doors=[]
def wall(path,t): walls.append((path,t))
def lab(p,t,u=None): labels.append((p,t,u))
def door(p,w,k): doors.append((p,w,k))
# lobby
wall([(6.11,0.15),(6.11,8.6),(12.51,8.6),(12.51,0.15)],0.25)
wall([(9.31,8.6),(9.31,12.55)],0.25)
lab((9.3,0.5),'corridor')
for m in (0,1):
    f=(lambda p:p) if m==0 else (lambda p:(round(W-p[0],2),p[1]))
    wall([f((6.11,8.6)),f((6.11,12.55))],0)
    wall([f((0.15,7.5)),f((6.11,7.5))],0.12)
    wall([f((3.9,0.15)),f((3.9,7.5))],0.12)
    wall([f((0.15,3.9)),f((3.9,3.9))],0.12)
    wall([f((3.9,2.6)),f((6.11,2.6))],0.12)
    lab(f((2,2)),'bedroom',m); lab(f((2,5.7)),'bedroom',m)
    lab(f((5,1.4)),'bathroom',m); lab(f((5,5)),'corridor',m)
    lab(f((3,10)),'living',m); lab(f((7.7,10.5)),'kitchen',m)
    door(f((6.11,6.6)),1.0,'entrance')
    door(f((3.9,3.25)),0.8,'room'); door(f((3.9,5.0)),0.8,'room')
    door(f((5.0,2.6)),0.8,'room'); door(f((5.0,7.5)),0.9,'room')
out={"facade":F,
 "walls":[{"path":[list(tw(p)) for p in P],"thickness":t} for P,t in walls],
 "labels":[dict(at=list(tw(p)),type=t,**({"unit":u} if u is not None else {})) for p,t,u in labels],
 "doors":[{"at":list(tw(p)),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
# check
op=Polygon(O); inner=op.buffer(-F,join_style=2)
ws=[]
for wd in out['walls']:
    if wd['thickness']>0: ws.append(LineString(wd['path']).buffer(wd['thickness']/2,cap_style=2,join_style=2))
    else: ws.append(LineString(wd['path']).buffer(0.005,cap_style=2))
free=inner.difference(unary_union(ws+[Polygon(E),Polygon(S)]))
tot={}
for g in free.geoms:
    ls=[l for l in out['labels'] if g.contains(Point(l['at']))]
    print(round(g.area,2),[(l['type'],l.get('unit')) for l in ls])
    for l in ls: tot[l.get('unit')]=tot.get(l.get('unit'),0)+g.area
print(tot)
