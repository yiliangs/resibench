import json
from frame import *
F=0.4
walls=[];labels=[];doors=[]
def W(pts,t):
    walls.append({"path":[list(bw(p)) for p in pts],"thickness":t})
def L(p,typ,unit=None):
    l={"at":list(bw(p)),"type":typ}
    if unit is not None: l["unit"]=unit
    labels.append(l)
def D(p,w,kind="room"):
    doors.append({"at":list(bw(p)),"width":w,"kind":kind})
UE=0.175; EE=13.16-0.175
# stairs / landings
for vs in (11.14,33.03):
    W([(UE,vs),(6.86,vs)],0.3)          # demising
    W([(6.86,vs-2.14),(6.86,vs+2.14)],0.25)  # landing west wall
    for s in (-1,1):
        W([(6.86,vs+s*2.04),(8.78,vs+s*2.04)],0.2)
        W([(8.71,vs+s*1.37),(13.95,vs+s*1.37)],0.28)
    L((7.8,vs),"corridor")
# far-end walls
W([(UE,22.09),(EE,22.09)],0.45)
W([(5.0,21.86),(7.1,21.86)],0.3)
W([(5.0,22.31),(7.1,22.31)],0.2)
W([(5.0,0.45),(7.1,0.45)],0.2)
W([(5.0,43.73),(7.1,43.73)],0.24)
units=[(0,11.14,-1,10.965),(1,11.14,1,10.95),(2,33.03,-1,10.94),(3,33.03,1,10.97)]
for k,vs,d,we in units:
    P=lambda u,w:(u,vs+d*w)
    def WW(pts,t): W([P(*p) for p in pts],t)
    WW([(UE,3.66),(6.86,3.66)],0.12)
    WW([(4.6,0),(4.6,7.36)],0.12)
    WW([(4.6,7.36),(4.6,we)],0)
    WW([(4.6,2.44),(6.86,2.44)],0.12)
    WW([(6.86,2.04),(6.86,2.44)],0.12)
    WW([(6.86,3.66),(6.86,7.36)],0.12)
    WW([(4.6,5.56),(6.86,5.56)],0.12)
    WW([(4.6,7.36),(6.86,7.36)],0.12)
    WW([(6.86,7.36),(8.78,7.36)],0)
    WW([(8.78,1.37),(8.78,we)],0.15)
    WW([(8.78,6.0),(EE,6.0)],0.12)
    WW([(UE,3.6),(UE,7.8)],F)  # facade wall at balcony
    L(P(2.4,7.5),"living",k)
    L(P(-0.5,5.7),"balcony",k)
    L(P(2.4,1.8),"bedroom",k)
    L(P(5.7,1.2),"bathroom",k)
    L(P(7.8,4.5),"corridor",k)
    L(P(5.7,4.6),"bathroom",k)
    L(P(5.7,6.4),"storeroom",k)
    L(P(6.7,9.0),"kitchen",k)
    L(P(10.8,3.5),"bedroom",k)
    L(P(10.8,8.5),"bedroom",k)
    D(P(7.82,2.04),1.0,"entrance")
    D(P(8.78,2.9),0.85); D(P(8.78,6.7),0.85)
    D(P(4.6,3.05),0.85)
    D(P(5.75,2.44),0.8); D(P(5.75,3.66),0.8)
    D(P(6.86,6.46),0.8)
    D(P(UE,5.7),0.9)
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
