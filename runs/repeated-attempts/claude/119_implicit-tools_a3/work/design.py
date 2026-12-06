import json,sys; sys.path.insert(0,'/home/agent/tools')
from frames import mk
LM,GM=mk(-11.48); LW,GW=mk(33.3)
def M(s,t): return list(GM((s,t)))
def W(x,y): return list(GW((x,y)))
S2,S3,YW=23.0,28.3,12.6
FAC=0.45
walls=[];labels=[];doors=[]
def wall(pts,th=0.12): walls.append({"path":[[round(p[0],2),round(p[1],2)] for p in pts],"thickness":th})
def lab(p,typ,unit=None):
    l={"at":[round(p[0],2),round(p[1],2)],"type":typ}
    if unit is not None: l["unit"]=unit
    labels.append(l)
def door(p,w=0.8,kind="room"): doors.append({"at":[round(p[0],2),round(p[1],2)],"width":w,"kind":kind})
DM=0.25; IW=0.12; Z=0
# ================= demising / corridor walls
wall([W(12.5,YW),W(17.6,YW),W(17.6,9.45),W(17.75,9.45),W(17.75,4.5),W(20.31,4.5),M(14.43,17.5)],DM)
wall([W(17.75,9.45),W(19.25,9.45)],DM)
wall([W(19.25,9.45),W(19.25,7.6)],0.2)
wall([W(19.25,8.05),W(22.2,8.05),W(22.2,9.45),W(26.4,9.45)],DM)
wall([W(21.1,5.9),W(21.55,5.9)],0.2)
wall([M(14.43,8.9),M(14.43,24.75)],0.3)
wall([M(S2,9.0),M(S2,22.9)],DM)
wall([W(41.1,-8.35),W(41.1,-23.9)],0.4)
wall([W(41.1,-16.7),M(37.05,13.25),M(S3,13.25),M(S3,8.0)],DM)
wall([M(34.5,13.25),M(34.5,17.0),M(33.0,17.0),M(33.0,21.75)],0.3)
# east shaft enclosure
wall([W(50.4,-15.7),W(49.95,-15.7),W(49.95,-17.45),W(50.4,-17.45)],0.2)
lab(W(18.4,8),'corridor'); lab(W(39.5,-15.5),'corridor')
# ================= UW1 (unit 5) W frame
u=5
door(W(18.4,9.45),1.0,'entrance')
wall([W(19.2,9.45),W(19.2,12.0)],IW)            # hall|bath
wall([W(19.2,10.6),W(22.2,10.6)],IW)
wall([W(19.2,12.0),W(22.2,12.0)],IW)            # bath|arm
wall([W(22.2,9.45),W(22.2,13.4)],IW)            # arm,bath|bed2
wall([W(19.2,13.4),W(26.4,13.4)],IW)            # arm,bed2|kitchen,living
wall([W(19.2,13.4),W(19.2,16.6)],IW)            # hall|kitchen
wall([W(17.6,YW),W(17.6,18.8)],IW)              # beds|hall,living
wall([W(12.5,15.6),W(17.6,15.6)],IW)            # bed1|bed3
wall([W(17.6,16.6),W(19.2,16.6)],IW)            # hall|living
wall([W(19.2,15.8),W(22.2,15.8),W(22.2,13.4)],Z) # kitchen open
lab(W(18.4,11),'corridor',u); lab(W(20.7,9.3),'bathroom',u); lab(W(20.7,11.3),'bathroom',u); lab(W(24.3,11.4),'bedroom',u)
lab(W(15,14),'bedroom',u); lab(W(15,17.2),'bedroom',u); lab(W(20.7,14.6),'kitchen',u); lab(W(23.5,16.5),'living',u)
door(W(19.2,10.0)); door(W(19.2,11.3),0.8); door(W(22.2,12.7)); door(W(17.6,13.4)); door(W(17.6,16.1)); door(W(18.4,16.6),0.9)
# ================= UW2 (unit 2) M frame + W
u=2
door(W(19.1,4.5),1.0,'entrance')
wall([M(4.0,13.3),M(14.43,13.3)],IW)            # beds | hall
wall([M(10.8,9.0),M(10.8,13.3)],IW)             # bedB|bedA
wall([M(12.2,13.3),M(12.2,17.5)],IW)            # hall|bath
wall([M(12.2,14.8),M(14.43,14.8)],IW)           # closet|bath
wall([M(8.6,13.3),M(8.6,16.32)],IW)             # hall|kitchen
wall([W(12.5,7.0),W(17.75,7.0)],Z)               # kitchen|living
lab(M(12.6,11.3),'bedroom',u); lab(M(8.5,11.8),'bedroom',u); lab(M(13.3,16.2),'bathroom',u); lab(M(13.3,14.05),'storeroom',u)
lab(M(10.3,14.4),'corridor',u); lab(W(15,9.8),'living',u); lab(M(6.5,14.3),'kitchen',u)
door(M(11.5,13.3)); door(M(9.7,13.3)); door(M(12.2,16.2)); door(M(12.2,14.05)); door(M(8.6,14.6),0.9)
# ================= UM1 (unit 3) M frame
u=3
door(M(14.43,18.45),1.0,'entrance')
wall([M(14.43,19.4),M(S2,19.4)],IW)
wall([M(18.7,19.4),M(18.7,22.9)],IW)
wall([M(14.43,17.8),M(19.4,17.8)],IW); wall([M(21.0,17.8),M(S2,17.8)],IW)
wall([M(19.4,17.8),M(19.4,9.1)],IW)
wall([M(21.0,17.8),M(21.0,13.4)],IW)
wall([M(19.4,13.4),M(S2,13.4)],IW)
wall([M(17.6,17.8),M(17.6,14.0)],IW)
wall([M(21.0,15.8),M(S2,15.8)],IW)
wall([M(14.43,14.0),M(17.6,14.0)],Z)
wall([M(17.6,14.0),M(19.4,14.0)],IW)
lab(M(16.5,21),'bedroom',u); lab(M(20.8,21),'bedroom',u); lab(M(18,18.4),'corridor',u); lab(M(18.5,15.7),'bathroom',u)
lab(M(16,15.7),'kitchen',u); lab(M(16.9,11.5),'living',u); lab(M(21.2,11.3),'bedroom',u); lab(M(22,14.6),'bathroom',u); lab(M(22,16.8),'storeroom',u)
door(M(16.7,19.4)); door(M(21.5,19.4)); door(M(18.5,17.8)); door(M(16.0,17.8),0.9); door(M(20.2,13.4)); door(M(21.0,14.6),0.8); door(M(22.0,17.8),0.8)
# ================= UM2 (unit 4) M frame
u=4
door(M(34.5,13.93),0.9,'entrance')
wall([M(S2,17.6),M(33.0,17.6)],IW)
wall([M(26.4,17.6),M(26.4,22.0)],IW); wall([M(29.7,17.6),M(29.7,22.0)],IW)
wall([M(25.0,15.8),M(32.9,15.8)],IW)
wall([M(25.0,15.8),M(25.0,17.6)],IW)
wall([M(32.9,13.25),M(32.9,15.8)],IW)
wall([M(30.6,13.25),M(30.6,15.8)],IW)
wall([M(29.0,13.25),M(29.0,15.8)],IW)
wall([M(25.0,13.25),M(S3,13.25)],Z); wall([M(25.0,13.25),M(25.0,15.8)],Z)
lab(M(24.7,19.8),'bedroom',u); lab(M(28,19.8),'bedroom',u); lab(M(31.3,19.8),'bedroom',u); lab(M(30,16.7),'corridor',u)
lab(M(31.7,14.5),'bathroom',u); lab(M(29.8,14.5),'bathroom',u); lab(M(27,14.5),'kitchen',u); lab(M(26,10.5),'living',u)
door(M(25.6,17.6)); door(M(28.0,17.6)); door(M(31.3,17.6)); door(M(31.7,15.8)); door(M(29.8,15.8),0.8); door(M(27.0,15.8),0.9); door(M(25.0,16.7),0.9)
# ================= UE1 (unit 1) W frame
u=1
door(W(41.1,-15.4),1.0,'entrance')
wall([W(41.1,-14.0),W(50.2,-14.0)],IW)
wall([W(45.4,-14.0),W(45.4,-10.1)],IW)
wall([W(46.4,-14.0),W(46.4,-17.8)],IW)
wall([W(43.0,-15.6),W(46.4,-15.6)],IW)
wall([W(43.0,-15.6),W(43.0,-18.6)],IW)
wall([W(41.1,-17.8),W(43.0,-17.8)],IW)
wall([W(43.0,-18.6),W(46.4,-18.6),W(46.4,-17.8)],IW)
wall([W(46.4,-17.8),W(50.5,-17.8)],IW)
wall([W(44.4,-15.6),W(44.4,-18.6)],IW)
wall([W(44.4,-18.6),W(44.4,-21.0),W(41.1,-21.0)],Z)
lab(W(43.2,-12),'bedroom',u); lab(W(47.7,-12),'bedroom',u); lab(W(48.3,-16),'bedroom',u); lab(W(45.4,-17.1),'bathroom',u); lab(W(43.7,-17.1),'bathroom',u)
lab(W(42,-16.5),'corridor',u); lab(W(42.6,-19.3),'kitchen',u); lab(W(46.5,-21),'living',u)
door(W(42.5,-14.0)); door(W(45.9,-14.0)); door(W(46.4,-14.8)); door(W(45.4,-15.6)); door(W(43.7,-15.6)); door(W(42.05,-17.8),0.9)
# ================= UE2 (unit 0)
u=0
door(W(37.5,-16.7),1.0,'entrance')
wall([W(34.6,-22.6),W(34.6,-15.6)],IW)
wall([W(34.6,-19.0),W(41.1,-19.0)],IW)
wall([W(37.6,-19.0),W(37.6,-23.8)],IW)
wall([W(38.8,-19.0),W(38.8,-16.7)],IW)
wall([M(33.6,8.0),M(33.6,13.25)],Z)
lab(W(39.4,-21.3),'bedroom',u); lab(W(36.2,-21.0),'bedroom',u); lab(W(40,-17.85),'bathroom',u); lab(W(36.5,-17.85),'corridor',u)
lab(M(35.2,10.5),'kitchen',u); lab(M(31,10.5),'living',u)
door(W(38.1,-19.0)); door(W(36.0,-19.0)); door(W(38.8,-17.85),0.8); door(W(34.6,-17.6),0.9)
json.dump({"facade":FAC,"walls":walls,"labels":labels,"doors":doors},open('layout.json','w'))
