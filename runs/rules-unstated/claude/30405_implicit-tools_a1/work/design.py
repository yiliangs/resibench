from base import *
from shapely.geometry import LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split
import json
W=[]; L=[]; D=[]
def w(t,*pts): W.append((t,list(pts)))
def lab(u,v,typ,unit=None): L.append((u,v,typ,unit))
def door(u,v,wd,kind='room'): D.append((u,v,wd,kind))
T=0.25; t=0.12
cA,cB=cores
# core offsets (local)
def xs(core): 
    xs_=sorted(p[0] for p in core.exterior.coords[:-1]); return xs_
aW=13.745-T/2; aE=16.13+T/2   # core A west/east faces approx
bW=31.28-T/2; bE=33.71+T/2
LA=-0.2; LB=-1.7
# ---- core/landing walls
w(T,(aW,6.69),(aW,-5.46))
w(T,(aW,LA),(aE,LA))
w(T,(aE,6.69),(aE,-5.46))
w(T,(bW,5.13),(bW,LB))
w(T,(bW,LB),(bE,LB))
w(T,(bE,5.13),(bE,-7.02))
w(0.2,(23.7,5.13),(23.7,-3.82))
lab(14.95,0.8,'corridor'); lab(32.5,-0.8,'corridor')
# ---- unit 0
w(t,(5.42,3.2),(aW,3.2)); w(t,(10.0,3.2),(10.0,6.69)); w(t,(9.0,0.0),(9.0,3.2))
w(t,(5.42,0.0),(aW,0.0)); w(t,(11.0,1.4),(aW,1.4)); w(t,(11.0,1.4),(11.0,3.2))
w(0,(11.0,-3.85),(11.0,0.0))
lab(7.7,4.9,'bedroom',0); lab(11.8,4.9,'bedroom',0); lab(7.2,1.6,'bedroom',0)
lab(10.0,1.0,'corridor',0); lab(12.3,2.3,'bathroom',0); lab(8.2,-1.9,'living',0); lab(12.3,-2.5,'kitchen',0)
door(aW,0.7,1.0,'entrance'); door(10.0,0.0,0.9); door(12.3,0.0,0.8); door(9.5,3.2,0.8); door(10.5,3.2,0.8)
door(9.0,2.0,0.8); door(11.0,2.3,0.8)
# ---- unit 1
w(t,(aE,LA),(17.9,LA)); w(t,(aE,3.0),(23.7,3.0)); w(t,(19.95,3.0),(19.95,6.69))
w(t,(17.9,LA),(17.9,1.6)); w(0,(17.9,-1.0),(17.9,LA)); w(t,(17.9,1.6),(21.5,1.6))
w(t,(21.5,0.3),(21.5,3.0)); w(t,(21.5,0.3),(23.7,0.3)); w(0,(21.5,-1.0),(21.5,0.3)); w(0,(17.9,-1.0),(21.5,-1.0))
lab(15.0,-3.4,'balcony',1); lab(18.0,4.8,'bedroom',1); lab(21.8,4.8,'bedroom',1); lab(17.1,1.0,'corridor',1)
lab(22.6,1.6,'bathroom',1); lab(19.7,0.3,'kitchen',1); lab(19.5,-2.5,'living',1)
door(aE,0.7,1.0,'entrance'); door(18.0,3.0,0.8); door(20.7,3.0,0.8); door(21.5,2.3,0.8); door(17.1,LA,0.9); door(17.9,0.7,0.8)
door(aE,-3.2,0.9)
w(T,(aW,-1.6),(aE,-1.6)); lab(14.95,-1.0,'storeroom',0); door(aW,-1.0,0.8)
# ---- unit 2
w(t,(23.7,1.5),(bW,1.5)); w(t,(27.4,1.5),(27.4,5.13)); w(t,(25.9,LB),(25.9,1.5))
w(t,(23.7,LB),(27.3,LB)); w(t,(27.3,-5.44),(27.3,0.1)); w(t,(27.3,0.1),(29.6,0.1))
w(t,(29.6,LB),(29.6,0.1)); w(t,(29.6,LB),(bW,LB)); w(0,(27.3,-2.5),(29.6,-2.5)); w(0,(29.6,-2.5),(29.6,LB))
lab(25.5,3.3,'bedroom',2); lab(29.3,3.3,'bedroom',2); lab(24.8,0,'bathroom',2); lab(26.6,0,'corridor',2)
lab(25.5,-3.5,'bedroom',2); lab(28.4,-0.8,'kitchen',2); lab(31.0,-4.5,'living',2)
door(bW,-0.8,1.0,'entrance'); door(26.6,1.5,0.8); door(28.4,1.5,0.8); door(25.9,0.0,0.8); door(26.6,LB,0.8); door(30.4,LB,0.9)
# ---- unit 3
w(t,(bE,1.7),(42.05,1.7)); w(t,(37.15,1.7),(37.15,5.13)); w(t,(35.6,LB),(35.6,0.3)); w(t,(35.6,0.3),(38.1,0.3))
w(t,(38.1,LB),(38.1,1.7)); w(t,(bE,LB),(38.1,LB)); w(0,(38.1,LB),(39.4,LB)); w(T,(39.4,LB),(42.05,LB)); w(T,(39.4,-5.41),(39.4,LB))
lab(35.4,3.3,'bedroom',3); lab(39.5,3.3,'bedroom',3); lab(34.7,0,'corridor',3); lab(36.7,-0.7,'bathroom',3)
lab(40.4,0,'kitchen',3); lab(36.5,-3.5,'living',3); lab(40.6,-3.5,'balcony',3)
door(bE,-0.8,1.0,'entrance'); door(34.7,1.7,0.8); door(37.62,1.7,0.8); door(35.6,-0.7,0.8); door(38.1,1.0,0.8)
door(34.7,LB,0.9); door(40.6,LB,0.9); door(39.4,-3.5,0.9)
