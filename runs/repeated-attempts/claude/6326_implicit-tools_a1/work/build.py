import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
d=json.load(open('inp.json'))
th=math.atan2(8.49,2.82); c,s=math.cos(th),math.sin(th); O=(0.0,3.84)
def G(u,v): return [round(O[0]+u*s+v*c,2), round(O[1]-u*c+v*s,2)]
def L(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (x*s-y*c, x*c+y*s)
F=0.3; D=0.25; I=0.12; Z=0
W=[]; LB=[]; DR=[]
def w(path,t): W.append((path,t))
def lab(u,v,t,unit=None): LB.append((u,v,t,unit))
def door(u,v,wd,kind='room'): DR.append((u,v,wd,kind))
E0=0.15; E1=12.07  # facade centreline-ish
# core wall offsets (overlap 1cm into core)
def off(face,t,sign): return face+sign*(t/2-0.01)
P=json.load(open('params.json')) if False else {}
Y1=19.7
# ---------- Core A ----------
sA_s=off(7.13,D,-1); sA_n=off(9.66,D,1); eA_e=off(7.73,D,1); eA_n=off(9.18,D,1)
gA=(5.67+5.86)/2
vA=5.85
w([[E0,sA_s],[4.2,sA_s]],D)
w([[4.2,vA],[4.2,7.15]],D)
w([[4.2,vA],[eA_e,vA]],D)
w([[eA_e,vA],[eA_e,10.7],[E1,10.7]],D)
w([[eA_e,eA_n],[gA,eA_n]],D)
w([[gA,eA_n-0.1],[gA,sA_n+0.1]],0.17)
w([[gA+0.05,sA_n],[E0,sA_n]],D)
lab(6.0,6.6,'corridor')
door(4.95,vA,1.0,'entrance')
# ---------- Unit 0 ----------
w([[4.2,0.15],[4.2,vA]],I)
w([[E0,3.75],[4.2,3.75]],I)
w([[4.2,2.7],[eA_e,2.7]],I)
w([[6.4,0.15],[6.4,2.7]],I)
w([[eA_e,0.15],[eA_e,2.7]],I)
w([[5.6,2.7],[5.6,vA]],Z)
w([[eA_e,2.7],[eA_e,vA]],Z)
lab(2.2,1.9,'bedroom',0); lab(2.2,5.2,'bedroom',0)
lab(4.9,4.3,'corridor',0); lab(5.2,1.5,'bathroom',0); lab(7.1,1.5,'storeroom',0)
lab(6.7,4.3,'kitchen',0); lab(9.9,5.0,'living',0)
door(4.2,3.25,0.8); door(4.2,4.8,0.8); door(5.2,2.7,0.8); door(7.1,2.7,0.7)
# ---------- Unit 3 ----------
w([[4.0,sA_n],[4.0,16.5]],I)
w([[E0,13.2],[4.0,13.2]],I)
w([[E0,16.5],[4.0,16.5]],I)
w([[4.0,16.5],[5.5,16.5]],Z)
w([[5.5,sA_n],[5.5,16.5]],I)
w([[5.5,12.0],[eA_e,12.0]],I)
w([[5.5,14.4],[E1,14.4]],I)
w([[eA_e,10.7],[eA_e,14.4]],I)
w([[5.5,16.5],[eA_e,16.5],[eA_e,14.4]],Z)
w([[E0,Y1],[E1,Y1]],D)
lab(2.1,11.5,'bedroom',3); lab(2.1,14.8,'bedroom',3); lab(9.9,12.7,'bedroom',3)
lab(4.75,12.5,'corridor',3); lab(6.7,10.8,'bathroom',3); lab(6.7,13.2,'bathroom',3)
lab(6.7,15.4,'kitchen',3); lab(8.0,18.0,'living',3)
door(4.9,sA_n,1.0,'entrance'); door(4.0,11.6,0.8); door(4.0,14.9,0.8)
door(5.5,10.9,0.8); door(5.5,13.2,0.8); door(9.9,14.4,0.8)
# ---------- Core B ----------
sB_s=off(29.54,D,-1); sB_n=off(32.05,D,1); eB_e=off(7.76,D,1); eB_n=off(31.59,D,1)
gB=(5.70+5.89)/2
vB=28.0
w([[E0,sB_s],[4.2,sB_s]],D)
w([[4.2,vB],[4.2,29.56]],D)
w([[4.2,vB],[eB_e,vB]],D)
w([[eB_e,vB],[eB_e,eB_n],[gB,eB_n]],D)
w([[gB,eB_n-0.1],[gB,sB_n+0.1]],0.17)
w([[gB+0.05,sB_n],[E0,sB_n]],D)
w([[eB_e,30.5],[E1,30.5]],D)
lab(6.0,28.8,'corridor')
door(4.95,vB,1.0,'entrance')
# ---------- Unit 4 ----------
w([[4.2,22.3],[4.2,vB]],I)
w([[E0,22.3],[5.7,22.3]],I)
w([[E0,25.9],[4.2,25.9]],I)
w([[5.7,22.3],[5.7,vB]],I)
w([[5.7,23.6],[eB_e,23.6]],I)
w([[5.7,25.7],[eB_e,25.7]],I)
w([[eB_e,23.6],[eB_e,vB]],I)
w([[5.7,22.3],[5.7,21.0],[eB_e,21.0],[eB_e,23.6]],Z)
w([[eB_e,26.4],[E1,26.4]],I)
lab(2.1,24.0,'bedroom',4); lab(2.1,27.6,'bedroom',4); lab(9.9,28.2,'bedroom',4)
lab(4.95,25.0,'corridor',4); lab(6.8,26.9,'bathroom',4); lab(6.8,24.6,'bathroom',4)
lab(6.8,22.3,'kitchen',4); lab(3.0,21.0,'living',4)
door(4.2,24.2,0.8); door(4.2,27.2,0.8); door(5.7,26.9,0.8); door(5.7,24.6,0.8); door(9.9,26.4,0.8)
door(4.95,22.3,0.9)
# ---------- Unit 2 ----------
w([[4.2,sB_n],[4.2,38.9]],I)
w([[E0,35.4],[4.2,35.4]],I)
w([[5.7,sB_n],[5.7,36.6]],I)
w([[5.7,34.4],[eB_e,34.4]],I)
w([[4.2,36.6],[5.7,36.6]],Z)
w([[5.7,36.6],[eB_e,36.6]],I)
w([[eB_e,eB_n],[eB_e,36.6]],I)
w([[eB_e,36.6],[eB_e,39.45]],Z)
sC_s=off(39.06,D,-1); sC_n=off(41.54,D,1); sC_e=off(5.82,D,1)
w([[E0,sC_s],[sC_e,sC_s]],D)
w([[sC_e,39.45],[E1,39.45]],D)
lab(2.1,33.8,'bedroom',2); lab(2.1,37.1,'bedroom',2)
lab(4.95,34.5,'corridor',2); lab(6.8,33.2,'bathroom',2); lab(6.8,35.5,'storeroom',2)
lab(6.0,37.6,'kitchen',2); lab(9.9,34.0,'living',2)
door(4.95,sB_n,1.0,'entrance'); door(4.2,34.0,0.8); door(4.2,36.0,0.8); door(5.7,33.2,0.8); door(5.7,35.5,0.7)
# ---------- Unit 1 ----------
w([[sC_e,sC_s-0.12],[sC_e,sC_n]],D)
w([[sC_e+0.05,sC_n],[E0,sC_n]],D)
w([[sC_e,sC_n],[sC_e,47.6]],I)
w([[E0,43.8],[sC_e,43.8]],I)
w([[4.2,sC_n],[4.2,43.8]],I)
w([[sC_e,41.4],[E1,41.4]],Z)
lab(2.1,42.7,'bathroom',1); lab(5.0,42.7,'corridor',1); lab(3.0,45.6,'bedroom',1)
lab(9.0,40.5,'kitchen',1); lab(9.0,44.5,'living',1)
door(5.0,sC_n,1.0,'entrance'); door(4.2,42.7,0.8); door(5.0,43.8,0.9); door(sC_e,42.7,0.9)
out={"facade":F,
 "walls":[{"path":[G(*p) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict({"at":G(u,v),"type":t},**({} if un is None else {"unit":un})) for u,v,t,un in LB],
 "doors":[{"at":G(u,v),"width":wd,"kind":k} for u,v,wd,k in DR]}
json.dump(out,open('layout.json','w'))
