import json
from convert import report

WALLS=[]; LABELS=[]; DOORS=[]
OV=0.55
def split(x0,y0,x1,y1,axis,pos,t=0.12):
    if axis=='v':
        WALLS.append({"path":[[pos,y0-OV],[pos,y1+OV]],"thickness":t})
        return (x0,y0,pos,y1),(pos,y0,x1,y1)
    WALLS.append({"path":[[x0-OV,pos],[x1+OV,pos]],"thickness":t})
    return (x0,y0,x1,pos),(x0,pos,x1,y1)
def room(r,typ,u):
    x0,y0,x1,y1=r
    LABELS.append({"at":[round((x0+x1)/2,2),round((y0+y1)/2,2)],"type":typ,"unit":u})
def door(at,w=0.85,k="room"): DOORS.append({"at":at,"width":w,"kind":k})
def G(path,t=0.2): WALLS.append({"path":path,"thickness":t})

# ---- global demising + core walls ----
G([[6.22,10.14],[6.22,29.55]])      # unit1 | west corridor spine
G([[7.42,16.0],[7.42,27.12]])       # west spine | unit2
G([[1.5,10.14],[14.92,10.14]])      # unit3 | unit1/corridor/stair-south
G([[14.92,10.14],[16.3,10.14]])     # unit3 | east sliver
G([[8.97,12.59],[15.6,12.59]])      # unit2 | stair-top
G([[7.42,27.12],[14.0,27.12]])      # unit2 | stair-bottom
G([[6.22,29.55],[14.0,29.55]])      # unit0 | stair-top
G([[6.22,29.55],[6.22,31.5]])       # unit1 | unit0
G([[0.3,31.5],[6.22,31.5]])        # unit1 | unit0
G([[7.42,16.0],[15.5,16.0]],0.15)   # corridor/Cs north | unit2 main
G([[8.97,12.59],[8.97,16.0]],0.15)  # corridor spine-east | unit2 (above stair)
# public corridor: band x6.22..8.97 y10.14..12.59 + west spine x6.22..7.42 y12.59..29.55
#                  + east spine x7.42..8.97 y12.59..16
LABELS.append({"at":[6.8,14.0],"type":"corridor"})
door([6.22,13.0],0.95,"entrance")   # unit1 entrance
door([8.2,16.0],0.95,"entrance")    # unit2 entrance
door([11.5,10.14],0.95,"entrance")  # unit3 entrance
door([8.0,29.55],0.95,"entrance")   # unit0 entrance

# ---- UNIT 3 : south (4.5rm, 106) ----
u=3
A=(2.4,0.3,16.25,10.14)
w,e=split(*A,'v',9.2,0.2)
ws,wn=split(*w,'h',5.0,0.2)
b2,b3=split(*ws,'v',6.0,0.2); room(b2,"bedroom",u); room(b3,"bedroom",u)
wl,wr=split(*wn,'v',6.0,0.2)
ba,st=split(*wl,'h',7.4,0.2); room(ba,"bathroom",u); room(st,"storeroom",u)
room(wr,"corridor",u)
es,en=split(*e,'h',4.2,0.2); room(es,"living",u)
el,er=split(*en,'v',12.6,0.2)
k,h=split(*el,'h',6.8,0.2); room(k,"kitchen",u); room(h,"corridor",u)
b1,bb=split(*er,'h',7.8,0.2); room(b1,"bedroom",u)
bt,bs=split(*bb,'v',14.4,0.2); room(bt,"bathroom",u); room(bs,"storeroom",u)
door([9.2,2.4]); door([9.2,5.6]); door([9.2,8.6])
door([6.0,2.4]); door([6.0,6.2]); door([6.0,8.6])
door([12.6,5.5]); door([12.6,9.0]); door([14.4,9.0])
door([10.5,6.8]); door([10.5,4.2])

# ---- UNIT 1 : west column (4.5rm, 98) ----
u=1
B=(1.0,10.14,6.22,27.12)
bw,be=split(*B,'v',4.9,0.15)
eh,ek=split(*be,'h',21.0); room(eh,"corridor",u); room(ek,"kitchen",u)
r1,r2=split(*bw,'h',15.2)
r3,r4=split(*r2,'h',19.2)
r5,r6=split(*r4,'h',23.2)
room(r1,"living",u); room(r3,"bedroom",u); room(r5,"bedroom",u); room(r6,"bedroom",u)
G([[0.3,27.12],[4.9,27.12]],0.12)
N1=(0.3,27.12,6.22,31.5)
na,nb=split(*N1,'v',4.9); room(nb,"corridor",u)
na1,na2=split(*na,'h',29.0); room(na1,"bathroom",u); room(na2,"storeroom",u)
door([4.9,13.0]); door([4.9,17.2]); door([4.9,21.2]); door([4.9,25.2]); door([4.9,28.0]); door([4.9,30.2])
door([5.5,21.0]); door([3.0,29.0])

# ---- UNIT 2 : mid-east (4.5rm, 98) ----
u=2
Cm=(7.42,16.0,15.5,27.12)
cw,ce=split(*Cm,'v',11.3,0.15)
h2,k2=split(*cw,'h',22.5); room(h2,"corridor",u)
k2a,k2b=split(*k2,'v',9.3); room(k2a,"kitchen",u); room(k2b,"storeroom",u)
e1,e2=split(*ce,'h',21.0); room(e1,"living",u)
e3,e4=split(*e2,'h',24.2); room(e3,"bedroom",u); room(e4,"bedroom",u)
G([[11.3,12.59],[11.3,16.0]],0.15)
Cs=(8.97,12.59,15.5,16.0)
ca,cb=split(*Cs,'v',11.3); room(ca,"bathroom",u); room(cb,"bedroom",u)
door([11.3,18.5]); door([9.0,22.5]); door([11.3,25.5]); door([13.0,21.0]); door([13.0,24.2])
door([10.0,16.0]); door([13.0,16.0]); door([9.3,25.0])

# ---- UNIT 0 : north (3.5rm, 79) ----
u=0
dw=(0.93,31.5,6.22,36.89)
G([[6.22,31.5],[6.22,36.89]],0.2)   # unit0 bedrooms | hall/living
w1,w2=split(*dw,'h',34.2,0.2); room(w1,"bedroom",u); room(w2,"bedroom",u)
de=(6.22,29.55,13.91,36.89)
el,er=split(*de,'v',10.5,0.2)
lh,lb=split(*el,'h',33.2,0.2); room(lh,"corridor",u); room(lb,"living",u)
kk,bb=split(*er,'h',33.2,0.2); room(kk,"kitchen",u)
bb1,bb2=split(*bb,'v',12.0,0.2); room(bb1,"bathroom",u); room(bb2,"storeroom",u)
door([6.22,33.0]); door([6.22,35.5]); door([10.5,31.3]); door([10.5,35.0])
door([8.0,33.2]); door([12.0,35.0])

spec={"facade":0.3,"walls":WALLS,"labels":LABELS,"doors":DOORS}
json.dump(spec,open('/home/agent/work/draft.json','w'))
report(spec)
