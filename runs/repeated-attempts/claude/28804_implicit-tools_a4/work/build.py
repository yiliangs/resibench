import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=[[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
a=math.atan2(2.59,6.98); ca,sa=math.cos(a),math.sin(a)
def g(p):  # local -> global
    xp,yp=p[0]-2.05,p[1]+3.34
    return [round(xp*ca+yp*sa,2), round(-xp*sa+yp*ca,2)]
F=0.45
T=0.25; t=0.12
W=[ # local paths, thickness
 ([(6.715,4.675),(6.715,13.6)],T),
 ([(9.435,2.85),(9.435,13.6)],T),
 ([(6.715,11.14),(9.435,11.14)],T),
 ([(6.715,4.675),(9.435,4.675)],T),
 # west unit
 ([(5.35,0.8),(5.35,4.675)],0),
 ([(5.35,4.675),(5.35,13.6)],t),
 ([(5.35,4.675),(6.715,4.675)],t),
 ([(-0.1,6.9),(5.35,6.9)],t),
 ([(-0.1,10.05),(5.35,10.05)],t),
 # east unit
 ([(9.435,4.8),(11.0,4.8)],0.15),
 ([(11.0,2.85),(11.0,10.3)],0.15),
 ([(11.0,10.3),(14.6,10.3)],0.15),
 ([(9.435,11.5),(19.2,11.5)],0.15),
 ([(14.6,8.0),(14.6,11.5)],0.15),
 ([(11.0,8.0),(19.2,8.0)],0.15),
 ([(13.2,8.0),(13.2,10.3)],0.15),
 ([(13.6,11.5),(13.6,15.7)],0.15),
 ([(11.0,6.0),(13.7,6.0)],0),
 ([(13.7,2.85),(13.7,6.0)],0),
]
L=[ # local pt, type, unit
 ((7.9,5.6),'corridor',None),
 ((2.5,4.5),'living',1),((7.5,3),'kitchen',1),((6.0,9),'corridor',1),
 ((2.5,8.5),'bedroom',1),((2.5,11.5),'bedroom',1),((8,12.2),'bathroom',1),
 ((10.2,4.1),'storeroom',0),((10.2,8),'corridor',0),((12.3,4.6),'kitchen',0),
 ((16,6),'living',0),((12,9),'bathroom',0),((13.9,9),'bathroom',0),
 ((16.5,9.7),'bedroom',0),((11.5,13.4),'bedroom',0),((16,13.4),'bedroom',0),
]
D=[ # local pt, width, kind
 ((6.715,5.7),1.0,'entrance'),((9.435,5.65),1.0,'entrance'),
 ((5.35,5.8),0.9,'room'),((6.0,4.675),0.8,'room'),((5.35,8.5),0.8,'room'),((5.35,11.0),0.8,'room'),((6.715,12.2),0.8,'room'),
 ((10.25,4.8),0.8,'room'),((11.0,6.9),0.9,'room'),((12.1,10.3),0.8,'room'),((13.9,10.3),0.8,'room'),
 ((14.6,10.9),0.8,'room'),((12.0,11.5),0.8,'room'),((14.1,11.5),0.8,'room'),
]
out={"facade":F,"walls":[{"path":[g(p) for p in pth],"thickness":th} for pth,th in W],
 "labels":[dict(at=g(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":g(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
# check
outline=Polygon(O); inner=outline.buffer(-F,join_style=2)
wallg=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.005)/2,cap_style=2,join_style=2) for w in out['walls']])
free=inner.difference(wallg).difference(Polygon(C))
pieces=list(free.geoms)
tot={}
for lab in out['labels']:
    pt=Point(lab['at']); hit=[p for p in pieces if p.contains(pt)]
    if len(hit)!=1: print('LABEL PROBLEM',lab,len(hit)); continue
    ar=hit[0].area; print(lab['type'],lab.get('unit'),round(ar,2))
    tot[lab.get('unit')]=tot.get(lab.get('unit'),0)+ar
print(tot)
labeled=[p for p in pieces if any(p.contains(Point(l['at'])) for l in out['labels'])]
for p in pieces:
    if p not in labeled: print('unlabeled',round(p.area,3),p.representative_point())
for d in out['doors']:
    pt=Point(d['at']); print(d['kind'],round(wallg.distance(pt),3), 'inwall' if wallg.contains(pt) else 'NOT')
