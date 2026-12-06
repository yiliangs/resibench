import json,math,sys
sys.path.insert(0,'tools')
from loc import G,L,d
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
F=0.4
WB=[(3.54,6.91),(10.5,13.9),(20.77,24.25)]; EB=[(31.44,34.92),(39.0,42.47),(48.97,52.44)]
def S(u):
    if u<24.25: return 0.43 if any(a<u<b for a,b in WB) else 1.3
    if u<28: return 1.32
    return 1.43 if any(a<u<b for a,b in EB) else 2.3
def N(u): return 13.28 if u<27.68 else 14.27
P,I=0.25,0.12
W=[];LB=[];D=[]
def w(path,t): W.append((path,t))
def lab(u,v,t,unit=None): LB.append((u,v,t,unit))
def door(u,v,wd,k='room'): D.append((u,v,wd,k))
# ---- A unit 5
A=5
w([(12.4,S(12.4)),(12.4,N(12.4))],P)
w([(6.2,S(6.2)),(6.2,N(6.2))],I)
w([(3.3,10.0),(6.2,10.0)],0)
w([(6.2,5.8),(12.4,5.8)],I)
w([(6.2,7.2),(8.3,7.2)],I); w([(10.4,7.2),(12.4,7.2)],I)
w([(9.3,S(9.3)),(9.3,5.8)],I)
w([(6.2,9.4),(12.4,9.4)],I)
w([(9.3,9.4),(9.3,N(9.3))],I)
w([(8.3,7.2),(8.3,9.4)],I); w([(10.4,7.2),(10.4,9.4)],I)
lab(2.0,7.3,'living',A); lab(4.8,11.5,'kitchen',A); lab(9.3,6.5,'corridor',A)
lab(7.7,3.5,'bedroom',A); lab(10.9,3.5,'bedroom',A); lab(7.25,8.3,'bathroom',A); lab(11.4,8.3,'bathroom',A)
lab(7.7,11.2,'bedroom',A); lab(10.9,11.2,'bedroom',A)
door(12.4,6.65,0.9,'entrance'); door(6.2,6.5,0.9); door(7.8,5.8,0.8); door(10.9,5.8,0.8)
door(7.25,7.2,0.8); door(11.4,7.2,0.8); door(8.8,9.4,0.8); door(9.85,9.4,0.8)
# ---- S1 unit 0
U=0
w([(12.4,6.05),(18.875,6.05)],P)
w([(18.875,S(18.875)),(18.875,N(18.875))],P)
w([(16.6,S(16.6)),(16.6,3.9)],0)
w([(16.6,3.9),(18.875,3.9)],I); w([(16.6,3.9),(16.6,6.05)],I)
w([(14.8,6.05),(14.8,4.4),(16.6,4.4)],0)
lab(14.0,3.0,'living',U); lab(17.7,2.6,'kitchen',U); lab(17.7,4.9,'bathroom',U); lab(15.7,5.15,'corridor',U)
door(15.7,6.05,0.9,'entrance'); door(16.6,5.15,0.8)
lab(16.5,7.2,'corridor')
# ---- B unit 1
B=1
w([(27.8,S(27.8)),(27.8,13.6)],P)
w([(18.875,5.8),(27.8,5.8)],I)
w([(25.0,S(25.0)),(25.0,5.8)],0)
w([(18.875,7.2),(21.3,7.2)],I); w([(22.6,7.2),(27.8,7.2)],I)
w([(18.875,9.4),(22.6,9.4)],I)
w([(21.3,7.2),(21.3,9.4)],I)
w([(22.6,7.2),(22.6,N(22.6))],I); w([(25.2,7.2),(25.2,N(25.2))],I)
lab(21.5,3.5,'living',B); lab(26.4,3.5,'kitchen',B); lab(23.5,6.5,'corridor',B); lab(20.1,8.3,'bathroom',B)
lab(20.7,11.2,'bedroom',B); lab(23.9,10,'bedroom',B); lab(26.5,10,'bedroom',B)
door(18.875,6.65,0.9,'entrance'); door(22.0,5.8,0.9); door(26.4,5.8,0.8); door(20.1,7.2,0.8)
door(21.95,9.4,0.8); door(23.9,7.2,0.8); door(26.5,7.2,0.8)
# ---- C unit 4
C=4
w([(37.945,6.9),(37.945,N(37.945))],P)
w([(31.6,S(31.6)),(31.6,6.9)],P)
w([(31.6,6.9),(31.6,N(31.6))],I)
w([(31.6,6.9),(46.5,6.9)],P)
w([(31.6,8.35),(33.6,8.35)],I); w([(35.0,8.35),(37.945,8.35)],I)
w([(31.6,10.6),(35.0,10.6)],I)
w([(33.6,8.35),(33.6,10.6)],I); w([(35.0,8.35),(35.0,N(35.0))],I)
w([(27.8,10.6),(31.6,10.6)],0)
lab(29.7,5,'living',C); lab(29.7,12.3,'kitchen',C); lab(34.5,7.6,'corridor',C); lab(32.6,9.4,'bathroom',C)
lab(33.3,12.3,'bedroom',C); lab(36.5,11,'bedroom',C)
door(37.945,7.6,0.9,'entrance'); door(31.6,7.6,0.9); door(32.6,8.35,0.8); door(34.3,10.6,0.8); door(36.4,8.35,0.8)
lab(40.3,8.0,'corridor')
# ---- S2 unit 2
S2=2
w([(46.5,S(46.5)),(46.5,6.9)],P)
w([(37.0,S(37.0)),(37.0,6.9)],0)
w([(37.0,4.8),(39.6,4.8)],0)
w([(39.6,S(39.6)),(39.6,4.8),(41.5,4.8)],I)
w([(41.5,S(41.5)),(41.5,6.9)],I)
lab(34.3,4.7,'living',S2); lab(38.3,3.6,'kitchen',S2); lab(39.2,5.85,'corridor',S2); lab(40.55,3.6,'bathroom',S2); lab(44,4.7,'bedroom',S2)
door(40.3,6.9,0.9,'entrance'); door(40.55,4.8,0.8); door(41.5,5.85,0.8)
# ---- E unit 3
E=3
w([(42.675,6.9),(42.675,N(42.675))],P)
w([(46.5,6.9),(50.0,6.9)],I)
w([(42.675,8.35),(45.0,8.35)],I); w([(47.0,8.35),(50.0,8.35)],I)
w([(45.0,8.35),(45.0,10.6)],I); w([(47.0,8.35),(47.0,10.6)],I); w([(48.5,8.35),(48.5,10.6)],I)
w([(42.675,10.6),(50.0,10.6)],I)
w([(46.0,10.6),(46.0,N(46.0))],I)
w([(50.0,S(50.0)),(50.0,N(50.0))],I)
w([(50.0,10.6),(53.1,10.6)],0)
lab(51.2,5.0,'living',E); lab(51.2,12.3,'kitchen',E); lab(46.0,7.6,'corridor',E); lab(43.8,9.4,'bathroom',E)
lab(47.75,9.4,'bathroom',E); lab(49.25,9.4,'storeroom',E); lab(44.3,12.3,'bedroom',E); lab(48,12.3,'bedroom',E); lab(48.2,4.7,'bedroom',E)
door(42.675,7.6,0.9,'entrance'); door(50.0,7.6,0.9); door(48.2,6.9,0.8); door(43.8,8.35,0.8); door(47.75,8.35,0.8)
door(49.25,8.35,0.8); door(45.5,10.6,0.8); door(46.5,10.6,0.8)

def g(p): q=G(p); return [round(q[0],2),round(q[1],2)]
out={"facade":F,
 "walls":[{"path":[g(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=g((u,v)),type=t,**({"unit":un} if un is not None else {})) for u,v,t,un in LB],
 "doors":[{"at":g((u,v)),"width":wd,"kind":k} for u,v,wd,k in D]}
json.dump(out,open('layout.json','w'))
print('walls',len(W),'labels',len(LB),'doors',len(D))
