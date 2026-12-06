exec(open('/home/agent/work/base.py').read())
TI=0.12
# ---- party walls
dw=BF.l(*RSW)[0]
WR([RSW,B(DFU,12.8),B(DFU,10)],T,s=False,e=True)   # D/F wall
WR([RSE,R(EFU,RLS),R(EFU,-6)],T,s=False,e=True)  # E/F wall
WF([B(CDU,10),B(CDU,20)],T)       # C/D wall
# ================= unit 0 (B) : L frame
WR([L(-1.0,8.3),L(2.0,8.3),L(2.0,11)],TI)
WR([L(-1.0,4.6),L(0.4,4.6),L(0.4,7)],TI)
W([L(2.0,8.3),L(2.0,6.2),L(3.4,6.2)],TI)
WR([L(3.4,3.0),L(3.4,6.2),L(6.0,6.2)],TI)
W([L(2.0,6.2),L(2.0,4.4),L(3.4,4.4)],TI)
WR([L(2.0,9.6),L(4.4,9.6),L(4.4,11)],0,s=False)
ent=inter(ocL[0],ocL[1],L(-0.85,0),L(-0.85,3))
Door(ent,1.0,'entrance')
for p in [L(1.2,8.3),L(0.4,6.5),L(2.0,7.3),L(3.4,3.4),L(2.0,5.3)]: Door(p,0.8)
for p,t in [(L(0,10.5),'bedroom'),(L(3.2,11),'kitchen'),(L(5,8),'living'),(L(5,4.6),'bedroom'),(L(-0.6,6.5),'bathroom'),(L(-0.5,3.3),'corridor'),(L(2.7,5.3),'storeroom')]:
    Lab(p,t,0)
# ================= unit 4 (A) : L frame
WR([L(-3,9.3),L(-5,9.3)],TI)
WR([L(-3.3,8),L(-3.3,-1.9)],TI,e=False)
WR([L(-2.5,-1.9),L(-5,-1.9)],TI)
for v in [5.8,2.3,0.0]: WR([L(-4,v),L(-5,v)],TI)
WR([L(-3.3,-1.9),L(-3.3,-4.6),L(-6,-4.6)],0,s=False)
WR([B(11.6,10),B(11.6,11.9),B(13,11.9)],0.2)
Door(L(-1.75,0.6),1.0,'entrance')
for p in [L(-2.6,9.3),L(-3.3,8.4),L(-3.3,4.9),L(-3.3,1.4),L(-3.3,-1.0)]: Door(p,0.8)
Door(L(-2.55,-1.9),0.9); Door(B(13.0,11.9),0.9)
for p,t in [(L(-4.5,11),'bedroom'),(L(-5,7.5),'bedroom'),(L(-5,4),'bedroom'),(L(-5,1.2),'bathroom'),(L(-5,-1),'bathroom'),
            (L(-2.6,4),'corridor'),(L(-4.8,-3.2),'kitchen'),(B(13,14.5),'living'),(B(13,10.6),'balcony')]:
    Lab(p,t,4)
# ================= unit 3 (C) : B frame
WR([B(16,18.9),B(20,18.9)],TI)
for u in [17.5,20.6]: WR([B(u,19.5),B(u,21)],TI)
WR([B(16,17.3),B(20,17.3)],TI)
WR([B(15.5,15.0),B(20.6,15.0),B(20.6,16.5)],TI)
for u in [17.3,19.3]: WR([B(u,16),B(u,16.5)],TI)
WR([B(17.4,10),B(17.4,12.8),B(16,12.8)],0)
WR([B(20.6,10.5),B(20.6,12.6),B(22,12.6)],0.2)
Door(B(14.45,18.1),1.0,'entrance')
for u in [16.0,19.0,22.0]: Door(B(u,18.9),0.8)
for u in [16.0,18.3,19.95]: Door(B(u,17.3),0.8)
Door(B(22.0,17.3),0.9); Door(B(21.5,12.6),0.9)
for p,t in [(B(16,21),'bedroom'),(B(19,21),'bedroom'),(B(22,21),'bedroom'),(B(19,18.1),'corridor'),(B(16,16.2),'bathroom'),
            (B(18.3,16.2),'bathroom'),(B(19.95,16.2),'storeroom'),(B(19,13),'living'),(B(16,11),'kitchen'),(B(22,11),'balcony')]:
    Lab(p,t,3)
