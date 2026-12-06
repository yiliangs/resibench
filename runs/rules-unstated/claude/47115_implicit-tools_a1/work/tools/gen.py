import json,sys,math
sys.path.insert(0,'tools')
from rot import *
from shapely.geometry import Polygon,LineString,Point
inp=json.load(open('input.json'))
OL=Polygon([fwd(p) for p in inp['outline']])
F=0.3; D=0.2; P=0.1
walls=[];labels=[];doors=[]
def ray(x,y,dx,dy):
    # first outline crossing from (x,y) in direction; return point backed off F/2
    L=LineString([(x,y),(x+dx*30,y+dy*30)])
    it=L.intersection(OL.exterior)
    pts=[it] if it.geom_type=='Point' else list(getattr(it,'geoms',[]))
    ds=sorted(math.hypot(p.x-x,p.y-y) for p in pts if p.geom_type=='Point')
    d=ds[0]-F/2
    return (round(x+dx*d,3),round(y+dy*d,3))
S=lambda x,y=21: ray(x,y,0,-1)
N=lambda x,y=26: ray(x,y,0,1)
Wf=lambda y,x=0: ray(x,y,-1,0)
Ef=lambda y,x=58: ray(x,y,1,0)
def W(path,t=P): walls.append({'path':[list(p) for p in path],'thickness':t})
def Z(path): W(path,0)
def LB(x,y,t,u=None):
    d={'at':[x,y],'type':t}
    if u is not None: d['unit']=u
    labels.append(d)
def DR(x,y,w=0.8,k='room'): doors.append({'at':[x,y],'width':w,'kind':k})
U={}  # name->unit index placeholder
# ---------------- WEST WING ----------------
# x=7.62 full height wall (S|c1, lobby|c1, stair|c1)
W([S(7.62),N(7.62,26)],D)
W([Wf(21.8),(3.5,21.8),(3.5,23.5),(7.62,23.5)],D)
W([(-1.0,23.4),(1.29,23.4),(1.29,25.0)],0.24)
W([(0.68,25.09),(2.45,25.09)],0.24)
W([(0.68,25.09),(0.68,27.83),(5.46,27.83)],0.24)
W([Wf(28.33),(-1.0,28.33),(-1.0,21.8)],D)
# lobby W
LB(2.0,22.6,'corridor')
DR(-1.0,22.6,1.0,'entrance')   # studio W
DR(0.2,23.4,1.0,'entrance')    # tower
DR(3.5,22.65,1.0,'entrance')   # S
DR(7.62,24.4,1.0,'entrance')   # c1
# studio W  (unit 'SW')
W([(-2.75,21.8),(-2.75,24.1),Wf(24.1)])
Z([(-2.75,23.4),(-1.0,23.4)])
Z([(-2.75,24.1),(-2.75,25.4),(-1.0,25.4)])
LB(-1.9,22.6,'corridor','SW'); LB(-3.8,23.0,'bathroom','SW'); LB(-1.9,24.4,'kitchen','SW'); LB(-3.0,26.6,'living','SW')
DR(-2.75,22.6,0.8)
# tower (unit 'T')
W([(-1.0,28.33),(-1.0,31.7)])
W([Wf(31.7),(4.37,31.7)])
W([(0.68,27.83),(0.68,27.93)])  # nothing (keeps join)
W([(0.68,29.25),(2.55,29.25)])
W([(0.68,29.25),(0.68,31.7)])
W([(2.55,27.83),(2.55,31.7)])
Z([(1.9,31.7),N(1.9,33)])
LB(-0.2,26.0,'corridor','T'); LB(-3.0,29.8,'bedroom','T'); LB(1.6,30.5,'bathroom','T'); LB(3.9,29.5,'bedroom','T')
LB(-1.5,33.3,'living','T'); LB(3.0,33.3,'kitchen','T')
DR(-1.0,29.0,0.8); DR(2.55,28.55,0.8); DR(1.6,29.25,0.8); DR(-0.15,31.7,0.9)
# S unit
W([S(3.5),(3.5,21.8)])
W([(3.5,20.6),(7.62,20.6)])
W([(5.05,20.6),(5.05,23.5)])
Z([(1.0,S(1.0)[1]),(1.0,21.8)])
LB(-2.5,19.8,'living','S'); LB(2.2,20.0,'kitchen','S'); LB(5.6,19.2,'bedroom','S'); LB(4.3,22.2,'corridor','S'); LB(6.3,22.2,'bathroom','S')
DR(3.5,21.2,0.8); DR(4.3,20.6,0.8); DR(5.05,22.4,0.8)
# c1 / c2
W([S(12.7),N(12.7,26)],D)
W([(7.62,23.25),(12.7,23.25)]); W([(7.62,25.5),(12.7,25.5)])
W([(9.35,23.25),(9.35,25.5)]); W([(11.55,23.25),(11.55,25.5)])
Z([(10.4,23.25),(10.4,21.2),(12.7,21.2)])
LB(8.5,24.4,'corridor','c1'); LB(10.4,24.4,'bathroom','c1'); LB(12.1,24.4,'storeroom','c1'); LB(9.0,20.0,'living','c1'); LB(11.5,22.2,'kitchen','c1'); LB(10.2,27.0,'bedroom','c1')
DR(8.5,23.25,0.9); DR(8.5,25.5,0.8); DR(9.35,24.4,0.8); DR(12.1,23.25,0.8)
W([S(17.54),(17.54,27.02),(18.63,27.02),N(18.63,28)],D)
W([(12.7,23.25),(17.54,23.25)]); W([(12.7,25.5),(17.54,25.5)])
W([(15.85,23.25),(15.85,25.5)]); W([(13.75,23.25),(13.75,25.5)])
Z([(14.9,23.25),(14.9,21.2),(12.7,21.2)])
W([(16.95,28.4),(18.63,28.4)])
LB(16.7,24.4,'corridor','c2'); LB(14.8,24.4,'bathroom','c2'); LB(13.2,24.4,'storeroom','c2'); LB(15.5,19.5,'living','c2'); LB(13.8,22.2,'kitchen','c2'); LB(15.0,27.0,'bedroom','c2'); LB(17.85,29.5,'storeroom','c2')
DR(16.7,23.25,0.9); DR(16.7,25.5,0.8); DR(15.85,24.4,0.8); DR(13.2,23.25,0.8); DR(17.85,28.4,0.8)
DR(17.54,24.6,1.0,'entrance')
# ---------------- MAIN BAR ----------------
YC=23.77; YN=25.48; YC2=24.45; YN2=26.15
J=[23.1,33.0,39.2,49.8]
def yc(x):
    return YC2 if (J[0]<x<J[1] or J[2]<x<J[3]) else YC
