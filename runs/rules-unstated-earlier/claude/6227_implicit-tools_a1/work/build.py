import json,math,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('in.json'))
a=math.atan2(55.65-48.13,12.92-0.41)
ca,sa=math.cos(a),math.sin(a)
def toL(p):
    x,y=p; return (x*ca+y*sa-24.35, -x*sa+y*ca+15.08)
def toG(p):
    X,Y=p[0]+24.35,p[1]-15.08
    return [round(X*ca-Y*sa,2), round(X*sa+Y*ca,2)]
BUMPS=[(0.38,5.17),(9.83,13.11),(23.12,33.0),(43.04,46.29),(50.95,55.74)]
def wx(v):
    for b0,b1 in BUMPS:
        if b0-0.05<=v<=b1+0.05: return 0.25
    return 0.95
E=15.26; S=0.15; N=55.97
D=0.25;P=0.12;Z=0.0
walls=[];labels=[];doors=[]
def W(path,t): walls.append((path,t))
def H(v,u0,u1,t): W([(u0 if u0!='W' else wx(v),v),(u1 if u1!='W' else wx(v),v)],t)
def V(u,v0,v1,t): W([(u,v0),(u,v1)],t)
def lab(u,v,typ,unit=None): labels.append(((u,v),typ,unit))
def door(u,v,w=0.8,k='room'): doors.append(((u,v),w,k))
# ---- global
V(8.9,S,12.0,D)                 # A/B
H(12.0,6.2,E,D)                 # L1 south
V(6.2,12.0,16.6,D)              # A/L1, A/N1
H(16.6,'W',6.2,D)               # A/N1
W([(6.2,14.025),(9.615,14.025),(9.615,19.665),(E,19.665)],D)  # L1/N1 + core1
H(25.8,'W',E,D)                 # N1/M2
H(34.3,'W',E,D)                 # M2/L2
H(36.745,'W',8.15,D)            # L2/N2W
V(8.15,36.745,46.9,D)           # arm / N2W / N2E
W([(8.15,42.47),(11.625,42.47),(11.625,41.475),(E,41.475)],D) # N2E south + core2
H(46.9,'W',8.15,D)              # N2W/N2E
lab(8,13.0,'corridor'); lab(5,35.6,'corridor')
door(7.55,12.0,1.0,'entrance'); door(9.95,12.0,1.0,'entrance'); door(7.0,14.025,1.0,'entrance')
door(5.35,34.3,1.0,'entrance'); door(5.7,36.745,1.0,'entrance'); door(8.98,42.47,1.0,'entrance')
# ---- unit A (1)
u=1
W([(6.0,S),(6.0,3.3),(8.9,3.3)],Z)
H(5.6,'W',8.9,P); V(4.5,5.6,13.4,P); H(9.6,'W',4.5,P); H(13.4,'W',6.2,P)
V(6.2,5.6,10.3,P); H(8.3,6.2,8.9,P); H(10.3,6.2,8.9,P)
lab(3,2.5,'living',u); lab(7.5,1.8,'kitchen',u); lab(2.8,7.6,'bedroom',u); lab(2.8,11.5,'bedroom',u)
lab(3.5,15.0,'bedroom',u); lab(5.35,9.0,'corridor',u); lab(7.5,7.0,'bathroom',u); lab(7.5,9.3,'bathroom',u)
door(5.35,5.6,0.9); door(4.5,7.6); door(4.5,11.5); door(5.35,13.4); door(6.2,7.0); door(6.2,9.3)
# ---- unit B (0)
u=0
H(4.3,11.5,E,P); H(4.3,8.9,11.5,Z); V(11.5,S,4.3,P); H(8.6,8.9,E,P); V(11.0,8.6,12.0,P); V(13.3,8.6,12.0,P)
lab(10.2,2.3,'kitchen',u); lab(13.3,2.3,'bedroom',u); lab(12,6.4,'living',u); lab(9.95,10.3,'corridor',u)
lab(12.15,10.3,'bathroom',u); lab(14.2,10.3,'storeroom',u)
door(9.95,8.6,0.9); door(11.0,10.3); door(14.2,8.6,0.7); door(13.3,4.3)
# ---- unit N1 (2)
u=2
V(7.8,14.025,24.4,P); H(16.4,7.8,9.615,P); H(19.665,7.8,9.615,P); V(6.2,16.6,25.8,P); H(24.4,6.2,7.8,P)
H(20.0,'W',6.2,P); H(23.0,'W',6.2,P)
W([(7.8,22.5),(10.8,22.5),(10.8,19.665)],Z)
lab(7.0,20,'corridor',u); lab(8.7,15.2,'bathroom',u); lab(8.7,18,'bathroom',u)
lab(3.5,18.3,'bedroom',u); lab(3.5,21.5,'bedroom',u); lab(3.5,24.4,'bedroom',u)
lab(9.3,21.0,'kitchen',u); lab(12.5,23.5,'living',u)
door(7.8,15.2); door(7.8,18.0); door(6.2,18.3); door(6.2,21.5); door(6.2,23.7); door(7.8,23.5,0.9)
# ---- unit M2 (4)
u=4
V(4.6,25.8,34.3,P); H(29.0,'W',4.6,P); H(32.5,'W',4.6,P)
H(28.0,4.6,6.1,P); V(6.1,28.0,29.9,P); V(6.1,31.4,34.3,P)
H(29.9,6.1,11.2,P); H(31.4,6.1,11.2,P); V(11.2,29.9,34.3,P); H(30.3,11.2,E,P); V(8.6,31.4,34.3,P)
V(8.6,25.8,29.9,Z)
lab(2.8,27.3,'bedroom',u); lab(2.8,30.8,'bedroom',u); lab(2.8,33.4,'bathroom',u); lab(5.35,32,'corridor',u)
lab(6.5,27,'kitchen',u); lab(12,27.5,'living',u); lab(13.1,32.3,'bedroom',u); lab(7.35,32.8,'bathroom',u); lab(9.9,32.8,'storeroom',u)
door(4.6,28.5); door(4.6,31.0); door(4.6,33.4); door(7.3,29.9,0.9); door(9.9,29.9,0.9); door(11.2,30.85); door(7.35,31.4); door(9.9,31.4)
# ---- unit N2W (3)
u=3
V(4.9,36.745,43.3,P); V(4.9,43.3,46.9,Z); H(40.6,'W',4.9,P); V(6.5,36.745,43.3,P); H(38.5,6.5,8.15,P); H(43.3,4.9,8.15,P)
lab(3,38.6,'bedroom',u); lab(3,43.5,'living',u); lab(6.5,45,'kitchen',u); lab(5.7,40,'corridor',u)
lab(7.3,37.6,'storeroom',u); lab(7.3,41,'bathroom',u)
door(4.9,38.0); door(4.9,42.0,0.9); door(6.5,37.6,0.7); door(6.5,40.0); door(5.7,43.3,0.9)
# ---- unit N2E (5)
u=5
V(11.625,42.47,49.4,P); H(45.6,11.625,E,P); H(44.4,8.15,10.0,P); V(10.0,44.4,46.9,P); H(46.9,8.15,10.0,P)
H(48.4,4.8,11.625,P); V(4.8,46.9,50.6,P); V(7.6,48.4,50.6,P); H(50.6,'W',7.6,P); H(50.6,7.6,11.625,Z)
H(49.4,11.625,E,P); V(11.625,49.4,50.6,Z)
W([(10.6,N),(10.6,51.8),(E,51.8)],0.3); W([(0.25,51.8),(4.4,51.8),(4.4,N)],0.3)
lab(10.8,45.5,'corridor',u); lab(13.4,43.5,'bedroom',u); lab(13.4,47.5,'bedroom',u); lab(9.1,45.6,'bathroom',u)
lab(2.9,48.7,'bedroom',u); lab(6.2,49.5,'bathroom',u); lab(9.6,49.5,'kitchen',u); lab(8,53,'living',u)
lab(13,54,'balcony',u); lab(2.4,54,'balcony',u)
door(11.625,43.4); door(11.625,47.0); door(10.0,45.6); door(4.8,47.65); door(6.2,48.4); door(10.8,48.4,0.9)
door(12.8,51.8,0.9); door(2.4,51.8,0.9)

out={"facade":0.3,
 "walls":[{"path":[toG(p) for p in pa],"thickness":t} for pa,t in walls],
 "labels":[dict({"at":toG(p),"type":ty},**({"unit":un} if un is not None else {})) for p,ty,un in labels],
 "doors":[{"at":toG(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
