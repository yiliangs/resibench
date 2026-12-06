from build import *
import build
FAC = 0.22; build.FAC = FAC
DEM = 0.15; PART = 0.1; CW = 0.15
P = Plan()
sA_l, sA_r, sA_t = 10.778, 13.308, 4.456
sB_l, sB_r, sB_t = 33.189, 35.697, 4.467
sC_l, sC_r, sC_t = 42.701, 45.187, 4.58
eA = (11.251, 12.832, 4.645, 6.512)
eB = (33.665, 35.235, 4.657, 6.535)
TB=-1.3; TT=11.1
def V(s,t0=TB,t1=TT,th=PART): P.wall([(s,t0),(s,t1)],th)
def H(t,s0,s1,th=PART): P.wall([(s0,t),(s1,t)],th)
def R(u,typ,s,t): P.room(u,typ,s,t)
def D(s,t,w,k='room'): P.door(s,t,w,k)

V(13.308,sA_t-0.1,TT,DEM); V(20.5,TB,TT,DEM); V(27.5,TB,TT,DEM); V(40.0,TB,TT,DEM)
V(sA_l-CW/2,TB,sA_t+0.1,CW); V(sA_r+CW/2,TB,sA_t+0.1,CW); H(sA_t+CW/2,sA_l-0.1,sA_r+0.1,CW)
V(sB_l-CW/2,0.5,sB_t+0.1,CW); V(sB_r+CW/2,TB,sB_t+0.1,CW); H(sB_t+CW/2,sB_l-0.1,sB_r+0.1,CW)
V(sC_l-CW/2,TB,sC_t+0.1,CW); V(sC_r+CW/2,TB,sC_t+0.1,CW); H(sC_t+CW/2,sC_l-0.1,sC_r+0.1,CW)
for (l,r,b,t) in [eA,eB]:
    P.wall([(l-CW/2,b-CW/2),(r+CW/2,b-CW/2),(r+CW/2,t+CW/2),(l-CW/2,t+CW/2),(l-CW/2,b-CW/2)],CW)
H(0.5,27.4,sB_l,DEM); R(None,'corridor',30.3,-0.25)

# ===== U0 =====
V(7.95,TB,sA_t+CW/2); H(1.7,7.95,sA_l,0); H(sA_t+CW/2,3.64,11.15,PART)
V(7.7,sA_t+CW/2,TT); H(5.68,7.7,9.9,PART); H(7.73,7.7,11.15,PART); V(9.9,5.68,7.73,PART)
V(11.15,sA_t+CW/2,TT,PART); V(9.05,1.7,3.3,PART); H(3.3,9.05,sA_l,PART)
R(0,'living',5.9,1.7); R(0,'kitchen',9.4,0.3); R(0,'corridor',8.6,3.9); R(0,'storeroom',9.8,2.5)
R(0,'bedroom',5.7,7.6); R(0,'corridor',9.4,5.1); R(0,'bathroom',8.8,6.7); R(0,'bedroom',9.4,9.3)
D(sA_l-CW/2,3.9,1.0,'entrance'); D(7.95,3.9,0.9); D(7.95,0.3,1.3)
D(9.0,sA_t+CW/2,0.9); D(9.3,5.68,0.9); D(10.4,7.73,0.9); D(5.7,sA_t+CW/2,0.9); D(9.05,2.5,0.9); D(7.7,5.1,0.9)

# ===== U1 =====
H(4.4,13.308,20.5,PART); V(17.4,TB,4.4); H(3.0,17.4,20.5,0)
V(16.9,4.4,TT); H(5.6,16.9,20.5,PART); V(18.8,5.6,TT); H(9.9,16.9,20.5,PART)
R(1,'living',15.3,1.7); R(1,'kitchen',18.9,1.0); R(1,'corridor',18.9,3.7)
R(1,'bedroom',15.1,7.6); R(1,'corridor',18.6,5.0); R(1,'bathroom',17.8,7.7); R(1,'storeroom',19.6,7.7)
D(sA_r+CW/2,1.7,1.0,'entrance'); D(17.4,3.7,0.9); D(18.6,4.4,0.9); D(16.9,5.0,0.9); D(17.8,5.6,0.9); D(19.6,5.6,0.9)

# ===== U2 =====
H(4.4,20.5,27.5,PART); V(25.6,TB,4.4); H(0.5,20.5,25.6,0); H(-0.7,25.6,27.5,PART); H(0.8,25.6,27.5,PART)
V(23.8,4.4,TT); H(5.7,23.8,27.5,PART)
R(2,'living',22.8,2.5); R(2,'kitchen',22.8,-0.2); R(2,'corridor',26.5,0.0); R(2,'bathroom',26.5,2.6)
R(2,'bedroom',22.1,7.6); R(2,'corridor',25.6,5.0); R(2,'bedroom',25.6,8.2)
D(27.5,-0.25,1.0,'entrance'); D(25.6,0.0,0.9); D(26.5,0.8,0.9); D(24.7,4.4,0.9); D(23.8,5.0,0.9); D(25.6,5.7,0.9)

# ===== U3 =====
H(4.4,27.5,40.0,PART); H(6.5,30.75,40.0,PART); H(6.5,27.5,30.75,0)
V(30.8,0.5,4.4); V(30.75,4.4,6.5); V(31.95,4.4,6.5); V(36.34,4.4,TT)
R(3,'bedroom',29.2,2.4); R(3,'corridor',32.0,2.4)
R(3,'kitchen',29.2,5.5); R(3,'corridor',31.35,5.5); R(3,'bathroom',32.8,5.5); R(3,'corridor',35.8,5.5); R(3,'bathroom',37.6,5.5)
R(3,'living',31.0,8.7); R(3,'bedroom',37.6,8.7); R(3,'bedroom',37.3,1.7)
D(sB_l-CW/2,2.4,1.0,'entrance'); D(30.8,2.4,0.9); D(31.3,4.4,0.9); D(30.75,5.5,0.9); D(31.3,6.5,0.9)
D(32.5,4.4,0.9); D(35.8,6.5,0.9); D(36.34,5.5,0.9); D(36.1,4.4,0.9); D(36.34,8.0,0.9)

# ===== U4 =====
H(4.4,40.0,42.626,PART); H(4.4,42.626,51.39,PART); V(46.6,TB,4.4); H(2.6,46.6,51.39,PART); V(49.0,2.6,4.4,PART); H(0.8,45.262,46.6,PART)
H(6.0,43.5,47.5,PART); V(43.5,4.4,TT); V(46.5,6.0,TT); V(47.5,4.4,6.0,PART); H(6.0,47.5,51.39,0)
R(4,'bathroom',41.3,1.7); R(4,'bathroom',45.9,0.0); R(4,'corridor',45.9,2.5); R(4,'bedroom',48.9,0.8); R(4,'bathroom',47.8,3.5); R(4,'bathroom',50.0,3.5)
R(4,'corridor',45.0,5.2); R(4,'bedroom',41.7,7.6); R(4,'bedroom',45.0,8.2); R(4,'living',48.8,8.4); R(4,'kitchen',49.5,5.2)
D(44.0,sC_t+CW/2,1.0,'entrance'); D(41.3,4.4,0.9); D(45.9,4.4,0.9); D(45.9,0.8,0.9); D(46.6,1.0,0.9); D(46.6,3.5,0.9); D(50.0,2.6,0.9)
D(43.5,5.2,0.9); D(45.0,6.0,0.9); D(47.0,6.0,0.9); D(47.5,5.2,0.9); D(49.5,6.0,1.3)

if __name__=='__main__':
    report(P)
    from checks import analyze
    analyze(P)
    export(P)
