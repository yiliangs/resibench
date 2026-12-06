import sys, json; sys.path.insert(0,'/home/agent/work')
from frame import *
FAC=0.4
walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append({"path":[toG(p) for p in pts],"thickness":t})
def Lb(p,typ,unit=None):
    l={"at":toG(p),"type":typ}
    if unit is not None: l["unit"]=unit
    labels.append(l)
def D(p,w,kind="room"): doors.append({"at":toG(p),"width":w,"kind":kind})

# unit frame: u = u0 + s*x
def mk(u0,s):
    return lambda x,y:(u0+s*x,y)

# stair / party walls (u,v)
W([(9.15,2.0),(9.15,11.75)],0.45)    # left end | stair A
W([(11.93,2.0),(11.93,11.75)],0.25)  # stair A | M1L
W([(21.045,0.2),(21.045,12.95)],0.3) # party M1
W([(30.1,2.0),(30.1,11.75)],0.25)    # M1R | stair B
W([(32.78,2.0),(32.78,11.75)],0.25)  # stair B | M2L
W([(41.84,0.2),(41.84,12.95)],0.3)   # party M2
W([(50.96,2.0),(50.96,11.75)],0.25)  # M2R | stair C
W([(53.72,2.0),(53.72,11.75)],0.4)   # stair C | right end

P=json.load(open('/home/agent/work/params.json')) if False else {}
YB=3.7; YC=5.1; YL=7.8; XL=4.9; XB=4.45
def mid(u0,s,Wd,unit):
    f=mk(u0,s)
    w=lambda pts,t: W([f(*p) for p in pts],t)
    w([(0,YB),(Wd,YB)],0.12)
    w([(XB,0.2),(XB,YB)],0.12)
    w([(2.2,YC),(Wd,YC)],0.12)
    w([(2.2,YC),(2.2,YL)],0.12)
    w([(4.65,YC),(4.65,YL)],0.25)
    w([(7.6,YC),(7.6,YL)],0.12)
    w([(0,YL),(2.2,YL)],0.12)
    w([(2.2,YL),(4.65,YL)],0)
    w([(4.65,YL),(Wd,YL)],0.2)
    w([(XL,YL),(XL,12.95)],0.25)
    lb=lambda p,t: Lb(f(*p),t,unit)
    lb((2.2,2.0),"bedroom"); lb((6.8,2.0),"bedroom"); lb((1.1,4.5),"corridor")
    lb((3.4,6.4),"kitchen"); lb((6.1,6.4),"bathroom"); lb(((7.6+Wd)/2,6.4),"storeroom")
    lb((2.6,10.3),"living"); lb(((XL+Wd)/2,10.3),"balcony")
    d=lambda p,wd,k="room": D(f(*p),wd,k)
    d((0,6.3),1.0,"entrance"); d((1.4,YB),0.8); d((5.3,YB),0.8); d((5.6,YC),0.8)
    d(((7.6+Wd)/2,YC),0.7); d((1.1,YL),0.9); d((XL,11.0),0.9)
def end(u0,s,F,unit,XE=4.3,XW=5.6):
    f=mk(u0,s)
    w=lambda pts,t: W([f(*p) for p in pts],t)
    w([(0,YB),(XE,YB)],0.12)
    w([(XE,YB),(F,YB)],0.25)
    w([(XE,0.2),(XE,YB)],0.25)
    w([(2.4,YB),(2.4,6.2)],0.12)
    w([(0,6.2),(2.4,6.2)],0.12)
    w([(4.6,YB),(4.6,YL)],0.12)
    w([(0,YL),(4.6,YL)],0.12)
    w([(4.6,YL),(XW,YL)],0)
    w([(XW,YL),(F,YL)],0.25)
    w([(XW,YL),(XW,12.95)],0.25)
    w([(7.3,6.7),(F,6.7)],0.3)
    lb=lambda p,t: Lb(f(*p),t,unit)
    lb((2.1,2.0),"bedroom"); lb((6.5,2.0),"balcony"); lb((1.2,5.0),"bathroom")
    lb((3.5,5.5),"corridor"); lb((6.0,5.2),"kitchen"); lb((2.8,10.3),"living"); lb((7.2,10.3),"balcony")
    d=lambda p,wd,k="room": D(f(*p),wd,k)
    d((0,7.0),1.0,"entrance"); d((3.4,YB),0.8); d((2.4,5.0),0.8); d((4.6,5.5),0.9)
    d((1.2,YL),0.9); d((XW,11.0),0.9); d((6.5,YB),0.9)
end(9.15,-1,8.9,0,4.8,5.6)
mid(11.93,1,21.045-11.93,1)
mid(30.1,-1,30.1-21.045,2)
mid(32.78,1,41.84-32.78,3)
mid(50.96,-1,50.96-41.84,5)
end(53.72,1,8.95,4,4.8,5.8)
json.dump({"facade":FAC,"walls":walls,"labels":labels,"doors":doors},open('/home/agent/work/layout.json','w'))
