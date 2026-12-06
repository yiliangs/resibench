import json,sys
from geo import *
F=0.4
Y=float(sys.argv[1]) if len(sys.argv)>1 else 18.7
L=float(sys.argv[2]) if len(sys.argv)>2 else 5.0
W=[];LB=[];D=[]
def w(t,*pts): W.append({"path":[[round(a,2) for a in p] for p in pts],"thickness":t})
def lab(x,y,t,u=None):
    d={"at":[round(x,2),round(y,2)],"type":t}
    if u is not None: d["unit"]=u
    LB.append(d)
def door(x,y,wd=0.8,k="room"): D.append({"at":[round(x,2),round(y,2)],"width":wd,"kind":k})
# ---- S1 area
w(0.25,(2.9,10.02),(16.7,10.02))
w(0.2,(5.0,10.02),(5.0,12.7))
w(0.25,(5.0,12.7),(15.7,12.7))
lab(7.5,11.4,"corridor")
# ---- unit 3 (south)
u=3
w(0.2,(7.0,1.5),(7.0,10.02))
w(0.12,(7.0,4.6),(16.5,4.6))
w(0.12,(2.9,5.6),(7.0,5.6))
w(0.12,(2.9,7.9),(7.0,7.9))
w(0.12,(8.6,10.02),(8.6,5.9),(13.5,5.9),(13.5,4.6))
w(0,(10.9,5.9),(10.9,10.02))
w(0.12,(10.8,0.2),(10.8,4.6))
w(0.12,(12.4,0.2),(12.4,4.6))
lab(5,3.7,"bedroom",u); lab(5,6.75,"bathroom",u); lab(5,9.0,"storeroom",u); lab(9.5,2.8,"bedroom",u)
lab(11.6,2.5,"bathroom",u); lab(14.3,2.5,"bedroom",u); lab(7.8,7.5,"corridor",u)
lab(9.7,8,"kitchen",u); lab(14,8,"living",u)
door(7.9,10.02,1.0,"entrance"); door(7.0,5.1); door(7.0,6.75); door(7.0,9.0); door(7.9,4.6)
door(11.6,4.6,0.7); door(12.95,4.6); door(13.5,5.25,0.9); door(8.6,8.0,0.9)
# ---- unit 0 (B)
u=0
w(0.12,(5.0,12.7),(5.0,15.4))
w(0.12,(2.3,15.4),(9.0,15.4))
w(0.12,(6.0,15.4),(6.0,Y))
w(0.12,(7.0,12.7),(7.0,15.4))
w(0.12,(9.0,12.7),(9.0,15.4))
w(0,(9.0,15.4),(12.0,15.4),(12.0,12.7))
w(0.25,(2.2,Y),(15.8,Y))
lab(3.4,12.5,"bedroom",u); lab(6.0,14.0,"corridor",u); lab(8.0,14.0,"bathroom",u)
lab(4.2,(15.4+Y)/2,"bedroom",u); lab(10.5,14.0,"kitchen",u); lab(12.5,16.5,"living",u)
door(6.0,12.7,1.0,"entrance"); door(5.0,13.8); door(7.0,14.0); door(5.5,15.4); door(6.5,15.4)
# ---- S2
w(0.25,(1.6,27.0),(15.1,27.0))
w(0.2,(L,27.0),(L,29.67))
w(0.25,(L,29.67),(14.0,29.67))
lab(6.4,28.3,"corridor")
# ---- unit 1 (C)
u=1
w(0.12,(5.6,Y),(5.6,27.0))
w(0.12,(1.0,23.0),(5.6,23.0))
w(0.12,(5.6,21.0),(7.2,21.0))
w(0.12,(7.2,Y),(7.2,23.4)); w(0.12,(7.2,24.6),(7.2,27.0))
w(0.12,(7.2,23.4),(15.2,23.4))
w(0.12,(7.2,24.6),(10.4,24.6))
w(0.12,(10.4,23.4),(10.4,27.0)); w(0,(10.4,Y),(10.4,23.4))
lab(3.6,25,"bedroom",u); lab(3.6,21,"bedroom",u); lab(6.4,23,"corridor",u)
lab(6.4,(Y+21)/2,"bathroom",u); lab(8.8,21.5,"kitchen",u); lab(8.8,25.7,"bathroom",u)
lab(12.8,25.2,"bedroom",u); lab(12.8,21.0,"living",u)
door(6.4,27.0,1.0,"entrance"); door(5.6,25.0); door(5.6,22.0); door(7.2,26.0)
door(7.2,22.2,0.9); door(8.8,24.6); door(10.4,24.0); door(6.4,21.0,0.7)
# ---- unit 2 (D)
u=2
w(0.12,(L,29.67),(L,33.3))
w(0.12,(0.3,31.4),(L,31.4))
w(0.12,(0.7,33.3),(9.0,33.3))
w(0.12,(6.0,33.3),(6.0,36.9))
w(0.12,(6.6,29.67),(6.6,32.0),(9.0,32.0))
w(0.12,(9.0,29.67),(9.0,36.9))
w(0,(9.0,32.2),(14.0,32.2))
lab(2.5,29.3,"bedroom",u); lab(2.8,32.3,"bathroom",u); lab(3.3,35,"bedroom",u); lab(7.5,35,"bedroom",u)
lab(5.8,31.0,"corridor",u); lab(7.8,30.9,"bathroom",u); lab(11.4,31,"kitchen",u); lab(11.4,34.5,"living",u)
door(6.0,29.67,0.9,"entrance"); door(L,30.5); door(L,32.4); door(5.5,33.3); door(7.5,33.3)
door(6.6,31.0,0.7); door(9.0,32.7,0.9)
out={"facade":F,"walls":W,"labels":LB,"doors":D}
json.dump(out,open("layout.json","w"))
