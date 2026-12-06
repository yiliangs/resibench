import json
from loc import *
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
FAC=0.2
L=Polygon([tol(p) for p in d['outline']])
I=L.buffer(-FAC,join_style=2)
FC=L.buffer(-FAC/2,join_style=2)
F='F'
def ext(p,q):
    # extend from p in direction of q (q may be 'F' -> along axis given as tuple ('F',dir))
    return q
walls=[]
def W(pts,t):
    walls.append((pts,t))
def fx(u,v,du,dv):
    # ray from (u,v) direction to hit facade centerline
    far=LineString([(u,v),(u+du*40,v+dv*40)])
    inter=far.intersection(FC.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda p:Point(u,v).distance(p))
    return (round(best.x,3),round(best.y,3))
def H(v,u0,u1,t,seed=25.0):
    a=fx(u1 if u1!=F else seed,v,-1,0) if u0==F else (u0,v)
    b=fx(u0 if u0!=F else seed,v,1,0) if u1==F else (u1,v)
    W([a,b],t)
def V(u,v0,v1,t,seed=None):
    a=fx(u,v1 if v1!=F else seed,0,-1) if v0==F else (u,v0)
    b=fx(u,v0 if v0!=F else seed,0,1) if v1==F else (u,v1)
    W([a,b],t)
D=0.25; T=0.12; Z=0
labels=[];doors=[]
def lab(u,v,t,unit=None): labels.append(((u,v),t,unit))
def door(u,v,w,k='room'): doors.append(((u,v),w,k))
# ---------- global
VBC=0.35
H(10.95,F,F,D)              # A / landing / B-strip / stair
V(22.6,7.0,10.95,D)         # landing west
H(7.0,F,22.6,T); H(7.0,22.6,27.6,D)
V(27.6,7.0,8.1,D); H(8.1,27.6,F,D)
H(VBC,F,F,D)                # B / C
H(-7.6,F,F,D)               # C / corridor S
H(-11.79,F,F,D)             # corridor/core / D
lab(23.5,8.0,'corridor'); lab(20.5,-9.5,'corridor')
# ---------- A (unit 0)
H(12.4,F,26.8,T); V(22.6,10.95,14.4,T); H(14.4,22.6,24.4,T); V(24.4,12.4,15.0,T)
H(15.0,24.4,26.8,T); V(26.8,12.4,18.2,T); H(18.2,26.8,28.2,T); V(28.2,10.95,F,T)
H(13.9,28.2,F,T); H(16.9,28.2,F,T)
H(19.0,25.8,28.2,T); V(25.8,19.0,F,T)
V(24.4,15.0,18.0,Z); H(18.0,24.4,26.8,Z)
for (u,v,t) in [(21.3,11.7,'storeroom'),(25,11.7,'corridor'),(23.5,13.4,'bathroom'),(25.6,13.7,'bathroom'),
  (30.4,12.4,'bedroom'),(30.4,15.4,'bedroom'),(30.4,18.4,'bedroom'),(22,16.5,'living'),(25.6,16.5,'kitchen'),(27,20,'balcony')]:
    lab(u,v,t,0)
door(23.9,10.95,0.95,'entrance'); door(22.6,11.7,0.7); door(23.5,12.4,0.7); door(25.6,12.4,0.8)
door(28.2,11.7,0.8); door(28.2,15.4,0.8); door(28.2,17.5,0.8); door(26.8,16.6,0.9); door(27.0,19.0,0.9)
# ---------- B (unit 1)
V(27.6,3.6,7.0,T); H(5.5,21.2,27.6,T); V(21.2,5.5,7.0,T); V(23.4,2.0,5.5,T); H(2.0,F,23.4,T)
H(3.6,23.4,26.0,T); H(3.6,27.6,F,T); V(26.0,3.6,5.5,T)
for (u,v,t) in [(21.3,9.0,'kitchen'),(24.5,6.25,'corridor'),(21.0,3.8,'bedroom'),(24.7,4.55,'bathroom'),
  (29.6,5.8,'bedroom'),(27,1.6,'living')]:
    lab(u,v,t,1)
door(23.6,7.0,1.0,'entrance'); door(21.9,7.0,0.8); door(22.3,5.5,0.8); door(24.7,5.5,0.8); door(26.8,5.5,0.9); door(27.6,6.25,0.8)
# ---------- C (unit 2)
V(22.3,-7.6,-1.4,T); H(-5.4,F,22.3,T); H(-1.4,F,22.3,T); V(23.9,-7.6,-4.4,T); H(-4.4,23.9,F,T)
V(25.4,-7.6,-4.4,T); H(-3.0,22.3,26.4,T); V(26.4,-4.4,-3.0,T)
H(-2.0,26.4,F,Z); V(26.4,-3.0,-2.0,Z)
for (u,v,t) in [(20.3,-6.5,'bathroom'),(20.2,-3.5,'bedroom'),(23.1,-5.5,'corridor'),(24.65,-6.0,'storeroom'),
  (27.8,-6.0,'bedroom'),(28.3,-3.2,'kitchen'),(25,-0.5,'living')]:
    lab(u,v,t,2)
door(23.1,-7.6,1.0,'entrance'); door(22.3,-6.5,0.8); door(22.3,-3.8,0.8); door(23.9,-5.9,0.7); door(25.9,-4.4,0.8); door(23.1,-3.0,0.9)
# ---------- D (unit 3)
V(20.6,-13.2,-11.79,T); H(-13.2,F,22.4,T); H(-13.2,23.8,27.0,T); V(22.4,F,-13.2,T); V(23.8,-17.8,-13.2,T)
H(-17.8,22.4,23.8,T); H(-16.6,F,22.4,T); H(-15.4,23.8,F,T); V(27.0,-15.4,-11.79,T)
H(-17.4,27.0,F,Z); V(27.0,-17.4,-15.4,Z)
W([(25.62,-17.59),(26.32,-17.59)],0.42)
V(24.2,F,-19.6,T); V(27.6,F,-19.6,T); H(-19.6,24.2,27.6,T)
for (u,v,t) in [(19.5,-12.5,'storeroom'),(25,-12.5,'corridor'),(29,-13.6,'bedroom'),(25.4,-14.3,'bathroom'),
  (20.2,-14.9,'bedroom'),(20.8,-18.5,'bedroom'),(29,-16.4,'kitchen'),(25.5,-17.0,'living'),(25.9,-20.6,'balcony')]:
    lab(u,v,t,3)
door(21.4,-11.79,1.0,'entrance'); door(20.6,-12.5,0.7); door(22.4,-14.2,0.8); door(24.6,-13.2,0.8); door(27.0,-12.5,0.8)
door(22.4,-17.2,0.8); door(23.1,-17.8,0.9); door(25.9,-19.6,0.9)
