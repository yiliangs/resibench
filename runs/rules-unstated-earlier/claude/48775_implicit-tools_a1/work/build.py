import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import O, C, ca, sa
def back(P):
    X=P[0]-4.75; Y=P[1]+6.62
    return [round(X*ca-Y*sa,2), round(X*sa+Y*ca,2)]
W=[ # local walls: path, t
 ([(6.52,0.15),(6.52,10.68)],0.2),
 ([(0.15,7.5),(4.95,7.5)],0.12),
 ([(4.95,5.3),(4.95,10.68)],0.12),
 ([(2.55,5.3),(6.52,5.3)],0.12),
 ([(2.55,5.3),(2.55,7.5)],0.12),
 ([(0.15,4.3),(2.55,4.3),(2.55,5.3)],0),
 ([(6.52,3.37),(9.99,3.37)],0.2),
 ([(9.99,3.37),(9.99,10.68)],0.2),
 ([(6.52,5.765),(8.545,5.765),(8.545,7.28)],0.15),
 ([(10.2,0.15),(10.2,3.37),(9.99,3.37)],0),
 ([(9.11,0.15),(9.11,0.98),(9.93,0.98),(9.93,0.15)],0.1),
 ([(9.99,5.25),(15.35,5.25)],0.12),
 ([(15.35,5.25),(15.35,6.35)],0.12),
 ([(11.5,6.35),(17.52,6.35)],0.12),
 ([(11.5,6.35),(11.5,10.68)],0.12),
 ([(14.35,6.35),(14.35,10.68)],0.1),
 ([(11.5,5.25),(11.5,3.3),(14.06,3.3),(14.06,5.25)],0.12),
]
L=[((3.0,9.0),'bedroom',1),((5.7,8.0),'corridor',1),((3.7,6.4),'bathroom',1),((1.4,6.0),'kitchen',1),((3.0,2.5),'living',1),
   ((7.5,1.8),'kitchen',0),((12.5,1.8),'living',0),((10.75,8.0),'corridor',0),((12.8,4.3),'bathroom',0),((12.9,8.5),'bedroom',0),((15.5,8.0),'bedroom',0),
   ((8.0,9.0),'corridor',None)]
D=[((6.52,9.3),1.0,'entrance'),((4.95,8.6),0.8,'room'),((4.95,6.3),0.8,'room'),((5.7,5.3),0.9,'room'),
   ((9.99,9.0),1.0,'entrance'),((10.75,5.25),0.9,'room'),((12.8,5.25),0.8,'room'),((12.5,6.35),0.8,'room'),((14.85,6.35),0.8,'room')]
out={"facade":0.3,"walls":[{"path":[back(p) for p in w],"thickness":t} for w,t in W],
 "labels":[dict(at=back(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":back(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
# check
plate=Polygon(O); inner=plate.buffer(-0.3,join_style=2)
solids=[plate.difference(inner)]+[Polygon(v) for v in C.values()]
for w in out['walls']:
    ls=LineString(w['path']); t=w['thickness']
    solids.append(ls.buffer(max(t/2,0.001),cap_style=2,join_style=2))
free=plate.difference(unary_union(solids))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
for lab in out['labels']:
    pt=Point(lab['at']); hit=[p for p in parts if p.contains(pt)]
    a=hit[0].area if hit else -1
    print(lab['type'],lab.get('unit'),round(a,2))
    tot[lab.get('unit')]=tot.get(lab.get('unit'),0)+a
print(tot)
labeled=[p for p in parts if any(p.contains(Point(l['at'])) for l in out['labels'])]
print('unlabeled',[round(p.area,3) for p in parts if p not in labeled])
import math
for dd in out['doors']:
    pt=Point(dd['at'])
    ws=[w for w in out['walls'] if LineString(w['path']).distance(pt)<0.02]
    w=ws[0]; ls=LineString(w['path'])
    # direction of segment
    s=ls.project(pt); p1=ls.interpolate(s-0.01); p2=ls.interpolate(s+0.01)
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    seg=LineString([(pt.x-dx*dd['width']/2,pt.y-dy*dd['width']/2),(pt.x+dx*dd['width']/2,pt.y+dy*dd['width']/2)])
    rects=seg.buffer(w['thickness']/2+0.05,cap_style=2)
    names=[]
    for lab in out['labels']:
        hit=[p for p in parts if p.contains(Point(lab['at']))][0]
        if hit.intersects(rects): names.append((lab['type'],lab.get('unit')))
    print(dd['kind'],names)
