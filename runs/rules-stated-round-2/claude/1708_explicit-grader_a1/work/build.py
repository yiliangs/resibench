import json,math,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import d, tl, tg
F=0.3
Y2=float(sys.argv[1]) if len(sys.argv)>1 else 19.3
W=[]  # (path, t) local
def w(t,*pts): W.append(([list(p) for p in pts],t))
# unit 0
w(0.45,(2.85,9.3),(15.4,9.3))
w(0.12,(9.2,-0.25),(9.2,9.3))
w(0.12,(10.6,-0.25),(10.6,9.3))
w(0.12,(9.2,2.0),(10.6,2.0))
w(0,(2.85,5.2),(6.4,5.2))
w(0.12,(6.4,5.2),(9.2,5.2))
w(0.12,(6.4,5.2),(6.4,9.3))
w(0.12,(6.4,6.9),(9.2,6.9))
w(0.12,(10.6,3.2),(15.4,3.2))
w(0.12,(10.6,6.2),(15.4,6.2))
# corridor / stair
w(0.2,(9.15,9.3),(9.15,24.0))
w(0.2,(9.15,16.5),(11.84,16.5))
w(0.15,(11.84,11.79),(11.84,17.9))
w(0.15,(11.76,11.79),(15.4,11.79))
# unit 2
w(0.12,(6.7,9.3),(6.7,13.5))
w(0.12,(6.7,11.5),(9.15,11.5))
w(0.12,(2.85,13.5),(9.15,13.5))
w(0,(2.85,17.3),(9.15,17.3))
w(0.2,(2.85,Y2),(9.15,Y2))
# unit 1
w(0.12,(10.75,17.9),(15.4,17.9))
w(0.12,(10.75,17.9),(10.75,26.45))
w(0.12,(10.75,19.9),(12.5,19.9))
w(0.12,(12.5,17.9),(12.5,19.9))
w(0.12,(10.75,22.9),(15.4,22.9))
w(0.12,(9.15,24.0),(10.75,24.0))
w(0.2,(8.8,22.305),(9.47,22.305))
w(0.12,(7.0,Y2),(7.0,21.9))
w(0,(2.85,21.9),(7.0,21.9))
w(0.12,(7.0,21.9),(9.15,21.9))
L=[]
def lab(p,t,u=None): L.append((p,t,u))
lab((6,2),'living',0); lab((4.7,7),'kitchen',0); lab((7.8,8),'bathroom',0); lab((7.8,6),'storeroom',0)
lab((9.9,1),'bathroom',0); lab((9.9,6),'corridor',0); lab((13,1.5),'bedroom',0); lab((13,4.7),'bedroom',0); lab((13,7.6),'bedroom',0)
lab((9.9,13),'corridor')
lab((4.8,11.5),'bedroom',2); lab((7.9,10.5),'bathroom',2); lab((7.9,12.5),'corridor',2); lab((6,15.4),'living',2); lab(((6,(17.3+Y2)/2)),'kitchen',2)
lab((13.5,14.5),'bedroom',1); lab((11.5,18.9),'bathroom',1); lab((13.8,21),'bedroom',1); lab((13,24.6),'bedroom',1)
lab((9.9,20),'corridor',1); lab((6,24.5),'living',1); lab((5,20.6),'kitchen',1); lab((8.1,20.6),'bathroom',1)
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
door((10.02,9.3),0.95,'entrance'); door((9.2,8.0),0.85); door((9.2,6.05),0.85); door((9.2,3.6),0.9)
door((10.6,7.6),0.85); door((10.6,4.7),0.85); door((10.6,2.6),0.85); door((9.9,2.0),0.85)
door((9.15,12.5),0.95,'entrance'); door((6.7,12.5),0.85); door((7.9,11.5),0.85); door((7.9,13.5),0.9)
door((9.95,16.5),0.95,'entrance'); door((11.84,17.25),0.85); door((10.75,18.9),0.85); door((9.15,(Y2+21.9)/2),0.85)
door((10.75,21.3),0.85); door((10.75,23.45),0.85); door((9.9,24.0),0.9)
out={"facade":F,
 "walls":[{"path":[list(tg(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=list(tg(p)),type=t,**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":list(tg(p)),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# check
plate=Polygon(d['outline']); inner=plate.buffer(-F,join_style=2)
ws=[LineString(o['path']).buffer(o['thickness']/2,cap_style=2,join_style=2) for o in out['walls'] if o['thickness']>0]
cores=[]
for c in d['cores']:
    P=c['polygon']; cores.append(Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P))
free=inner.difference(unary_union(ws+cores))
# zero walls split
for o in out['walls']:
    if o['thickness']==0: free=free.difference(LineString(o['path']).buffer(0.001))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for p,t,u in L:
    g=Point(tg(p)); hit=[i for i,q in enumerate(parts) if q.contains(g)]
    if not hit: print('LABEL MISS',p,t,u); continue
    i=hit[0]; 
    if i in used: print('DUP',p,t)
    used.add(i); q=parts[i]
    r=q.minimum_rotated_rectangle; 
    import itertools
    cs=list(r.exterior.coords); a=LineString(cs[:2]).length; b=LineString(cs[1:3]).length
    print(f"{str(u):4} {t:10} {q.area:6.2f}  {min(a,b):.2f}x{max(a,b):.2f}")
    if t!='balcony': tot[u]=tot.get(u,0)+q.area
print(tot)
for i,q in enumerate(parts):
    if i not in used and q.area>0.05: print('unlabeled',q.area,[tl(c) for c in list(q.exterior.coords)[:4]])
U={}
for p,t,u in L:
    g=Point(tg(p)); hit=[q for q in parts if q.contains(g)]
    if hit and u is not None and t!='balcony': U.setdefault(u,[]).append(hit[0])
for u,qs in U.items():
    un=unary_union(qs); print('hull',u, un.area/un.convex_hull.area)
for i,c in enumerate(cores):
    for p,t,u in L:
        g=Point(tg(p)); hit=[q for q in parts if q.contains(g)]
        if hit and hit[0].distance(c)<0.02 and u is not None: print('CORE CONTACT',i,t,u)
