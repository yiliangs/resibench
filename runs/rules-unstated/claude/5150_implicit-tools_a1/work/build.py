import json,sys
from geo import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
F=0.4; D=0.3; P=0.12
XS=10.2; XK=13.7
W=[]  # (path, thickness)
def w(path,t): W.append((path,t))
# public corridor / demising
w([(0.35,15.0),(5.9,15.0),(5.9,6.15),(12.39,6.15),(12.39,12.3)],D)
w([(5.9,14.46),(12.3,14.46)],D)
w([(9.025,9.145),(10.97,9.145),(10.97,10.865),(9.025,10.865),(9.025,9.145)],0.14)
w([(8.98,12.26),(12.3,12.26)],0.25)
w([(XS,0.3),(XS,6.15)],D)
# west unit
w([(5.9,6.15),(5.9,5.0)],P)
w([(0.35,5.0),(5.9,5.0)],P)
w([(5.9,0.3),(5.9,5.0)],0)
w([(5.9,3.2),(XS,3.2)],0)
w([(4.2,5.0),(4.2,11.0)],P)
w([(0.35,9.0),(4.2,9.0)],P)
w([(0.35,11.0),(5.9,11.0)],P)
w([(0.2,9.87),(0.7,9.87),(0.7,10.59),(0.2,10.59)],0.1)
# north unit
w([(5.9,15.0),(5.9,24.25)],P)
w([(0.35,20.3),(5.9,20.3)],0)
w([(7.5,14.46),(7.5,18.8)],P)
w([(7.5,18.8),(14.0,18.8)],P)
w([(9.8,14.46),(9.8,18.8)],P)
w([(7.5,16.9),(9.8,16.9)],P)
w([(5.9,20.3),(14.0,20.3)],P)
w([(9.9,20.3),(9.9,24.25)],P)
w([(11.2,18.8),(11.2,20.3)],P)
# east unit
w([(12.39,6.34),(24.5,6.34)],P)
w([(12.39,7.95),(21.4,7.95)],P)
w([(21.4,6.34),(21.4,12.3)],P)
w([(15.7,7.95),(15.7,12.3)],P)
w([(17.9,7.95),(17.9,12.3)],P)
w([(XK,0.3),(XK,6.34)],P)
w([(XK,3.2),(16.9,3.2)],0)
w([(16.9,0.3),(16.9,3.9)],0)
w([(16.9,3.9),(16.9,6.34)],P)
w([(16.9,3.9),(19.2,3.9),(19.2,6.34)],P)
w([(17.41,6.34),(17.41,6.06),(17.93,6.06),(17.93,6.34)],0.1)

L=[]
def lab(x,y,t,u=None): L.append(((x,y),t,u))
lab(6.7,10,'corridor')
# west unit 2
lab(3,2.5,'living',2); lab(8,1.6,'dining',2); lab(8,4.6,'kitchen',2)
lab(5.05,8,'corridor',2); lab(2.2,7,'bedroom',2); lab(2.2,10.2,'bathroom',2); lab(3,13,'bedroom',2)
# north unit 1
lab(3,17.7,'living',1); lab(3,22.3,'kitchen',1); lab(6.7,17.5,'corridor',1)
lab(8.6,15.6,'bathroom',1); lab(8.6,17.8,'bathroom',1); lab(12,16.5,'bedroom',1)
lab(12.6,19.55,'storeroom',1); lab(7.9,22.3,'bedroom',1); lab(12,22.3,'bedroom',1)
# east unit 0
lab(17,7.15,'corridor',0); lab(11.9,3,'bedroom',0); lab(15.3,1.7,'dining',0); lab(15.3,4.8,'kitchen',0)
lab(18.6,5,'bathroom',0); lab(21,2.5,'living',0); lab(23,9.4,'bedroom',0)
lab(14.0,10.2,'bedroom',0); lab(16.8,10.2,'bathroom',0); lab(19.65,10.2,'bedroom',0)
DR=[]
def door(x,y,wd,k='room'): DR.append(((x,y),wd,k))
door(6.72,14.46,1.0,'entrance'); door(5.9,7.1,1.0,'entrance'); door(12.39,7.08,1.0,'entrance')
# west
door(5.05,5.0,0.9); door(5.9,5.55,0.8); door(4.2,7.0,0.9); door(4.2,10.0,0.8); door(5.05,11.0,0.9)
# north
door(5.9,17.6,0.9); door(7.5,15.7,0.8); door(7.5,17.85,0.8); door(10.5,18.8,0.9)
door(11.2,19.55,0.8); door(8.4,20.3,0.9); door(10.6,20.3,0.9)
# east
door(13.1,6.34,0.9); door(15.3,6.34,0.9); door(18.6,6.34,0.8); door(20.3,6.34,1.0)
door(21.4,7.15,0.9); door(14.0,7.95,0.9); door(16.8,7.95,0.8); door(19.0,7.95,0.9)

r2=lambda v: round(v,2)
G=lambda p:[r2(c) for c in toG(p)]
out={"facade":F,
 "walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=G(a),type=t,**({"unit":u} if u is not None else {})) for a,t,u in L],
 "doors":[{"at":G(a),"width":wd,"kind":k} for a,wd,k in DR]}
json.dump(out,open('layout.json','w'))
