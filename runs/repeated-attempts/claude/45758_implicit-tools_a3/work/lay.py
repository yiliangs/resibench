import json,math,zlib,struct,sys
from geo import O,cores,rot,TH
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
import shapely
F=0.3
D=0.25; I=0.12
W=[]
def w(path,t): W.append((path,t))
# ---- shared / core walls
w([(-1.28,13.55),(8.5,13.55)],D)            # A top / corridor / B1
w([(8.5,8.935),(8.5,13.55)],D)              # A east / loggia
w([(8.5,13.40),(10.76,11.11),(13.0,13.38)],D) # stair diag
w([(13.01,8.935),(13.01,21.1)],D)             # C west
w([(4.0,13.55),(4.0,15.415)],D)             # corridor west end
w([(4.0,15.415),(9.84,15.415),(9.84,18.6),(7.4,18.6),(7.4,21.1)],D)
w([(9.84,17.175),(13.0,17.175)],D)
w([(11.74,15.29),(11.74,17.175)],0.32)
w([(9.84,16.96),(11.74,16.96)],0.18)
# ---- A
w([(-2.87,11.5),(5.6,11.5)],I)
w([(5.6,11.5),(8.5,11.5)],0)
w([(2.6,7.1),(2.6,11.5)],I)
w([(1.4,11.5),(1.4,13.55)],I)
w([(5.6,11.5),(5.6,13.55)],I)
# ---- B
w([(-1.28,17.5),(3.0,17.5)],I)
w([(3.0,15.415),(4.0,15.415)],I)
w([(3.0,15.415),(3.0,21.0)],I)
w([(-1.28,21.0),(3.0,21.0)],I)
w([(3.0,21.0),(7.4,21.0)],0)
w([(2.5,21.0),(2.5,25.81)],I)
w([(7.0,15.415),(7.0,18.6)],I)
w([(7.0,17.4),(9.84,17.4)],I)
w([(3.0,18.6),(7.4,18.6)],I)
# ---- C
w([(13.0,11.8),(19.97,11.8)],I)
w([(16.6,7.2),(16.6,11.8)],I)
w([(14.6,15.2),(14.6,13.3),(17.6,13.3)],I)
w([(17.6,11.8),(17.6,15.2)],I)
w([(13.0,15.2),(17.6,15.2)],I)
w([(17.6,15.2),(19.97,15.2)],0)
L=[]
def l(x,y,t,u=None): L.append(((x,y),t,u))
l(0.5,9,'bedroom',0); l(5,9.8,'living',0); l(7,12.5,'kitchen',0); l(3.5,12.5,'corridor',0); l(0,12.5,'bathroom',0); l(10.5,10,'balcony',0)
l(1,15.5,'bedroom',1); l(1,19,'bedroom',1); l(5,17,'corridor',1); l(5,20,'kitchen',1); l(5,23.5,'living',1); l(0,23.5,'balcony',1); l(8.4,16.4,'bathroom',1); l(8.4,18,'storeroom',1)
l(14.8,9.8,'bedroom',2); l(18.2,9.5,'bedroom',2); l(13.8,13.0,'corridor',2); l(16,14.2,'bathroom',2); l(18.8,13.5,'kitchen',2); l(16.5,18,'living',2); l(11.3,19,'balcony',2)
l(7,14.4,'corridor')
DR=[]
def d(x,y,wd,k='room'): DR.append(((x,y),wd,k))
d(4.85,13.55,1.0,'entrance'); d(5.6,15.415,1.0,'entrance'); d(13.0,14.35,1.0,'entrance')
d(1.4,12.5,.8); d(2.0,11.5,.9); d(4.2,11.5,.9); d(8.5,10.2,.9)
d(3.0,16.5,.9); d(3.0,18.05,.8); d(5.0,18.6,.9); d(7.0,16.4,.8); d(7.0,17.95,.8); d(2.5,23.4,.9)
d(14.0,11.8,.9); d(17.1,11.8,.8); d(14.6,14.3,.8); d(13.8,15.2,.9); d(13.0,19.5,.9)

def R(p): return [round(v,2) for v in rot(p,-TH)]
out={"facade":F,
 "walls":[{"path":[R(p) for p in pa],"thickness":t} for pa,t in W],
 "labels":[dict(at=R(p),type=t,**({'unit':u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":R(p),"width":wd,"kind":k} for p,wd,k in DR]}
json.dump(out,open('layout.json','w'))
