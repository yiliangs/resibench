import sys, json, math; sys.path.insert(0,'/home/agent/work/s')
from inp import D
TH=math.radians(24.45); C,S=math.cos(TH),math.sin(TH)
def toL(p): x,y=p; return (x*C+y*S, -x*S+y*C)
def toG(p): x,y=p; return (round(x*C-y*S,2), round(x*S+y*C,2))
F=0.35
AX=37.8
yW=float(sys.argv[1]) if len(sys.argv)>1 else 6.5
yST=float(sys.argv[2]) if len(sys.argv)>2 else 0.0
walls=[];labels=[];doors=[]
def W(path,t): walls.append({"path":[list(p) for p in path],"thickness":t})
def Lb(p,typ,u=None):
    d={"at":list(p),"type":typ}
    if u is not None: d["unit"]=u
    labels.append(d)
def Dr(p,w,k="room"): doors.append({"at":list(p),"width":w,"kind":k})
DM=0.25; P=0.12
# shared
W([(14.45,yST),(14.45,10.45),(23.35,10.45),(23.35,yST)],DM)
W([(14.45,yST),(23.35,yST)],DM)
W([(18.3,3.15),(18.3,yST)],0.15); W([(19.5,3.15),(19.5,yST)],0.15)
W([(18.9,10.45),(18.9,14.5)],DM)
W([(18.9,yST),(18.9,-5.65)],DM)
# core gap fillers
W([(18.82,6.65),(18.82,8.75)],0.38)
W([(20.4,7.0),(20.4,8.75)],0.6)
Lb((18.0,9.5),"corridor")
def half(m,uN,uS):
    X=(lambda x: AX-x) if m else (lambda x:x)
    def w(path,t): W([(X(x),y) for x,y in path],t)
    def lb(p,typ,u): Lb((round(X(p[0]),2),p[1]),typ,u)
    def dr(p,wd,k="room"): Dr((round(X(p[0]),2),p[1]),wd,k)
    w([(9.75,yW),(14.45,yW)],DM)
    # NW
    w([(12.4,yW),(12.4,12.0)],P)
    w([(14.45,10.45),(14.45,14.5)],P)
    w([(9.75,8.9),(12.4,8.9)],P)
    w([(12.4,7.8),(14.45,7.8)],P)
    w([(12.4,12.0),(14.45,12.0)],0)
    w([(11.0,12.0),(11.0,14.5)],0)
    w([(11.0,12.0),(12.4,12.0)],0)
    lb((8.4,11.5),"living",uN); lb((12.7,13.2),"kitchen",uN); lb((13.4,10.0),"corridor",uN)
    lb((13.4,(yW+7.8)/2),"storeroom",uN); lb((11.1,(yW+8.9)/2),"bathroom",uN); lb((16.7,12.4),"bedroom",uN)
    dr((14.45,9.5),1.0,"entrance"); dr((14.45,11.3),0.8); dr((12.4,10.5),0.9); dr((12.4,8.35),0.8); dr((13.4,7.8),0.8)
    # SW
    yB=2.8
    w([(9.75,yB),(14.45,yB)],P)
    w([(14.45,yST),(14.45,-0.6),(12.2,-0.6),(12.2,-2.66)],0)
    w([(12.2,yB),(12.2,0.3)],P)
    w([(9.75,0.3),(12.2,0.3)],P)
    w([(12.2,0.3),(12.2,-0.6)],0)
    lb((12.1,(yB+yW)/2),"bedroom",uS); lb((11.0,1.5),"bathroom",uS); lb((13.3,1.2),"corridor",uS)
    lb((11.0,-1.2),"kitchen",uS); lb((16.5,-3.0),"living",uS)
    dr((14.45,1.6),1.0,"entrance"); dr((13.3,yB),0.8); dr((12.2,1.5),0.8)
half(False,0,3); half(True,1,2)
json.dump({"F":F,"walls":walls,"labels":labels,"doors":doors},open('/home/agent/work/s/local.json','w'))
out={"facade":F,"walls":[{"path":[list(toG(p)) for p in w["path"]],"thickness":w["thickness"]} for w in walls],
 "labels":[dict(l,at=list(toG(l["at"]))) for l in labels],
 "doors":[dict(d,at=list(toG(d["at"]))) for d in doors]}
open('/home/agent/work/layout.json','w').write(json.dumps(out))
