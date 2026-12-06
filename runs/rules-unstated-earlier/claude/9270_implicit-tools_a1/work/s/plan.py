import sys; sys.path.insert(0,'s')
from tool import *
F=0.45
PL=Polygon([rot(p) for p in D['outline']])
MID=PL.buffer(-F/2,join_style=2).exterior
def hit(p,d):
    x,y=p; dx,dy={'W':(-1,0),'E':(1,0),'N':(0,1),'S':(0,-1)}[d]
    ln=LineString([(x,y),(x+dx*30,y+dy*30)])
    I=ln.intersection(MID)
    pts=[I] if I.geom_type=='Point' else list(I.geoms)
    q=min(pts,key=lambda q:Point(x,y).distance(q))
    return (round(q.x,3),round(q.y,3))
TD=0.25; TP=0.12
Y1=3.35; XW=14.545; YL=6.0; XE=21.705; XS1=18.4; XS2=20.0; YS=-1.4; Y3=0.3
walls=[]
def w(path,t): walls.append((path,t))
# demising / corridor
w([hit((XW,8),'N'),(XW,Y1)],TD)
w([hit((9,Y1),'W'),(XW,Y1)],TD)
w([(XW,YL),(XS1,YL)],TD)
w([(XS2,YL),(XE,YL)],TD)
w([hit((XE,8),'N'),(XE,YL)],TD)
w([(XS1,YL),(XS1,YS),(XS2,YS)],TD)
w([(XS2,YL),hit((XS2,0),'S')],TD)
w([(XS2,Y3),hit((22,Y3),'E')],TD)
# core fillers
w([(15.895,7.77),(15.895,10.5)],0.23)
w([(19.58,9.33),(21.58,9.33)],0.22)
labels=[]; doors=[]
def L(p,t,u=None): labels.append((p,t,u))
def Dr(p,wd=0.8,k='room'): doors.append((p,wd,k))
# public
L((18,6.9),'corridor')
# U1
w([hit((10,7.4),'W'),(XW,7.4)],TP)
w([(11.6,Y1),(11.6,7.4)],TP)
w([(11.6,5.6),(XW,5.6)],TP)
L((11,9),'living',1); L((10.3,5.5),'kitchen',1); L((13,4.5),'bathroom',1); L((13,6.5),'corridor',1)
Dr((XW,6.8),1.0,'entrance'); Dr((13.2,7.4),0.9); Dr((13.2,5.6),0.8); Dr((11.6,6.5),0.9)
# U0
w([hit((10,-1.0),'W'),(XS1,-1.0)],TP)   # living/kitchen/bedA top
w([(14.0,-1.0),hit((14.0,-3),'S')],0)
w([(16.3,-1.0),hit((16.3,-3),'S')],TP)
w([(12.4,-1.0),(12.4,Y1)],TP)
w([(12.4,0.6),(XW,0.6),(XW,Y1)],TP)
w([(16.2,0.6),(XS1,0.6)],TP)
w([(16.2,0.6),(16.2,YL)],TP)
w([(16.2,3.0),(XS1,3.0)],TP)
L((11,-3.5),'living',0); L((15.1,-3.5),'kitchen',0); L((18,-3.5),'bedroom',0); L((10.7,1.5),'bedroom',0)
L((13.5,2),'bathroom',0); L((17.3,4.5),'bathroom',0); L((17.3,1.8),'storeroom',0); L((15.4,3),'corridor',0)
Dr((15.4,YL),1.0,'entrance'); Dr((13.4,-1.0),0.9); Dr((17.3,-1.0),0.8); Dr((15.2,-1.0),0.8); Dr((12.4,0.0),0.8); Dr((13.4,0.6),0.8); Dr((16.2,4.5),0.8); Dr((16.2,1.8),0.8)
# U3
w([(XE,YL),(XE,3.0)],TP)
w([(23.4,Y3),(23.4,8.0),(XE,8.0)],TP)
w([(XS2,3.0),(23.4,3.0)],TP)
w([(23.4,4.7),hit((25,4.7),'E')],TP)
w([(24.4,8.0),hit((24.4,9),'N')],0)
w([(23.4,8.0),(24.4,8.0)],0)
L((25.5,7.5),'living',3); L((23,9.3),'kitchen',3); L((22.5,5),'corridor',3); L((20.8,4.5),'storeroom',3)
L((21.7,1),'bathroom',3); L((25.5,3),'bedroom',3)
Dr((XE,6.9),1.0,'entrance'); Dr((XE,4.5),0.8); Dr((22.5,3.0),0.8); Dr((23.4,4.0),0.8); Dr((23.4,6.5),0.9); Dr((22.5,8.0),0.9)
# U2
w([(XS2,-1.6),(22.6,-1.6)],TP)
w([(22.0,Y3),(22.0,-1.6)],TP)
w([(22.6,-1.9),(24.2,-1.9),(24.2,Y3)],TP)
w([(22.6,-1.6),(22.6,-1.9)],TP)
w([(22.6,-1.9),hit((22.6,-3),'S')],0)
L((21,-0.6),'corridor',2); L((21.2,-3.5),'kitchen',2); L((23.1,-0.8),'bathroom',2); L((25.5,-2.5),'living',2)
Dr((XS2,-0.6),0.95,'entrance'); Dr((22.0,-0.8),0.8); Dr((21.0,-1.6),0.9)
build(F,walls,labels,doors)