W([(17.54,YC),(J[0],YC),(J[0],YC2),(J[1],YC2),(J[1],YC),(J[2],YC),(J[2],YC2),(J[3],YC2),(J[3],YC),(57.2,YC),(57.2,YN2)],0.24)
W([N(21.62,28),(21.62,27.05),(22.45,27.05),(22.45,YN2),(33.62,YN2),(33.62,27.06),(34.93,27.06),N(34.93,28)],D)
W([N(37.48,28),(37.48,27.05),(38.66,27.05),(38.66,YN2),(49.92,YN2),(49.92,26.99),(51.2,26.99),N(51.2,28)],D)
W([N(53.81,28),(53.81,27.04),(55.07,27.04),(55.07,YN2),Ef(YN2)],D)
W([(19.18,25.28),(20.54,25.28)],0.26); W([(35.51,25.29),(36.78,25.29)],0.26); W([(51.78,25.24),(53.11,25.24)],0.26)
for p,t in [([(18.63,30.5),(21.62,30.5)],0.14),([(34.93,30.5),(37.48,30.5)],0.14),([(51.2,30.5),(53.81,30.5)],0.14),
 ([(18.635,26.55),(18.635,27.02)],0.22),([(21.605,26.53),(21.605,27.05)],0.18),([(34.73,26.6),(34.73,27.06)],0.22),
 ([(37.68,26.48),(37.68,27.05)],0.22),([(51.0,26.47),(51.0,26.99)],0.23),([(53.995,26.54),(53.995,27.04)],0.17)]: W(p,t)
LB(18.4,24.6,'corridor'); LB(28,25.3,'corridor'); LB(44,25.3,'corridor'); LB(55,24.6,'corridor')
def studio(name,x0,x1,nside,nwall,yn):
    # x0,x1: side wall centres of main part; nwall: centre of stair-side wall (nook outer)
    yt=N((x0+x1)/2,28)[1]
    if nside=='E':
        xb=x1-2.0; xh=xb-1.3; far=nwall; sg=1
    else:
        xb=x0+2.0; xh=xb+1.3; far=nwall; sg=-1
    ybk=28.35
    W([(xb,yn),(xb,ybk),(far,ybk)])
    Z([(xb,ybk),(xb,yt)])
    Z([(xh,yn),(xh,27.6),(xb,27.6)])
    LB((xh+xb)/2,26.9,'corridor',name)
    DR((xh+xb)/2,yn,0.9,'entrance')
    DR(xb,26.95,0.8)
    LB((xb+(x1 if sg>0 else x0))/2,27.3,'bathroom',name)
    LB((xb+(x1 if sg>0 else x0))/2,29.4,'kitchen',name)
    LB((x0+xh)/2 if sg>0 else (xh+x1)/2,28.6,'living',name)
