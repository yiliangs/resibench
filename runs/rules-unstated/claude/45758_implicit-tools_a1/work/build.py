import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from geo import d, tg, tl
F=0.45
W=[]  # (path, t) local
def w(t,*pts): W.append(([list(p) for p in pts],t))
# lobby / core walls
w(.3,(8.45,11.15),(13.02,11.15))
w(.3,(8.45,9.02),(8.45,21.04))
w(.3,(13.02,11.15),(13.02,21.04))
w(0,(13.02,11.15),(13.02,9.02))
w(.3,(8.45,17.21),(13.02,17.21))
w(.34,(11.72,15.3),(11.72,17.21))
# U0 (SW)
w(.25,(-1.24,14.7),(8.45,14.7))
w(.3,(-1.24,12.6),(2.6,12.6))
w(.15,(2.6,12.6),(6.0,12.6))
w(.3,(2.6,12.6),(2.6,14.7))
w(.15,(3.6,7.18),(3.6,10.5))
w(0,(3.6,10.5),(3.6,12.6))
w(.15,(3.6,10.5),(8.45,10.5))
w(.12,(6.0,10.5),(6.0,14.7))
# U2 (NW + wing)
w(.12,(2.4,15.85),(8.45,15.85))
w(.12,(2.4,14.7),(2.4,18.6))
w(.12,(-1.24,18.6),(3.6,18.6))
w(.12,(5.0,17.4),(8.45,17.4))
w(.12,(3.6,18.6),(3.6,21.26))
w(.12,(5.0,17.4),(5.0,21.26))
w(.12,(5.0,19.6),(8.45,19.6))
w(0,(-1.24,21.26),(3.6,21.26))
w(.15,(3.6,21.26),(7.3,21.26))
w(.3,(-2.5,23.2),(0.4,23.2),(0.4,25.74))
w(.12,(3.6,21.26),(3.6,25.74))
# U1 (east)
w(.15,(13.02,12.3),(16.4,12.3))
w(.3,(16.4,12.3),(19.89,12.3))
w(.12,(14.5,12.3),(14.5,16.6))
w(.12,(14.5,18.0),(14.5,21.04))
w(.3,(16.4,12.3),(16.4,16.6))
w(.12,(16.4,16.6),(16.4,21.04))
w(.12,(14.5,16.6),(16.4,16.6))
w(.3,(16.4,16.6),(19.89,16.6))
w(.12,(14.5,18.0),(16.4,18.0))
L=[]
def lab(x,y,t,u=None): L.append(([x,y],t,u))
lab(10.7,14.4,'corridor')
# U0
lab(1.0,9.8,'living',0); lab(0.5,13.7,'balcony',0); lab(4.3,13.7,'bathroom',0)
lab(4.8,11.6,'kitchen',0); lab(5.8,8.8,'bedroom',0); lab(7.2,12.6,'corridor',0)
# U2
lab(0.5,16.6,'bedroom',2); lab(1.0,19.9,'kitchen',2); lab(5.0,15.3,'storeroom',2)
lab(6.5,16.6,'corridor',2); lab(6.7,18.5,'bathroom',2); lab(6.7,20.4,'bathroom',2)
lab(2.0,23.5,'living',2); lab(-1.2,24.6,'balcony',2); lab(5.4,23.5,'bedroom',2)
# U1
lab(10.7,10.1,'kitchen',1); lab(17.0,9.8,'living',1); lab(13.75,15.6,'corridor',1)
lab(15.45,14.4,'bathroom',1); lab(18.2,14.4,'balcony',1); lab(15.45,19.6,'bathroom',1)
lab(18.2,18.9,'bedroom',1); lab(10.7,19.2,'bedroom',1)
D=[]
def door(x,y,wd,k='room'): D.append(([x,y],wd,k))
door(8.45,14.07,.9,'entrance'); door(8.45,16.45,.9,'entrance'); door(13.02,14.4,.95,'entrance')
door(7.25,10.5,.8); door(6.0,11.6,.9); door(6.0,13.65,.8); door(0.8,12.6,.9)
door(4.0,15.85,.8); door(2.4,16.65,.8); door(3.0,18.6,.8); door(4.3,21.26,.8)
door(5.0,18.5,.8); door(5.0,20.4,.7); door(0.4,24.4,.9)
door(13.75,12.3,.9); door(14.5,15.6,.8); door(14.5,18.9,.7); door(13.02,19.2,.8); door(16.4,17.3,.8); door(18.3,12.3,.9)
out={"facade":F,
 "walls":[{"path":[list(tg(p)) for p in pa],"thickness":t} for pa,t in W],
 "labels":[dict({"at":list(tg(p)),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":list(tg(p)),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
