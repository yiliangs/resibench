import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=[[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
a=math.radians(20.36); ca,sa=math.cos(a),math.sin(a)
def back(p):
    X,Y=p; return [round(X*ca+Y*sa,2), round(-X*sa+Y*ca,2)]
F=0.35
# local walls: (path, t)
W=[
 # public / demising
 ([[4.7,8.3],[4.7,16.74]],0.25),          # unit1 | corridor/core/unit0
 ([[4.7,8.3],[8.96,8.3]],0.25),            # corridor south
 ([[8.96,8.3],[8.96,14.46]],0.25),
 ([[8.3,6.4],[8.3,8.3]],0.25),        # demising east / landing east
 ([[4.7,14.46],[8.96,14.46]],0.25),       # core north / landing north
 ([[4.7,4.33],[4.7,8.3]],0.0),            # unit1 living|kitchen open
 # unit1
 ([[1.66,8.3],[1.66,16.74]],0.12),
 ([[1.66,8.3],[4.7,8.3]],0.12),
 ([[-1.9,13.05],[1.66,13.05]],0.12),
 ([[-1.9,9.45],[1.66,9.45]],0.12),
 ([[1.66,14.5],[4.7,14.5]],0.12),
 ([[3.16,10.44],[3.16,14.5]],0.12),
 ([[3.16,10.44],[4.7,10.44]],0.12),
 ([[3.16,12.45],[4.7,12.45]],0.12),
 # unit0
 ([[7.2,14.46],[7.2,16.74]],0.12),
 ([[7.2,15.82],[16.93,15.82]],0.12),
 ([[11.4,15.82],[11.4,18.81]],0.12),
 ([[8.96,12.14],[13.45,12.14]],0.12),
 ([[10.3,12.14],[10.3,14.46],[13.45,14.46]],0.12),
 ([[12.36,12.14],[12.36,14.46]],0.12),
 ([[13.45,11.44],[13.45,15.82]],0.12),
 ([[13.45,11.44],[16.93,11.44]],0.12),
 ([[8.96,9.36],[11.9,9.36],[11.9,6.42]],0.0),
]
LBL=[
 ([0,11.2],'bedroom',1),([0,14.8],'bedroom',1),([0,7.3],'living',1),([6.2,6.5],'kitchen',1),
 ([2.4,11.5],'corridor',1),([3.9,15.5],'bathroom',1),([3.9,11.45],'storeroom',1),([3.9,13.45],'bathroom',1),
 ([7.9,9.0],'corridor',None),
 ([6.0,15.5],'bathroom',0),([9.3,17.3],'bedroom',0),([14.1,17.3],'bedroom',0),([15.1,13.6],'bedroom',0),
 ([9.6,13.3],'corridor',0),([11.3,13.3],'bathroom',0),([12.9,13.3],'storeroom',0),([10.5,7.9],'kitchen',0),([14.5,9.6],'living',0),
]
D=[
 ([4.7,9.1],1.0,'entrance'),([8.96,13.3],1.0,'entrance'),
 ([2.6,8.3],0.9,'room'),([1.66,11.2],0.9,'room'),([1.66,13.7],0.9,'room'),([2.4,14.5],0.9,'room'),
 ([3.16,11.45],0.8,'room'),([3.16,13.45],0.8,'room'),
 ([7.2,15.16],0.9,'room'),([9.6,15.82],0.9,'room'),([12.6,15.82],0.9,'room'),([13.45,15.16],0.9,'room'),
 ([9.65,12.14],0.9,'room'),([11.33,14.46],0.8,'room'),([12.9,14.46],0.8,'room'),
]
out={"facade":F,
 "walls":[{"path":[back(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict({"at":back(p),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in LBL],
 "doors":[{"at":back(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
# check
OL=Polygon(O); inner=OL.buffer(-F,join_style=2)
solids=[OL.difference(inner)]
for w in out['walls']:
    if w['thickness']>0: solids.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
core=Polygon(C)
solids.append(core)
lines=[LineString(w['path']) for w in out['walls'] if w['thickness']==0]
free=OL.difference(unary_union(solids))
# split by zero lines
import shapely
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
from shapely.ops import split
for ln in lines:
    np=[]
    for p in parts:
        np+=list(split(p,ln.buffer(0.001).exterior if False else ln).geoms)
    parts=np
tot={}
used=set()
for l in out['labels']:
    pt=Point(l['at']); hit=[i for i,p in enumerate(parts) if p.contains(pt)]
    if len(hit)!=1: print('LABEL PROBLEM',l,hit); continue
    i=hit[0]; 
    if i in used: print('DUP',l)
    used.add(i)
    ar=parts[i].area; print(l['type'],l.get('unit'),round(ar,2))
    tot[l.get('unit')]=tot.get(l.get('unit'),0)+ar
print({k:round(v,1) for k,v in tot.items()})
for i,p in enumerate(parts):
    if i not in used and p.area>0.05: print('unlabeled',round(p.area,3),p.representative_point())
# doors in walls
for d in out['doors']:
    pt=Point(d['at']); best=min(((LineString(w['path']).distance(pt),w['thickness']) for w in out['walls'] if w['thickness']>0))
    if best[0]>0.01: print('door off wall',d,best)
# core touches
for i in used:
    if parts[i].distance(core)<0.01: print('touch core', [l for l in out['labels'] if parts[i].contains(Point(l['at']))])
