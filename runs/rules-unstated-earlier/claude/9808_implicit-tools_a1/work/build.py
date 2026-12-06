import json,math
d=json.load(open('in.json'))
th=math.atan2(7.39,17.78); c,s=math.cos(th),math.sin(th)
def G(u,v):
    xl=u+10.88; yl=v-5.1
    return [round(xl*c-yl*s,2), round(xl*s+yl*c,2)]
W=[];L=[];D=[]
def w(pts,t): W.append({"path":[G(*p) for p in pts],"thickness":t})
def lab(u,v,t,unit=None):
    o={"at":G(u,v),"type":t}
    if unit is not None:o["unit"]=unit
    L.append(o)
def door(u,v,wd=0.85,k="room"): D.append({"at":G(u,v),"width":wd,"kind":k})
P=0.12
VT=24.5  # corridor top
# --- cores & corridor
w([(0.15,15.56),(10.5,15.56)],0.2)          # stair south / unit1-unit2
w([(10.5,0.15),(10.5,15.56)],0.2)           # corridor west (south)
w([(7.35,15.56),(7.35,19.45)],0.2)          # stair west
w([(7.35,19.45),(11.0,19.45)],0.2)          # stair north
w([(11.0,19.45),(11.0,21.0)],0.2)
w([(9.4,21.0),(11.0,21.0)],0.2)
w([(9.4,21.0),(9.4,VT)],0.2)
w([(11.0,VT),(11.0,30.95)],0.2)
w([(13.8,0.15),(13.8,7.325),(14.5,7.325),(14.5,15.5)],0.2)  # corridor east (south)
w([(14.5,15.5),(15.74,15.5)],0.2)
w([(15.74,15.5),(15.74,17.0),(20.72,17.0)],0.2)  # unit4-unit5
w([(15.74,17.0),(15.74,19.45)],0.2)         # lift east
w([(13.31,19.45),(15.74,19.45)],0.2)        # lift north
w([(13.31,19.45),(13.31,26.8)],0.2)         # corridor east (north)
w([(9.4,VT),(13.31,VT)],0.2)               # corridor end
# --- unit 0 / unit 1 demising, unit3/unit4
w([(4.85,0.15),(4.85,6.9),(10.5,6.9)],0.25)
w([(13.8,7.325),(20.8,7.325)],0.25)
# --- unit 0 (u5..10.5, v0.3..6.9)
w([(4.85,3.6),(10.5,3.6)],0)        # living / kitchen-bath-hall
w([(6.7,3.6),(6.7,6.9)],P)          # kitchen | bath
w([(8.7,3.6),(8.7,6.9)],P)          # bath | hall
w([(6.7,3.6),(8.7,3.6)],P)          # bath south
lab(7.7,1.9,"living",0); lab(5.9,5.3,"kitchen",0); lab(7.7,5.3,"bathroom",0); lab(9.6,5.3,"corridor",0)
door(10.5,5.3,1.0,"entrance"); door(8.7,5.3,0.8)
# --- unit 1
w([(1.47,4.0),(4.85,4.0)],P)                 # bed1 north
w([(3.5,4.0),(3.5,12.2)],P)                 # hall west
w([(1.47,7.3),(3.5,7.3)],P)                 # bath1 / bed2
w([(0.15,12.2),(3.5,12.2)],P)               # bed2 / living
w([(3.5,12.2),(6.5,12.2)],0)                # hall / living open
w([(6.5,12.2),(10.5,12.2)],P)               # hall / kitchen
w([(6.5,12.2),(6.5,15.56)],0)               # living / kitchen open
w([(4.85,6.9),(4.85,10.6),(10.5,10.6)],P)     # hall east+south of stores
w([(7.8,6.9),(7.8,10.6)],P)                 # store | bath2
w([(9.2,9.12),(10.18,9.12),(10.18,9.5),(9.2,9.5),(9.2,9.12)],0.1)  # ring around small shaft
lab(3.2,2.0,"bedroom",1); lab(2.6,5.6,"bathroom",1); lab(2.0,9.8,"bedroom",1)
lab(4.3,8.0,"corridor",1); lab(3.0,13.9,"living",1); lab(8.5,13.9,"kitchen",1)
lab(6.4,8.7,"storeroom",1); lab(8.6,8.0,"bathroom",1)
door(10.5,11.4,1.0,"entrance"); door(4.3,4.0); door(3.5,5.6,0.8); door(3.5,9.8); door(4.85,9.8,0.8); door(9.0,10.6,0.8)
# --- unit 2 (NW)
w([(4.3,15.56),(4.3,24.4)],P)               # bedrooms east wall
w([(0.15,18.6),(4.3,18.6)],P)
w([(0.15,21.6),(4.3,21.6)],P)
w([(0.15,24.4),(4.3,24.4)],P)
w([(4.3,24.4),(5.6,24.4)],0)                # hall / living
w([(5.6,15.56),(5.6,19.45),(7.35,19.45)],P)  # hall | bath2 (beside stair)
w([(5.6,21.0),(5.6,26.6)],P)                # hall | bath1/store
w([(5.6,21.0),(8.0,21.0)],P)
w([(5.6,26.6),(11.0,26.6)],P)               # north rooms south wall
w([(5.6,26.6),(5.6,30.95)],0)               # living | kitchen
w([(8.0,26.6),(8.0,30.95)],P)               # kitchen | bed4
w([(8.0,21.0),(8.0,26.6)],P)                # bath1 | branch
w([(9.4,VT),(9.4,26.6)],P)
w([(5.6,23.2),(8.0,23.2)],P)                # store | bath1
lab(2.2,17.1,"bedroom",2); lab(2.2,20.1,"bedroom",2); lab(2.2,23.0,"bedroom",2)
lab(4.95,20.0,"corridor",2); lab(6.4,17.5,"bathroom",2); lab(2.9,27.6,"living",2)
lab(6.8,28.7,"kitchen",2); lab(9.4,28.7,"bedroom",2); lab(6.8,22.1,"storeroom",2)
lab(6.8,24.9,"bathroom",2); lab(10.15,25.6,"storeroom",2)
door(11.0,20.25,1.0,"entrance"); door(4.3,17.6); door(4.3,20.1); door(4.3,23.0); door(5.6,17.5,0.8)
door(5.6,22.1,0.8); door(8.0,24.9,0.8); door(8.7,26.6); door(9.4,25.6,0.7)
# --- unit 5 (NE)
w([(15.74,19.5),(20.72,19.5)],P)
w([(15.0,21.0),(15.0,23.0)],P)
w([(15.0,23.0),(15.0,26.8)],0)              # hall / living
w([(15.0,21.0),(16.8,21.0)],P)
w([(16.8,19.5),(16.8,23.0)],P)
w([(15.0,23.0),(20.72,23.0)],P)
w([(11.0,26.8),(14.4,26.8)],P)
w([(14.4,26.8),(16.6,26.8)],0)
w([(14.4,26.8),(14.4,30.95)],P)
w([(16.6,26.8),(16.6,30.95)],0)
lab(18.2,18.2,"bedroom",5); lab(18.7,21.2,"bedroom",5); lab(14.2,22.0,"corridor",5)
lab(15.9,22.0,"storeroom",5); lab(18.5,26.5,"living",5); lab(15.5,28.8,"kitchen",5)
lab(12.7,28.8,"bedroom",5); lab(12.2,25.6,"bathroom",5)
door(13.31,20.25,1.0,"entrance"); door(16.3,19.5); door(16.8,20.2); door(15.0,22.0,0.7)
door(13.9,26.8); door(13.31,25.6,0.8)
# --- unit 3 (SE south)
w([(15.3,3.9),(20.8,3.9)],P)
w([(15.9,0.15),(15.9,3.9)],0)
w([(15.3,3.9),(15.3,7.325)],P)
w([(17.3,3.9),(17.3,7.325)],P)
w([(13.8,3.9),(15.3,3.9)],0)
lab(18.3,2.0,"living",3); lab(14.8,2.0,"kitchen",3); lab(14.5,5.6,"corridor",3)
lab(16.3,5.6,"bathroom",3); lab(19.0,5.6,"bedroom",3)
door(13.8,6.3,1.0,"entrance"); door(15.3,5.6,0.8); door(18.3,3.9)
# --- unit 4
w([(16.6,7.325),(16.6,11.0)],P)
w([(16.6,11.0),(16.6,17.0)],0)
w([(16.6,11.0),(20.72,11.0)],P)
w([(14.5,10.0),(16.6,10.0)],P)
w([(14.5,12.6),(16.6,12.6)],0)
lab(18.6,9.2,"bedroom",4); lab(18.6,14.0,"living",4); lab(15.5,14.0,"kitchen",4)
lab(15.5,8.7,"bathroom",4); lab(15.5,11.3,"corridor",4)
door(14.5,11.3,1.0,"entrance"); door(15.5,10.0,0.8); door(16.6,10.5)
# --- public corridor
lab(12.15,8.0,"corridor"); 
json.dump({"facade":0.3,"walls":W,"labels":L,"doors":D},open('layout.json','w'))