W([(28.05,YN2),N(28.05,28)],D)
W([(44.29,YN2),N(44.29,28)],D)
W([(57.2,YN2),N(57.2,28)],D) if False else None
studio('B1',22.45,28.05,'W',21.62,YN2)
studio('B2',28.05,33.62,'E',34.93,YN2)
studio('C1',38.66,44.29,'W',37.48,YN2)
studio('C2',44.29,49.92,'E',51.2,YN2)
W([(56.55,YN2),(56.55,28.35),(58.65,28.35),(58.65,YN2)])
Z([(55.07,27.0),(55.07,27.6),(56.55,27.6)]); Z([(56.55,28.35),N(56.55,29)])
LB(55.85,26.9,'corridor','D'); LB(57.6,27.3,'bathroom','D'); LB(55.3,29.3,'kitchen','D'); LB(58.5,29.4,'living','D')
DR(55.85,YN2,0.9,'entrance'); DR(56.55,26.95,0.8)
# south band
def sb(name,x0,x1,bside,kind='2.5',bw=3.5,kw=2.6):
    yb=21.45
    if bside=='E':
        xb=x1-bw; xbath=xb+1.4; sgn=1; xo=x1
    else:
        xb=x0+bw; xbath=xb-1.4; sgn=-1; xo=x0
    if kind=='2.5':
        W([S(xb),(xb,yc(xb))])
        W([(xb,yb),(xo,yb)])
        LB((xb+xo)/2,20.0,'bedroom',name)
        DR((xb+xbath)/2,yb,0.8)
        DR(xb,22.9,0.9)
        xk=xb-sgn*kw
        Z([(xk,yc(xk)),(xk,21.3),(xb,21.3)])
        LB((xk+xb)/2,22.5,'kitchen',name)
        LB((x0+xb)/2 if bside=='E' else (xb+x1)/2,19.9,'living',name)
    else:
        W([(xo,yb),(xb,yb),(xb,yc(xb))])
        DR((xb+xbath)/2,yb,0.9)
        xk=xb-sgn*kw
        Z([(xk,yc(xk)),(xk,yb),(xb,yb)])
        LB((xk+xb)/2,22.5,'kitchen',name)
        LB((x0+x1)/2,19.6,'living',name)
    W([(xbath,yb),(xbath,yc(xbath))])
    hx=(xb+xbath)/2
    LB(hx,22.6,'corridor',name); DR(hx,yc(hx),1.0,'entrance')
    LB((xbath+xo)/2,22.6,'bathroom',name); DR(xbath,22.6,0.8)
SP=[17.54,26.85,35.2,44.1,51.5]
for x in SP[1:]: W([S(x),(x,yc(x))],D)
sb('SB1',SP[0],SP[1],'E'); sb('SB2',SP[1],SP[2],'W'); sb('SB3',SP[2],SP[3],'E'); sb('SB4',SP[3],SP[4],'W',kind='1.5')
# SB5
xb=57.2; xbt=58.75
W([S(xb),(xb,YC)])
W([(xb,21.45),Ef(21.45)]); W([(xbt,21.45),(xbt,YN2)]); W([(xbt,23.62),Ef(23.62)])
Z([(54.6,YC),(54.6,21.3),(xb,21.3)])
LB(58.0,23.0,'corridor','SB5'); LB(59.6,22.5,'bathroom','SB5'); LB(59.6,24.8,'storeroom','SB5'); LB(58.9,19.8,'bedroom','SB5')
LB(55.9,22.5,'kitchen','SB5'); LB(54.5,20.3,'living','SB5')
DR(xb,24.6,1.0,'entrance'); DR(xb,22.4,0.9); DR(58.0,21.45,0.8); DR(xbt,22.5,0.8); DR(xbt,24.8,0.8)
lay={'walls':walls,'labels':labels,'doors':doors}
json.dump(lay,open('local_layout.json','w'))
