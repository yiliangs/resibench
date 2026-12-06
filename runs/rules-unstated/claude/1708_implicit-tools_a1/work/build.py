import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
F=0.45
W=[]  # (pts local, t)
def w(pts,t): W.append((pts,t))
L=[]  # (pt, type, unit)
def lab(p,t,u=None): L.append((p,t,u))
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
XW=2.95; XE=15.36; YS=-0.25; YN=26.37
# ---- U1 south
w([(XW,10.05),(8.7,10.05)],0.25)
w([(8.7,8.95),(8.7,15.17)],0.2)
w([(8.7,8.95),(10.75,8.95)],0.2)
w([(10.6,9.1),(XE,9.1)],0.4)
w([(8.7,9.57),(9.6,9.57),(9.6,8.95)],0.1)   # duct box shafts 1/3
w([(7.0,YS),(7.0,6.0)],0)
w([(7.0,6.0),(7.0,10.05)],0.12)
w([(XW,6.0),(9.3,6.0)],0.12)
w([(7.0,7.36),(9.3,7.36)],0.12)
w([(9.3,YS),(9.3,3.53)],0)
w([(9.3,3.53),(9.3,6.0)],0.12)
w([(9.3,7.36),(9.3,8.95)],0.12)
w([(9.3,3.53),(11.4,3.53)],0.12)
w([(11.4,YS),(11.4,9.1)],0.12)
w([(11.4,4.6),(XE,4.6)],0.12)
door((10.1,8.95),0.9,'entrance')
door((7.0,6.68),0.8); door((8.3,7.36),0.75); door((9.3,4.85),0.9)
door((11.4,6.6),0.8); door((11.4,4.07),0.8)
lab((5,3),'living',1); lab((8.1,3),'dining',1); lab((10.3,1.7),'kitchen',1)
lab((5,8),'bedroom',1); lab((7.8,8.8),'bathroom',1); lab((8.1,6.7),'corridor',1)
lab((13.3,6.8),'bedroom',1); lab((13.3,2.2),'bedroom',1)
# ---- U2 west middle
Y2=20.9
w([(8.7,15.17),(8.7,Y2)],0.25)
w([(XW,Y2),(8.7,Y2)],0.25)
w([(6.66,10.05),(6.66,16.6)],0.12)
w([(6.66,16.6),(6.66,Y2)],0)
w([(XW,14.36),(6.66,14.36)],0.12)
w([(6.66,12.64),(8.7,12.64)],0.12)
w([(6.66,15.46),(8.7,15.46)],0.12)
w([(6.66,16.6),(8.7,16.6)],0.12)
door((8.7,13.6),0.9,'entrance')
door((6.66,13.4),0.8); door((6.66,14.9),0.8); door((7.65,12.64),0.7); door((7.65,15.46),0.7)
lab((4.9,12.3),'bedroom',2); lab((4.9,17.6),'living',2); lab((7.65,18.7),'kitchen',2)
lab((7.65,11.4),'bathroom',2); lab((7.65,14.0),'corridor',2); lab((7.65,16.0),'storeroom',2)
# ---- corridor
lab((9.9,12.5),'corridor',None)
# ---- U0 north/east
w([(8.7,15.17),(11.92,15.17)],0.18)
w([(11.92,11.84),(11.92,YN)],0.2)
w([(11.82,11.84),(XE,11.84)],0.2)
w([(11.92,16.6),(XE,16.6)],0.12)
w([(11.92,21.0),(XE,21.0)],0.12)
w([(10.34,16.4),(10.34,21.9)],0.12)
w([(8.7,16.4),(10.34,16.4)],0.12)
w([(8.7,19.46),(10.34,19.46)],0.12)
w([(8.7,21.9),(11.92,21.9)],0.12)
w([(8.7,Y2),(8.7,21.9)],0.12)
w([(8.7,21.9),(8.7,YN)],0)
w([(8.82,22.17),(9.53,22.17),(9.53,22.42),(8.82,22.42),(8.82,22.17)],0.06)  # duct box shaft2
door((9.7,15.17),0.95,'entrance')
door((11.92,15.85),0.8); door((11.92,18.5),0.8); door((11.92,21.45),0.8)
door((10.34,17.9),0.7); door((10.34,20.7),0.7); door((11.1,21.9),0.9)
lab((13.6,14),'bedroom',0); lab((13.6,18.5),'bedroom',0); lab((13.6,23.3),'bedroom',0)
lab((9.6,15.8),'corridor',0); 
lab((9.55,17.9),'bathroom',0); lab((9.55,20.7),'bathroom',0)
lab((10.4,24.3),'kitchen',0); lab((6,23.5),'living',0)

out={"facade":F,"walls":[],"labels":[],"doors":[]}
for pts,t in W: out["walls"].append({"path":[list(toG(p)) for p in pts],"thickness":t})
for p,t,u in L:
    d={"at":list(toG(p)),"type":t}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for p,wd,k in D: out["doors"].append({"at":list(toG(p)),"width":wd,"kind":k})
json.dump(out,open('layout.json','w'))
