import json,math
from geo import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
F=0.3
W=[ # local coords: path, thickness
 ([[0.15,6.1],[12.57,6.1]],0.2),
 ([[4.55,6.1],[4.55,9.8]],0.2),
 ([[0.15,9.8],[7.7,9.8]],0.2),
 ([[7.7,6.1],[7.7,9.8]],0.2),
 # U0
 ([[6.43,0.15],[6.43,6.1]],0.3),
 ([[6.43,2.3],[8.6,2.3]],0.1),
 ([[8.6,0.15],[8.6,6.1]],0.12),
 ([[8.6,3.3],[12.57,3.3]],0.12),
 ([[0.15,3.6],[2.8,3.6],[2.8,6.1]],0),
 # U1
 ([[7.7,8.6],[10.25,8.6]],0.12),
 ([[8.9,8.6],[8.9,11.65]],0.1),
 ([[5.8,11.65],[12.56,11.65]],0.1),
 ([[5.8,9.8],[5.8,14.75]],0.12),
 ([[7.3,11.65],[7.3,14.75]],0.1),
 ([[3.3,14.75],[3.3,12.3],[5.8,12.3]],0),
]
L=[([2,1.8],'living',0),([1.4,4.8],'kitchen',0),([2.4,7.9],'balcony',0),([7.5,1.2],'bathroom',0),
   ([7.5,4.5],'corridor',0),([10.6,1.8],'bedroom',0),([10.6,4.6],'bedroom',0),
   ([6.9,8.0],'corridor',None),
   ([2,11],'living',1),([4.5,13.5],'kitchen',1),([7.3,10.5],'corridor',1),([9,7.4],'bathroom',1),
   ([10.7,10.1],'bedroom',1),([9.8,13.2],'bedroom',1),([6.55,13.2],'storeroom',1)]
D=[([7.08,6.1],0.9,'entrance'),([7.0,9.8],1.0,'entrance'),
   ([3.6,6.1],0.9,'room'),([6.43,3.0],0.9,'room'),([7.5,2.3],0.8,'room'),([8.6,2.8],0.8,'room'),([8.6,4.6],0.8,'room'),
   ([5.8,10.7],0.9,'room'),([8.3,8.6],0.8,'room'),([8.9,10.8],0.8,'room'),([8.1,11.65],0.8,'room'),([6.55,11.65],0.7,'room')]
def R(p): return [round(v,2) for v in bw(p)]
out={"facade":F,"walls":[{"path":[R(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=R(a),type=ty,**({} if u is None else {"unit":u})) for a,ty,u in L],
 "doors":[{"at":R(a),"width":w,"kind":k} for a,w,k in D]}
json.dump(out,open('layout.json','w'))
# check in world coords
op=Polygon(O); inner=op.buffer(-F,join_style=2)
solid=[op.difference(inner)]+[Polygon(S),Polygon(ST)]
for w in out['walls']:
    if w['thickness']>0: solid.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=3,join_style=2))
    else: solid.append(LineString(w['path']).buffer(0.001,cap_style=3))
free=op.difference(unary_union(solid))
tot={}
for l in out['labels']:
    pt=Point(l['at']); g=[g for g in free.geoms if g.contains(pt)]
    a=g[0].area if g else None
    print(l['type'],l.get('unit'),a and round(a,2))
    if a: tot[l.get('unit')]=tot.get(l.get('unit'),0)+(a if l['type']!='balcony' else 0)
print(tot)
lab=[g for g in free.geoms if not any(g.contains(Point(l['at'])) for l in out['labels'])]
print('unlabelled',[round(g.area,3) for g in lab])
import numpy as np
for (a,w,k) in D:
    # find wall
    for path,t in W:
        ls=LineString(path)
        if ls.distance(Point(a))<1e-6:
            for s0,s1 in zip(path,path[1:]):
                if LineString([s0,s1]).distance(Point(a))<1e-6:
                    dvec=np.subtract(s1,s0);dvec=dvec/np.linalg.norm(dvec);n=np.array([-dvec[1],dvec[0]])
            res=[]
            for e in (-w/2,w/2):
                for sgn in (-1,1):
                    p=np.array(a)+dvec*e+n*sgn*(t/2+0.05)
                    pw=Point(R(p)); g=[i for i,gg in enumerate(free.geoms) if gg.contains(pw)]
                    res.append(g)
            print(a,k,res)
