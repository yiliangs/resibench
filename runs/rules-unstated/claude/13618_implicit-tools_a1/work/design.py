from engine import *
SF=0.15; BF=-1.08; RF=1.3; NF=11.44
DT=0.25; IT=0.12
walls=[]; labels=[]; doors=[]
def W(path,t=IT): walls.append(([tuple(p) for p in path],t))
def L(x,y,typ,unit=None):
    d={'at':[x,y],'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def D(x,y,w=0.8,kind='room'): doors.append({'at':[x,y],'width':w,'kind':kind})
import os
b01=float(os.environ.get('B01',15.0)); b23=float(os.environ.get('B23',31.9))
# --- stair A
W([(5.785,RF),(5.785,4.335),(8.455,4.335),(8.455,RF)],DT)
L(6.5,3.3,'corridor')
# B
uBw,uBe=22.345,25.005; vL=5.7
W([(uBw,RF),(uBw,NF)],DT)
W([(uBe,RF),(uBe,7.4)],DT)
W([(uBw,vL),(uBe,vL)],DT)
L(23.7,4.8,'corridor')
D(uBw,4.8,1.0,'entrance'); D(uBe,4.8,1.0,'entrance')
# C
uCw,uCe=38.905,41.565
W([(uCw,RF),(uCw,7.4)],DT)
W([(uCe,RF),(uCe,NF)],DT)
W([(uCw,vL),(uCe,vL)],DT)
L(40.2,4.8,'corridor')
D(uCw,4.8,1.0,'entrance'); D(uCe,4.8,1.0,'entrance')
W([(b01,BF),(b01,NF)],DT)
W([(b23,BF),(b23,NF)],DT)


def TB(unit,ui,d,xo,mode='bed',north_ext=False,xh=3.2,xb=5.6,xk=4.5,x1=1.0,vb=7.4,xl=None):
    X=lambda x: round(ui+d*x,3)
    xd=min(xo,6.5)
    xl=xl or xh
    W([(X(0),4.0),(X(max(xl,xh)),4.0)])
    if xl!=xh:
        W([(X(xl),SF),(X(xl),4.0)])
        SFh=4.0
    else: SFh=SF
    if mode=='bed':
        W([(X(xh),SF),(X(xh),NF)])
        W([(X(xh),5.2),(X(xb),5.2),(X(xb),vb)])
        W([(X(xb),5.2),(X(xo),5.2)],0)
        W([(X(0),vb),(X(xb),vb)])
        W([(X(xb),vb),(X(xo),vb)],0)
        L(X(xh/2),2.0,'bedroom',unit); L(X(1.6),9.4,'bedroom',unit)
        L(X((xh+xo)/2),9.4,'kitchen',unit)
        L(X((xh+xb)/2),6.3,'bathroom',unit)
        L(X((xb+xd)/2),6.3,'dining',unit)
        D(X(1.6),4.0); D(X(1.6),vb); D(X(xh),4.6,0.9); D(X(xh),6.3)
    elif north_ext:
        # bath behind landing, loggia inner south, two bedrooms north
        W([(X(xh),SFh),(X(xh),vb)])
        W([(X(-2.66),7.9),(X(0),7.9),(X(0),vb),(X(xk),vb)])
        W([(X(xk),vb),(X(xo),vb)],0)
        W([(X(xh),5.2),(X(xo),5.2)],0)
        W([(X(xk),vb),(X(xk),NF)])
        W([(X(x1),vb),(X(x1),NF)])
        L(X(-1.3),9.6,'bedroom',unit); L(X((x1+xk)/2),9.4,'bedroom',unit)
        L(X(-1.3),6.8,'bathroom',unit)
        L(X((xk+xd)/2),9.4,'kitchen',unit)
        L(X((xh+xd)/2),6.3,'dining',unit)
        D(X(0),6.8); D(X(0.65),vb); D(X(xh-0.6),vb)
        D(X(xl),2.0,0.9); D(X(xh),4.6,0.9)
    else:
        # loggia inner south, bedroom north-inner, bath middle
        W([(X(xh),SFh),(X(xh),vb)])
        W([(X(xh),5.2),(X(xb),5.2),(X(xb),vb)])
        W([(X(xb),5.2),(X(xo),5.2)],0)
        W([(X(0),vb),(X(xb),vb)])
        W([(X(xb),vb),(X(xo),vb)],0)
        W([(X(xk),vb),(X(xk),NF)])
        L(X(xk/2),9.4,'bedroom',unit)
        L(X((xk+xd)/2),9.4,'kitchen',unit)
        L(X((xh+xb)/2),6.3,'bathroom',unit)
        L(X((xb+xd)/2),6.3,'dining',unit)
        D(X(1.6),vb); D(X(xh),6.3); D(X(xl),2.0,0.9); D(X(xh),4.6,0.9)
    if mode!='bed': L(X(xl/2),2.0,'balcony',unit)
    L(X(xh/2),5.6,'corridor',unit)
    L(X((xh+xo)/2),2.5,'living',unit)

def U1(unit,ui,d,xo):
    X=lambda x: round(ui+d*x,3)
    W([(X(0),4.0),(X(3.2),4.0)]); W([(X(3.2),SF),(X(3.2),5.2)])
    W([(X(3.2),5.2),(X(6.2),5.2)]); W([(X(6.2),5.2),(X(6.2),3.9),(X(xo),3.9)],0)
    W([(X(4.0),5.2),(X(4.0),7.4)]); W([(X(6.2),5.2),(X(6.2),7.4)])
    W([(X(0),7.4),(X(xo),7.4)]); W([(X(3.0),7.4),(X(3.0),NF)])
    L(X(1.6),2.0,'balcony',unit); L(X(1.6),5.6,'corridor',unit); L(X(5.1),6.3,'bathroom',unit)
    L(X((6.2+xo)/2),6.3,'kitchen',unit); L(X(1.5),9.4,'bedroom',unit); L(X(5.5),9.4,'bedroom',unit); L(X(5.5),2.5,'living',unit)
    D(X(3.2),2.0,0.9); D(X(3.2),4.6,0.9); D(X(4.0),6.3); D(X(1.5),7.4); D(X(3.5),7.4)
U1(1,uBw,-1,uBw-b01)
TB(2,uBe,+1,b23-uBe,mode='loggia',north_ext=True,xk=4.4,xh=2.8,xl=3.8,x1=1.2)
TB(3,uCw,-1,uCw-b23,mode='loggia',north_ext=True,xk=4.4,xh=2.8,xl=3.8,x1=1.2)
TB(4,uCe,+1,6.85,mode="loggia",xh=2.8,xb=5.0,xk=3.6,xl=2.4)

# ---- U0
W([(-0.36,4.335),(5.785,4.335)])
W([(3.9,SF),(3.9,4.335)])
W([(2.8,4.335),(2.8,6.6)])
W([(0.88,6.6),(10.0,6.6)])
W([(10.0,6.6),(b01,6.6)],0)
W([(8.455,4.335),(8.455,6.6)])
for u in (3.9,7.0,10.0): W([(u,6.6),(u,NF)])
W([(8.455,3.3),(12.0,3.3),(12.0,SF)])
for x,y,t in [(1.8,2.2,'bedroom'),(4.8,2.5,'bathroom'),(1.9,5.6,'bathroom'),(5.5,5.5,'corridor'),(2.3,9.0,'bedroom'),
  (5.45,9.0,'bedroom'),(8.5,9.0,'bedroom'),(12.5,9.0,'kitchen'),(13.4,2.0,'living'),(10.1,1.5,'balcony')]:
    L(x,y,t,0)
D(6.56,4.335,1.0,'entrance')
for x,y in [(3.35,4.335),(4.85,4.335),(2.8,5.5),(3.35,6.6),(5.45,6.6),(7.7,6.6)]: D(x,y)
D(8.455,5.5,0.9); D(12.0,1.8,0.9)
