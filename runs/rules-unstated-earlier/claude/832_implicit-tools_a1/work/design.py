from base import *
import sys
P=dict(Ys=7.4,Yn=20.3,Yw=20.9,Xc=4.95,Xs=11.5,Xn=12.7,Ye=16.2,Xcap=13.4,Xk=11.555)
F=0.3
INS=OUTL.buffer(-0.15,join_style=2)
walls=[];labels=[];doors=[]
def W(path,t=0.12,clip=False):
    if clip:
        g=LineString(path).intersection(INS)
        if g.geom_type=='MultiLineString': g=max(g.geoms,key=lambda q:q.length)
        path=list(g.coords)
    walls.append(([tuple(map(float,p)) for p in path],t))
def L(x,y,t,u=None): labels.append(((x,y),t,u))
def Dr(x,y,w=0.8,k='room'): doors.append(((x,y),w,k))
p=P
Ys,Yn,Yw,Xc,Xs,Xn,Ye,Xcap,Xk=[p[k] for k in 'Ys Yn Yw Xc Xs Xn Ye Xcap Xk'.split()]
T=0.25
# --- structure
W([(-2,Ys),(Xk,Ys)],T,True)
W([(Xc,Ys),(Xc,Yw)],T)
W([(-2,Yw),(Xc,Yw)],T,True)
W([(Xc,Yn),(Xcap,Yn)],T)
W([(Xk,Ys),(Xk,Ye)],T)
W([(Xk,9.14),(25,9.14)],T,True)
W([(11.43,Ye),(25,Ye)],T,True)
W([(Xcap,Ye),(Xcap,Yn)],T)
W([(Xs,-2),(Xs,Ys)],T,True)
W([(Xn,Yn),(Xn,30)],T,True)
# corridor
L(6.0,14.0,'corridor')
Dr(Xk,8.5,1.0,'entrance')   # SE
Dr(6.4,Ys,1.0,'entrance')   # SW
Dr(Xc,12.3,1.0,'entrance')  # W
Dr(6.4,Yn,1.0,'entrance')   # NW
Dr(12.4,Ye,1.0,'entrance')  # E
Dr(Xcap,19.5,1.0,'entrance')# NE
# --- SW unit 0
u=0
W([(4.6,-2),(4.6,Ys)],0.12,True)
W([(-2,5.6),(4.6,5.6)],0,True)
W([(4.6,4.4),(Xs,4.4)])
W([(7.6,-2),(7.6,4.4)],0.12,True)
W([(8.6,4.4),(8.6,Ys)])
L(2.4,3,'living',u);L(2.4,6.6,'kitchen',u);L(6,2.5,'bedroom',u);L(9.2,2.5,'bedroom',u)
L(6.5,6,'corridor',u);L(9.7,6,'bathroom',u)
Dr(4.6,5.0,0.9);Dr(5.8,4.4);Dr(8.1,4.4);Dr(8.6,6.0,0.8)
# --- SE unit 1
u=1
W([(Xs,4.3),(14.6,4.3)])
W([(14.6,-2),(14.6,Ys)],0.12,True)
W([(13.4,4.3),(13.4,Ys)])
W([(Xk,Ys),(13.4,Ys)])
W([(14.6,Ys),(16.6,Ys)])
W([(16.6,4.6),(16.6,9.14)])
W([(16.6,4.6),(25,4.6)],0.12,True)
W([(14.6,4.6),(16.6,4.6)],0)
L(12.8,2.3,'bedroom',u);L(17.5,2.5,'living',u);L(15.6,5.9,'kitchen',u)
L(18.5,6.8,'bedroom',u);L(12.4,5.7,'bathroom',u);L(14,8.2,'corridor',u)
Dr(14.0,4.3);Dr(13.4,6.0,0.8);Dr(15.6,Ys,0.9);Dr(16.6,8.3)
# --- W unit 2
u=2
W([(-2,11.0),(Xc,11.0)],0.12,True)
W([(-2,13.6),(Xc,13.6)],0.12,True)
W([(2.6,11.0),(2.6,13.6)])
W([(2.6,17.8),(Xc,17.8)],0); W([(2.6,17.8),(2.6,Yw)],0)
L(2.5,9.2,'bedroom',u);L(1.5,12.3,'bathroom',u);L(3.7,12.3,'corridor',u);L(2,16,'living',u);L(3.7,19.3,'kitchen',u)
Dr(3.7,11.0);Dr(2.6,12.3,0.8);Dr(3.7,13.6,0.9)
# --- E unit 3
u=3
W([(14.0,9.14),(14.0,Ye)])
W([(Xk,11.2),(14.0,11.2)])
W([(14.0,12.25),(25,12.25)],0.12,True)
W([(16.0,14.0),(16.0,Ye)],0); W([(14.0,14.0),(16.0,14.0)],0)
L(12.8,10.2,'bathroom',u);L(12.8,13.5,'corridor',u);L(16.5,10.8,'bedroom',u);L(17.5,14.2,'living',u);L(15.0,15,'kitchen',u)
Dr(12.8,11.2,0.8);Dr(14.0,11.75);Dr(14.0,13.0,0.9)
# --- NW unit 4
u=4
W([(4.6,Yw),(4.6,30)],0.12,True)
W([(-2,22.3),(4.6,22.3)],0,True)
W([(4.6,23.2),(Xn,23.2)])
W([(8.4,23.2),(8.4,30)],0.12,True)
W([(9.8,Yn),(9.8,23.2)])
L(2.4,24.5,'living',u);L(2.4,21.8,'kitchen',u);L(6.5,25,'bedroom',u);L(10.5,25,'bedroom',u);L(7,21.8,'corridor',u);L(11,21.8,'bathroom',u)
Dr(4.6,21.75,0.8);Dr(6.5,23.2);Dr(9.0,23.2);Dr(9.8,21.8)
# --- NE unit 5
u=5
W([(15.4,Ye),(15.4,23.0)])
W([(Xcap,18.6),(15.4,18.6)])
W([(15.4,19.8),(25,19.8)],0.12,True)
W([(Xn,23.0),(16.0,23.0)])
W([(16.0,23.0),(16.0,30)],0.12,True)
W([(15.4,22.0),(18.0,22.0)],0); W([(18.0,19.8),(18.0,22.0)],0)
L(14.4,17.4,'bathroom',u);L(17.5,18,'bedroom',u);L(14.4,21.5,'corridor',u);L(14.4,25,'bedroom',u);L(18.5,24,'living',u);L(16.4,20.8,'kitchen',u)
Dr(14.4,18.6,0.8);Dr(15.4,19.2);Dr(14.0,23.0);Dr(15.4,21.0,0.9)
