import json, math
import build as b

walls=[]; seeds=[]; doors=[]
def wall(p,th=0.12): walls.append((p,th))
def seed(s,t,typ,u=None): seeds.append(((s,t),typ,u))
def door(s,t,w=0.85,kind='room'): doors.append(((s,t),w,kind))
SL=8.5; SR=25.0
T1=19.0; T2=37.5
SM=15.8   # west/east split

# ---------- public landings (west of each stair, open east to stair) ----------
# landing C extends west to facade (public hall)
seed(15.0,9.0,'corridor')
# landing B extends west to facade (public hall)
seed(13.5,27.7,'corridor')
wall([(16.8,45.99),(16.8,48.92)],0.15)
seed(17.4,47.4,'corridor')

# ---------- full-width demising walls ----------
wall([(SL,T1),(SR,T1)],0.2)
wall([(SL,T2),(SR,T2)],0.2)
for tw in [6.55,11.68,26.26,29.2,45.99]:
    wall([(SL,tw),(SR,tw)],0.2)
# unit2 above A: west portion of t48.92 wall (hall connects via door)
wall([(SL,48.92),(16.8,48.92)],0.2)
wall([(16.8,48.92),(18.04,48.92)],0.15)
wall([(18.04,48.92),(SR,48.92)],0.2)

# ---------- UNIT 0  below C  t[-2.9,6.55]  4.5rm 100 ----------
S0=16.0
wall([(S0,-1.6),(S0,6.55)],0.12)
wall([(SL,3.3),(S0,3.3)],0.12)
wall([(S0,3.3),(SR,3.3)],0.0)
wall([(SL,0.3),(S0,0.3)],0.12)
wall([(S0,0.3),(SR,0.3)],0.12)
wall([(13.8,-1.6),(13.8,0.3)],0.12)
seed(20.0,5.0,'living',0)
seed(20.0,1.8,'kitchen',0)
seed(20.0,-0.7,'bedroom',0)
seed(13.5,5.0,'bedroom',0)
seed(13.5,1.8,'bedroom',0)
seed(14.9,-0.7,'bathroom',0)
seed(12.9,-0.7,'corridor',0)
door(S0,5.0); door(S0,1.8); door(13.8,-0.7); door(12.9,0.3); door(20.0,0.3)
door(18.1,6.55,0.95,'entrance')

# ---------- UNIT 4  above C  t[11.68,T1]  3.5rm 81 ----------
wall([(SM,11.68),(SM,T1)],0.12)
wall([(SL,15.3),(SM,15.3)],0.12)
wall([(13.4,11.68),(13.4,13.4)],0.12)
wall([(SL,13.4),(13.4,13.4)],0.12)
wall([(SM,14.6),(SR,14.6)],0.0)
seed(20.0,16.8,'living',4)
seed(20.0,13.0,'kitchen',4)
seed(13.5,16.9,'bedroom',4)
seed(14.5,12.4,'bedroom',4)
seed(12.2,12.4,'bathroom',4)
door(SM,16.8); door(SM,12.4); door(13.4,12.4)
door(18.1,11.68,0.95,'entrance')

# ---------- UNIT 3  t[T1,26.26]  3.5rm 81 ----------
wall([(SM,T1),(SM,26.26)],0.12)
wall([(SL,22.6),(SM,22.6)],0.12)
wall([(13.4,20.6),(13.4,22.6)],0.12)
wall([(SL,20.6),(13.4,20.6)],0.12)
wall([(SM,22.0),(SR,22.0)],0.0)
seed(20.0,24.3,'living',3)
seed(20.0,20.0,'kitchen',3)
seed(13.5,24.3,'bedroom',3)
seed(14.5,21.5,'bedroom',3)
seed(12.2,21.5,'bathroom',3)
door(SM,24.3); door(SM,21.5); door(13.4,21.5)
door(17.7,26.26,0.95,'entrance')

# ---------- UNIT 1  above B  t[29.2,T2]  3.5rm 87 ----------
wall([(SM,29.2),(SM,T2)],0.12)
wall([(SL,33.2),(SM,33.2)],0.12)
wall([(13.4,29.2),(13.4,31.2)],0.12)
wall([(SL,31.2),(13.4,31.2)],0.12)
wall([(SM,32.6),(SR,32.6)],0.0)
seed(20.0,35.0,'living',1)
seed(20.0,30.8,'kitchen',1)
seed(13.5,35.0,'bedroom',1)
seed(14.5,30.2,'bedroom',1)
seed(12.2,30.2,'bathroom',1)
door(SM,35.0); door(SM,30.2); door(13.4,30.2)
door(17.7,29.2,0.95,'entrance')

# ---------- UNIT 5  t[T2,45.99]  3.5rm 93 ----------
wall([(SM,T2),(SM,45.99)],0.12)
wall([(SL,41.6),(SM,41.6)],0.12)
wall([(13.4,39.6),(13.4,41.6)],0.12)
wall([(SL,39.6),(13.4,39.6)],0.12)
wall([(SM,41.0),(SR,41.0)],0.0)
seed(20.0,43.6,'living',5)
seed(20.0,39.0,'kitchen',5)
seed(13.5,43.6,'bedroom',5)
seed(14.5,40.5,'bedroom',5)
seed(12.2,40.5,'bathroom',5)
door(SM,43.6); door(SM,40.5); door(13.4,40.5)
door(17.2,45.99,0.95,'entrance')

# ---------- UNIT 2  above A  t[48.92,57.6] + west-of-A strip  4.5rm 107 ----------
S2=16.8
wall([(S2,48.92),(S2,59.0)],0.12)
wall([(SL,53.0),(S2,53.0)],0.12)
wall([(SL,50.9),(S2,50.9)],0.12)
wall([(S2,52.6),(SR,52.6)],0.0)
wall([(SL,47.3),(13.6,47.3)],0.12)
wall([(13.6,45.99),(13.6,48.92)],0.12)
seed(20.0,55.0,'living',2)
seed(20.0,50.6,'kitchen',2)
seed(14.0,55.2,'bedroom',2)
seed(14.0,51.9,'bedroom',2)
seed(14.0,49.8,'bedroom',2)
seed(15.0,46.6,'corridor',2)
seed(12.0,46.6,'bathroom',2)
door(S2,55.0); door(S2,51.9); door(S2,49.8); door(13.6,46.6); door(14.8,48.92)
door(17.2,48.92,0.95,'entrance')

layout=b.build_auto(walls,seeds,doors)
json.dump(layout, open('/home/agent/work/layout.json','w'))
b.check(layout)
