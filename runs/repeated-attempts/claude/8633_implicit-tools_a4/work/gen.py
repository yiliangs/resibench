from geo import *
BAND=OUT.buffer(-0.15,join_style=2)
def ext(p,d):
    x,y=p; L=LineString([(x,y),(x+d[0]*20,y+d[1]*20)])
    inter=L.intersection(BAND.boundary)
    pts=[inter] if inter.geom_type=='Point' else list(getattr(inter,'geoms',[]))
    best=min(pts,key=lambda q:Point(x,y).distance(q))
    return (best.x,best.y)
N=(0,1);S=(0,-1);E=(1,0);Wd=(-1,0)
walls=[];labels=[];doors=[]
def wall(path,t): walls.append((path,t))
def lab(p,t,u=None): labels.append((p,t,u))
def door(p,w,k='room'): doors.append((p,w,k))
def vF(x,y0,y1=None,t=0.1):
    a=ext((x,12.5),S) if y0 is None else (x,y0)
    b=ext((x,18.5),N) if y1 is None else (x,y1)
    wall([a,b],t)
DY=18.96
# ---- cores: (west wall x, east wall x, south wall y, filler (x0,x1,ytop), slot (x0,x1))
CO={'W':(7.58,11.90,15.01,(8.12,9.32,16.82),(9.03,9.32)),
    'M':(25.63,29.99,15.07,(28.24,29.47,16.86),(28.24,28.53)),
    'E':(43.71,48.09,15.044,(46.33,47.57,16.84),(46.33,46.62))}
for k,(xw,xe,ys,fl,sl) in CO.items():
    wall([(xw,ys),(xe,ys)],0.2)
    wall([((fl[0]+fl[1])/2,ys),((fl[0]+fl[1])/2,fl[2])],round(fl[1]-fl[0],2))
    wall([((sl[0]+sl[1])/2,16.7),((sl[0]+sl[1])/2,18.27)],round(sl[1]-sl[0],2))
    lab(((xw+xe)/2,DY),'corridor')
    door((xw,DY),0.9,'entrance'); door((xe,DY),0.9,'entrance')
XW=CO['W'];XM=CO['M'];XE=CO['E']
vF(XW[0],XW[2],None,0.2); vF(XW[1],None,None,0.2)
vF(XM[0],None,None,0.2); vF(XM[1],14.0,None,0.2)
vF(XE[0],None,None,0.2); vF(XE[1],XE[2],None,0.2)
P1=18.77; P2=36.84
vF(P1,None,None,0.25); vF(P2,None,None,0.25)

def unit15(u,xe,xp,LOG=3.75):
    d=1 if xp>xe else -1
    X=lambda a: xe+d*a
    hall=2.12; bath=4.42; yr=16.45
    wall([(X(0),yr),(X(bath),yr)],0.12); wall([(X(bath),yr),(xp,yr)],0)
    vF(X(hall),yr,None,0.1); vF(X(bath),yr,None,0.1)
    xl=xp-d*LOG-d*0.1
    wall([ext((xl,12),S),(xl,13.45),(xp,13.45)],0.15)
    lab((X(1.06),18.0),'corridor',u); lab((X(3.27),18.0),'bathroom',u)
    lab(((X(bath)+xp)/2,18.0),'kitchen',u); lab((X(1.6),14.0),'living',u)
    lab(((xl+xp)/2,12.2),'balcony',u)
    door((X(1.07),yr),0.9); door((X(hall),17.6),0.8); door(((xl+xp)/2,13.45),0.9)
unit15(0,XW[1],P1); unit15(2,XM[0],P1); unit15(4,XE[0],P2)
# ---- U3 (2.5)
u=3; xh=XM[1]
wall([(xh,14.0),(31.55,14.0)],0.1)
vF(31.55,None,None,0.12)
wall([(31.55,16.45),(33.95,16.45)],0.12); wall([(33.95,16.45),(P2,16.45)],0)
vF(33.95,16.45,None,0.1)
wall([ext((33.1,12),S),(33.1,13.45),(P2,13.45)],0.15)
lab((28,12.8),'bedroom',u); lab((30.8,16.5),'corridor',u); lab((32.7,18),'bathroom',u)
lab((35.4,18),'kitchen',u); lab((32.6,14.5),'living',u); lab((35.2,12.2),'balcony',u)
door((30.8,14.0),0.8); door((31.55,15.2),0.9); door((31.55,17.8),0.8); door((35.2,13.45),0.9)
# ---- end units (3.5)
def unit35(u,f,xcore,xcw,ys):
    west=f(1)>f(0); out=Wd if west else E
    wall([ext((f(0),ys),out),(xcore,ys)],0.15)
    vF(f(2.87),ys,None,0.12)
    wall([ext((f(0),18.45),out),(f(2.87),18.45)],0.12)
    wall([(f(4.45),ys),(f(4.45),17.65),(xcore,17.65)],0.1)
    wall([(f(2.87),19.65),(xcore,19.65)],0.1)
    vF(f(4.55),19.65,None,0.1)
    vF(f(5.0),None,ys,0)
    vF(f(8.65),None,ys,0.15)
    lab((f(0.6),16.7),'bedroom',u); lab((f(0.6),20.5),'bedroom',u)
    lab((f(3.6),16.3),'corridor',u); lab((f(6),16.3),'bathroom',u)
    lab((f(3.7),20.4),'storeroom',u); lab((f(6),20.3),'bathroom',u)
    lab((f(1.5),13),'living',u); lab((f(6.8),13),'kitchen',u); lab(((f(8.65)+xcw)/2,13),'balcony',u)
    door((f(3.68),ys),0.9); door((f(2.87),16.6),0.8); door((f(2.87),19.05),0.8)
    door((f(6.0),17.65),0.8); door((f(3.72),19.65),0.7); door((f(6.0),19.65),0.7)
    door((f(8.65),13.0),0.9)
unit35(1,lambda x:x,XW[0],XW[1],XW[2])
unit35(5,lambda x:55.67-x,XE[1],XE[0],XE[2])
