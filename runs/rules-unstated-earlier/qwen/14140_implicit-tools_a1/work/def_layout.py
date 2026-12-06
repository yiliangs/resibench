import json
import build as B
from build import room, open_pair, door, build, report
from geom import PROG

VL=-0.2; VR=13.7; UB=-0.2; UT=40.6

# tunable boundaries
SPLIT0 = 3.55     # unit0 left/right column
B32    = 18.20    # unit3 / unit2
C2L    = 28.38    # unit2 right edge = stair2 left (enter stair2 directly)
B1X    = 32.09    # lobby2 / unit1
HALL0  = 5.6      # hall band low
HALL1  = 6.8      # hall band high
L1TOP  = 8.60     # lobby1 top / unit0 wing bottom

def define():
    B.ROOMS.clear(); B.OPEN.clear(); B.DOORS.clear()
    # ---------- UNIT 0 (2.5R, 70) ----------
    bed=room(UB,VL,SPLIT0,3.92,'bedroom',0)
    ba =room(UB,3.92,SPLIT0,5.6,'bathroom',0)
    ki =room(UB,5.6,SPLIT0,7.6,'kitchen',0)
    st =room(UB,7.6,SPLIT0,VR,'storeroom',0)
    lv =room(SPLIT0,VL,5.97,VR,'living',0)
    wg =room(5.97,L1TOP,8.32,VR,'corridor',0)   # entrance hall wing (open to living)
    l1 =room(5.97,5.77,8.32,L1TOP,'corridor',None)  # lobby1 public
    open_pair(lv,wg)
    door(5.97,6.6,1.0,'entrance')
    door(SPLIT0,2.0,0.8,'room')
    door(SPLIT0,4.8,0.8,'room')
    door(SPLIT0,6.6,0.8,'room')
    door(SPLIT0,9.7,0.8,'room')
    door(7.1,5.77,1.2,'room')       # stair1 -> lobby1
    # ---------- UNIT 3 (4.5R, 107) u8.32..B32 ----------
    h3=room(8.32,HALL0,17.38,HALL1,'corridor',3)
    lv3=room(8.32,VL,13.6,HALL0,'living',3)
    b3a=room(13.6,VL,B32,HALL0,'bedroom',3)
    b3b=room(8.32,HALL1,11.0,VR,'bedroom',3)
    b3c=room(11.0,HALL1,13.6,VR,'bedroom',3)
    k3=room(13.6,HALL1,15.6,VR,'kitchen',3)
    ba3=room(15.6,HALL1,17.0,VR,'bathroom',3)
    s3=room(17.0,HALL1,B32,VR,'storeroom',3)
    s3b=room(17.54,HALL0,B32,HALL1,'storeroom',3)
    open_pair(s3,s3b)
    door(8.32,6.2,1.0,'entrance')   # lobby1 -> hall3
    door(10.5,HALL0,0.9,'room')
    door(15.5,HALL0,0.8,'room')
    door(9.5,HALL1,0.8,'room')
    door(12.3,HALL1,0.8,'room')
    door(14.6,HALL1,0.8,'room')
    door(16.3,HALL1,0.8,'room')
    door(17.15,HALL1,0.8,'room')
    # ---------- UNIT 2 (5.5R, 110) uB32..28.38 ----------
    h2=room(B32,HALL0,C2L,HALL1,'corridor',2)
    lv2=room(B32,VL,23.0,HALL0,'living',2)
    b2a=room(23.0,VL,25.7,HALL0,'bedroom',2)
    b2b=room(25.7,VL,C2L,HALL0,'bedroom',2)
    b2c=room(B32,HALL1,20.3,VR,'bedroom',2)
    b2d=room(20.3,HALL1,23.0,VR,'bedroom',2)
    k2=room(23.0,HALL1,25.7,VR,'kitchen',2)
    ba2=room(25.7,HALL1,27.0,VR,'bathroom',2)
    s2=room(27.0,HALL1,C2L,VR,'storeroom',2)
    door(C2L,6.2,1.0,'entrance')    # stair2 -> hall2
    door(20.0,HALL0,0.9,'room')
    door(24.3,HALL0,0.8,'room')
    door(26.7,HALL0,0.8,'room')
    door(19.0,HALL1,0.8,'room')
    door(21.6,HALL1,0.8,'room')
    door(24.3,HALL1,0.8,'room')
    door(26.3,HALL1,0.8,'room')
    door(27.3,HALL1,0.8,'room')
    # ---------- UNIT 1 (3.5R, 88) uB1X..40.1 ----------
    h1=room(B1X,HALL0,UT,HALL1,'corridor',1)
    lv1=room(B1X,VL,36.0,HALL0,'living',1)
    b1a=room(36.0,VL,UT,HALL0,'bedroom',1)
    b1b=room(B1X,HALL1,35.6,VR,'bedroom',1)
    k1=room(35.6,HALL1,37.9,VR,'kitchen',1)
    ba1=room(37.9,HALL1,39.2,VR,'bathroom',1)
    s1=room(39.2,HALL1,UT,VR,'storeroom',1)
    door(B1X,6.2,1.0,'entrance')    # lobby2 -> hall1
    door(33.8,HALL0,0.9,'room')
    door(38.0,HALL0,0.8,'room')
    door(33.4,HALL1,0.8,'room')
    door(36.7,HALL1,0.8,'room')
    door(38.5,HALL1,0.8,'room')
    door(39.6,HALL1,0.8,'room')
    # ---------- public corridors around stair2 ----------
    l2a=room(30.73,VL,B1X,VR,'corridor',None)     # right of stair2
    l2b=room(28.38,6.71,30.73,VR,'corridor',None) # above stair2
    open_pair(l2a,l2b)
    door(30.73,2.5,1.2,'room')      # stair2 -> l2a (right edge)
    door(29.5,6.71,1.2,'room')      # stair2 -> l2b (top edge)

if __name__=='__main__':
    define()
    model=build()
    report(model)
    json.dump(model,open('/home/agent/work/layout.json','w'))
