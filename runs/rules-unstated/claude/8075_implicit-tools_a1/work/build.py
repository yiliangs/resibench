import math,json
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
exec(open("geo.py").read().replace("print(","pass  #("))
F=0.4
W=[] # (path local, thickness)
def w(path,t): W.append(([tuple(p) for p in path],t))
L=[];D=[]
def lab(p,t,u=None): L.append((p,t,u))
def door(p,wd,k='room'): D.append((p,wd,k))
DM=0.25; P=0.12
# core walls (core u 6.84-10.5, v 6.5-10.19)
cw=6.84-0.135; ce=10.5+0.135; cn=10.19+0.135
w([(cw,4.9),(cw,cn),(ce,cn),(ce,4.9)],DM)
# demising south band
w([(3.8,-0.2),(3.8,4.9),(13.6,4.9),(13.6,-0.2)],DM)
w([(8.67,cn),(8.67,15.3)],DM)
# unit 0
w([(-0.2,4.9),(3.8,4.9)],P)
w([(2.6,4.9),(2.6,7.6)],P)
w([(-0.2,7.6),(cw,7.6)],P)
w([(2.6,6.3),(4.2,6.3),(4.2,7.6)],P)
w([(-0.2,9.9),(cw,9.9)],0)
LGY=11.4; LG0=3.6
w([(-0.2,LGY),(LG0,LGY),(LG0,15.7)],0.3)
lab((2,2.5),'bedroom',0); lab((1.5,6.2),'bathroom',0); lab((5.4,5.7),'corridor',0)
lab((3.4,7.0),'storeroom',0); lab((3,8.7),'kitchen',0); lab((5.5,12.5),'living',0); lab((2,13.2),'balcony',0)
door((3.1,4.9),0.8); door((2.6,5.6),0.8); door((3.4,6.3),0.7); door((5.6,7.6),0.9); door((LG0,12.4),0.9)
door((cw,5.75),1.0,'entrance')
# unit 2 mirror-ish
X=lambda u: round(17.44-u,3)
w([(X(-0.2),4.9),(13.6,4.9)],P)
w([(X(2.6),4.9),(X(2.6),7.6)],P)
w([(X(-0.2),7.6),(ce,7.6)],P)
w([(X(2.6),6.3),(X(4.2),6.3),(X(4.2),7.6)],P)
w([(X(-0.2),9.9),(ce,9.9)],0)
w([(X(-0.2),LGY),(X(LG0),LGY),(X(LG0),15.7)],0.3)
lab((X(2),2.5),'bedroom',2); lab((X(1.5),6.2),'bathroom',2); lab((12.0,5.7),'corridor',2)
lab((X(3.4),7.0),'storeroom',2); lab((X(3),8.7),'kitchen',2); lab((11.5,12.5),'living',2); lab((X(2),13.2),'balcony',2)
door((X(3.1),4.9),0.8); door((X(2.6),5.6),0.8); door((X(3.4),6.3),0.7); door((11.8,7.6),0.9); door((X(LG0),12.4),0.9)
door((ce,5.75),1.0,'entrance')
# unit 1
w([(8.7,-0.2),(8.7,2.6)],0)
w([(8.7,2.6),(8.7,4.9)],P)
w([(8.7,2.6),(10.5,2.6)],0)
w([(10.5,4.9),(10.5,2.6),(13.6,2.6)],P)
lab((6,2.5),'living',1); lab((11,1.6),'kitchen',1); lab((9.6,3.6),'corridor',1); lab((12,3.7),'bathroom',1)
door((8.7,3.8),0.8); door((10.5,3.7),0.8); door((9.6,4.9),1.0,'entrance')
lab((8.67,5.7),'corridor')