# ================= unit 1 (D) : B frame
WR([B(25,15.9),B(25.6,15.9)],TI,e=False)
WR([B(27.0,15.9),B(31,15.9)],TI,s=False)
WR([B(25,DTOP),B(30,DTOP)],TI)
for u in [27.0,30.2]: WR([B(u,18.5),B(u,20)],TI)
WR([B(27.0,15),B(27.0,10)],TI)
WR([B(24.5,12.4),B(26.5,12.4)],TI)
WR([B(25.6,13),B(25.6,15)],TI)
WR([B(30.8,15),B(30.8,13.5)],TI)
Door(B(DLU,16.65),1.0,'entrance')
for p in [B(25.4,DTOP),B(28.6,DTOP),B(31.4,DTOP),B(26.3,12.4),B(25.6,14.2),B(31.6,15.9)]: Door(p,0.8)
Door(B(29.0,15.9),0.9)
for p,t in [(B(25.4,19.5),'bedroom'),(B(28.6,19.5),'bedroom'),(B(31.5,19.5),'kitchen'),(B(28,16.65),'corridor'),
            (B(24.6,14),'bathroom'),(B(31.6,14.3),'bathroom'),(B(25.4,10.3),'bedroom'),(B(29,11),'living')]:
    Lab(p,t,1)
# ================= unit 2 (E) : R frame
WR([R(1,-1.0),R(6.0,-1.0)],TI,e=False)
WR([R(6.0,-1.0),R(8,-1.0)],TI,s=False)
W([R(6.0,-1.0),R(6.0,-6.4)],TI)
WR([R(5,-6.4),R(8,-6.4)],TI)
WR([R(6.0,-3.9),R(8,-3.9)],TI,s=False)
WR([R(3.8,0),R(3.8,2)],TI)
ent=inter(ocR[-2],ocR[-1],R(-5,-1.7),R(5,-1.7)); Door(ent,1.0,'entrance')
for p in [R(2.0,-1.0),R(6.0,-5.2),R(5.3,-6.4),R(6.0,-2.5)]: Door(p,0.8)
Door(R(5.0,-1.0),0.9)
for p,t in [(R(2,-1.7),'corridor'),(R(2,1.5),'bedroom'),(R(5.5,1.5),'living'),(R(7.5,-2.5),'bathroom'),(R(7.5,-5.2),'kitchen'),(R(7,-8),'bedroom')]:
    Lab(p,t,2)

# ================= unit 5 (F)
WR([B(34.6,10),B(34.6,12)],TI)
W([B(34.6,11.42),B(38.3,11.42),R(-4.0,-4.0),R(-0.1,-4.0),R(-0.1,-6.0),R(1.3,-6.0)],TI)
WR([B(38.3,11.42),B(38.3,9.5)],TI,s=False)
WR([R(1.3,-3),R(1.3,-8)],TI)
WR([R(2,-5.0),R(3,-5.0)],TI)
W([R(-2.1,-4.0),R(-2.1,-5.8),R(-0.1,-5.8)],TI)
WR([R(-4.0,-4.0),R(-4.0,-6)],0,s=False)
Door(B(35.6,12.8),1.0,'entrance')
for p in [B(34.6,12.0),B(36.5,11.42),R(-1.1,-4.0),R(1.3,-3.8),R(1.3,-5.5)]: Door(p,0.8)
Door(R(-3.0,-4.0),0.9)
for p,t in [(B(33,10.5),'bedroom'),(B(36.5,9.8),'bedroom'),(B(36,12.0),'corridor'),((41.3,2.2),'kitchen'),(R(-1.5,-7.5),'living'),
            (R(-1.1,-4.9),'bathroom'),(R(2.9,-3.8),'bathroom'),(R(2.9,-7.5),'bedroom')]:
    Lab(p,t,5)
