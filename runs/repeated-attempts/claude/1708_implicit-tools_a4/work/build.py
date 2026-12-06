import json,math
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
from geo import d,toG,toL
F=0.45
W=[]  # (path_local, t)
def w(path,t=0.12): W.append(([tuple(p) for p in path],t))
WF=2.9; EF=15.4; SF=-0.2; NF=26.4
# stair ring (south+west faces) + unit2/lobby wall
# demising unit0/unit2
w([(WF,8.95),(10.44,8.95),(10.44,9.245)],0.25)
# demising unit2|lobby / unit1
w([(WF,17.1),(10.375,17.1)],0.25); w([(10.375,16.6),(EF,16.6)],0.25)
# ---- unit 0 (south)
w([(WF,4.12),(6.9,4.12)],0)
w([(6.9,4.12),(EF,4.12)])
w([(9.0,SF),(9.0,4.12)]); w([(12.1,SF),(12.1,4.12)])
w([(6.9,4.12),(6.9,8.95)])
w([(6.9,5.46),(10.4,5.46)]); w([(12.1,5.46),(EF,5.46)])
w([(13.3,4.12),(13.3,5.46)])
w([(8.7,5.46),(8.7,8.95)]); w([(10.4,5.46),(10.4,8.95)])
w([(12.1,5.46),(12.1,9.245)])
# ---- unit 2
w([(7.9,11.5),(10.42,11.5)])
w([(7.9,8.95),(7.9,12.5)])
w([(7.9,12.5),(7.9,17.1)],0)
w([(WF,12.5),(7.9,12.5)])
w([(7.9,13.3),(10.4,13.3)],0)
# ---- unit 1 (north)
w([(10.4,17.1),(10.4,19.14)]); w([(10.4,20.5),(10.4,22.55)])
w([(12.0,16.6),(12.0,NF)])
w([(12.0,21.0),(EF,21.0)])
w([(6.6,19.14),(10.4,19.14)]); w([(6.6,20.5),(10.4,20.5)])
w([(6.6,17.1),(6.6,22.55)])
w([(3.3,22.55),(10.4,22.55)])
w([(10.4,22.55),(12.0,22.55)],0)
w([(8.4,22.55),(8.4,NF)],0)
L=[]
def lab(p,t,u=None): L.append((p,t,u))
lab((6,2),'living',0); lab((5,6.5),'kitchen',0); lab((10.5,2),'bedroom',0); lab((13.6,2),'bedroom',0)
lab((13.6,7.3),'bedroom',0); lab((7.7,7.2),'bathroom',0); lab((9.55,7.2),'bathroom',0); lab((11.2,7.0),'corridor',0)
lab((14.2,4.8),'storeroom',0)
lab((5.5,10.8),'bedroom',2); lab((9.2,10.4),'bathroom',2); lab((9.1,12.4),'corridor',2); lab((9.1,15.2),'kitchen',2); lab((5.5,14.8),'living',2)
lab((13.5,14.5),'corridor')
lab((4.8,19.8),'bedroom',1); lab((8.5,21.5),'bathroom',1); lab((8.5,18.1),'bathroom',1); lab((11.2,18.5),'corridor',1)
lab((13.5,19.0),'bedroom',1); lab((13.5,23.5),'bedroom',1); lab((10.2,24.4),'kitchen',1); lab((6,24.4),'living',1)
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
door((11.25,9.245),1.0,'entrance'); door((10.40,12.6),1.0,'entrance'); door((11.2,16.6),1.0,'entrance')
door((7.9,4.12),0.9); door((10.5,4.12),0.8); door((12.7,4.12),0.8); door((13.3,4.8),0.7); door((6.9,4.8),0.8)
door((7.8,5.46),0.8); door((9.55,5.46),0.8); door((12.1,7.3),0.8)
door((7.9,12.0),0.8); door((9.1,11.5),0.8)
door((6.6,19.82),0.8); door((8.5,20.5),0.8); door((8.5,19.14),0.8); door((12.0,19.0),0.8); door((12.0,21.75),0.8)
G=lambda pts:[list(toG(p)) for p in pts]
import numpy as np
def off(a,b,dd):
    a=np.array(a);b=np.array(b);v=b-a;n=np.array([v[1],-v[0]])/np.linalg.norm(v)
    return a+n*dd,b+n*dd
def inter(p1,p2,q1,q2):
    p1,p2,q1,q2=map(np.array,(p1,p2,q1,q2));r=p2-p1;s_=q2-q1
    t=np.cross(q1-p1,s_)/np.cross(r,s_);return p1+t*r
# south face going east->west? edge (9.39,10.55)->(14.03,11.12): outward is south: normal (v1,-v0) for a->b east gives (0.57,-4.64) south ok
sa,sb=off((9.39,10.55),(14.03,11.12),0.125)
# west face (8.65,16.23)->(9.38,10.6) : normal (v1,-v0)=(-5.63,-0.73) west ok
wa,wb_=off((8.65,16.23),(9.38,10.6),0.125)
c=inter(sa,sb,wa,wb_)
east=inter(sa,sb,np.array(toG((15.6,0))),np.array(toG((15.6,20))))
top=inter(wa,wb_,np.array(toG((0,17.1))),np.array(toG((10,17.1))))
ring=[[round(float(x),2) for x in p] for p in (east,c,top)]
walls=[{"path":ring,"thickness":0.25}]+[{"path":G(p),"thickness":t} for p,t in W]
# shaft rings in global
cores=[]
for co in d['cores']:
    P=co['polygon']; P=Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P)
    cores.append((co['type'],P))
sh=[P for ty,P in cores if ty=='shaft']
groups=[sh[0],sh[2],sh[1]]
for g,t in zip(groups,[0.1,0.1,0.12]):
    r=g.buffer(t/2,join_style=2).exterior.coords
    pts=[[round(x,2),round(y,2)] for x,y in r]
    walls.append({"path":pts,"thickness":t})
out={"facade":F,"walls":walls,
 "labels":[dict(at=list(toG(p)),type=t,**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":list(toG(p)),"width":wd,"kind":k} for p,wd,k in D]}
open('layout.json','w').write(json.dumps(out))
