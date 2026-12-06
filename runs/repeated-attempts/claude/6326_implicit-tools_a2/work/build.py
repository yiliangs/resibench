import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=Polygon(d['outline'])
th=math.degrees(math.atan2(45.29,15.07))
R=affinity.rotate(O,90-th,origin=(0,0)); MINX,MINY=R.bounds[:2]
def tog(u,v):
    p=affinity.rotate(Point(u+MINX,v+MINY),-(90-th),origin=(0,0))
    return [round(p.x,2),round(p.y,2)]
F=0.4
W=[];L=[];D=[]
def w(path,t=0.12): W.append((path,t))
def lab(u,v,t,unit=None): L.append((u,v,t,unit))
def door(u,v,wd=0.8,k='room'): D.append((u,v,wd,k))
XW,XE,YS,YN=2.0,13.82,0.2,47.55
C=0.25  # core wall
DM=0.25 # demising
# ---- core rings
# stair A + lift
w([[XW,7.01],[9.65,7.01],[9.65,9.79]],C)
w([[XW,9.79],[XE,9.79]],C)
# stair B + lift
w([[XW,29.43],[XE,29.43]],C)
w([[XW,32.19],[9.69,32.19],[9.69,29.43]],C)
# stair C
w([[XW,38.94],[XE,38.94]],C)
w([[XW,41.67],[7.74,41.67],[7.74,38.94]],C)
# ---- unit 0 (south)
w([[5.9,YS],[5.9,7.01]]); w([[8.2,YS],[8.2,7.01]])
w([[XW,3.7],[5.9,3.7]]); w([[5.9,2.6],[8.2,2.6]])
w([[8.2,5.6],[XE,5.6]],0)
lab(4,1.8,'bedroom',0); lab(4,5.3,'bedroom',0); lab(7,1.4,'bathroom',0); lab(7,4.8,'corridor',0)
lab(11,3,'living',0); lab(11.5,7.8,'kitchen',0)
door(6.9,7.01,1.0,'entrance'); door(5.9,3.15); door(5.9,4.5); door(7.0,2.6,0.7); door(8.2,4.0,0.9)
# ---- units 3/4
VC=19.65
w([[XW,VC],[XE,VC]],DM)
for (a,b,s) in [(9.79,VC,1),(VC,29.43,-1)]:
    unit=3 if s==1 else 4
    w([[5.9,a],[5.9,b]]); w([[8.4,a],[8.4,b]])
    if s==1:
        b1,b2,bath=13.05,16.25,17.3
        w([[XW,b1],[5.9,b1]]); w([[XW,b2],[5.9,b2]]); w([[5.9,bath],[8.4,bath]])
        w([[8.4,16.8],[XE,16.8]],0)
        lab(4,11.4,'bedroom',unit); lab(4,14.6,'bedroom',unit); lab(4,18,'bedroom',unit)
        lab(7.1,13,'corridor',unit); lab(7.1,18.5,'bathroom',unit); lab(11,13,'living',unit); lab(11,18.2,'kitchen',unit)
        door(6.9,9.79,1.0,'entrance'); door(5.9,11.5); door(5.9,14.6); door(5.9,16.78); door(7.1,bath,0.7); door(8.4,11.5,0.9)
    else:
        b1,b2,bath=26.15,22.95,21.9
        w([[XW,b1],[5.9,b1]]); w([[XW,b2],[5.9,b2]]); w([[5.9,bath],[8.4,bath]])
        w([[8.4,22.6],[XE,22.6]],0)
        lab(4,27.8,'bedroom',unit); lab(4,24.5,'bedroom',unit); lab(4,21.3,'bedroom',unit)
        lab(7.1,26,'corridor',unit); lab(7.1,20.8,'bathroom',unit); lab(11,26,'living',unit); lab(11,21.2,'kitchen',unit)
        door(6.9,29.43,1.0,'entrance'); door(5.9,27.7); door(5.9,24.6); door(5.9,22.45); door(7.1,bath,0.7); door(8.4,27.8,0.9)
# ---- unit 2
w([[5.9,32.19],[5.9,38.94]]); w([[8.2,32.19],[8.2,38.94]])
w([[XW,35.3],[5.9,35.3]]); w([[5.9,36.6],[8.2,36.6]])
w([[8.2,33.6],[XE,33.6]],0)
lab(4,37,'bedroom',2); lab(4,33.8,'bedroom',2); lab(7,37.7,'bathroom',2); lab(7,34,'corridor',2)
lab(11,36,'living',2); lab(11.7,31,'kitchen',2)
door(6.9,32.19,1.0,'entrance'); door(5.9,35.9); door(5.9,34.0); door(7.0,36.6,0.7); door(8.2,35.0,0.9)
# ---- unit 1
w([[10.3,38.94],[10.3,41.67]]); w([[7.74,41.67],[10.3,41.67]])
w([[10.3,41.67],[XE,41.67]],0)
w([[XW,43.6],[9.4,43.6]]); w([[9.4,41.67],[9.4,43.6]])
w([[6.4,43.6],[6.4,YN]]); w([[4.0,41.67],[4.0,43.6]])
lab(9,40.3,'bathroom',1); lab(12,40.3,'kitchen',1); lab(3,42.6,'storeroom',1); lab(6.5,42.6,'corridor',1)
lab(4.2,45.5,'bedroom',1); lab(10,45.5,'living',1)
door(6.0,41.67,1.0,'entrance'); door(8.6,41.67,0.7); door(4.0,42.6,0.7); door(5.2,43.6); door(7.9,43.6,0.9)

out={"facade":F,
 "walls":[{"path":[tog(*p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict({"at":tog(u,v),"type":t},**({"unit":un} if un is not None else {})) for u,v,t,un in L],
 "doors":[{"at":tog(u,v),"width":wd,"kind":k} for u,v,wd,k in D]}
open('layout.json','w').write(json.dumps(out))
