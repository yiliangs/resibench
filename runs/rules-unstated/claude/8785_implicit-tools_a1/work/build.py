import json,math
from geo import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
F=0.3; D=0.25; P=0.12
W=[]; Lb=[]; Dr=[]
def w(pts,t=P): W.append((pts,t))
def lab(p,t,u=None): Lb.append((p,t,u))
def door(p,wd=0.85,k='room'): Dr.append((p,wd,k))
TOP=15.55; BOT=0.1
# demising/core walls
D1=9.93; D2=13.21; D3=21.45; D4=29.44; D5=32.69
w([(D1,BOT),(D1,TOP)],D); w([(D2,BOT),(D2,TOP)],D); w([(D3,BOT),(D3,TOP)],D)
w([(D4,BOT),(D4,TOP)],D); w([(D5,BOT),(D5,TOP)],D)
w([(D4,1.915),(D5,1.915)],D)
# public
lab((11.6,12.5),'corridor'); lab((31.0,12.5),'corridor')
# ---- unit 0 West
u=0
LX=4.4; LY=4.6
LX2=5.0; LY=4.9
w([(0.0,LY),(LX2,LY),(LX2,BOT)],D)        # loggia
lab((2.2,2.3),'balcony',u); door((7.0-LX2/2-2,LY),0.9)
KX0=-0.97
w([(KX0,7.8),(LX,7.8)],0)                 # living/kitchen open
w([(0.0,10.4),(LX,10.4)],P)               # kitchen/bed1
w([(LX,6.2),(LX,TOP)],P)                  # spine west wall
w([(LX,6.2),(D1,6.2)],P)                  # living north wall
w([(5.8,6.2),(5.8,9.8)],P)
w([(5.8,9.8),(D1,9.8)],P); w([(LX,9.8),(5.8,9.8)],0)
w([(LX,11.6),(D1,11.6)],P)
w([(5.8,8.0),(7.5,8.0)],P); w([(7.5,6.2),(7.5,9.8)],P)
lab((7,3),'living',u); lab((1.5,9),'kitchen',u)
lab((6.6,7.1),'storeroom',u); lab((6.6,8.9),'bathroom',u); lab((8.6,8),'bathroom',u)
lab((5.1,8),'corridor',u); lab((7,10.7),'corridor',u)
lab((2.2,13),'bedroom',u); lab((7,13.5),'bedroom',u)
door((D1,10.7),1.0,'entrance'); door((5.1,6.2),0.9); door((LX,9.1),0.85)
door((5.8,7.1),0.8); door((5.8,8.9),0.8); door((8.6,9.8),0.8); door((LX,11.0),0.85); door((6.0,11.6),0.85)
# ---- unit 1 M1
u=1
a,b=D2,D3
w([(16.2,5.8),(17.6,5.8)],P); w([(a,5.8),(16.2,5.8)],P); w([(17.6,5.8),(b,5.8)],0)
w([(16.2,5.8),(16.2,9.4)],P); w([(17.6,5.8),(17.6,9.4)],P)
w([(a,9.4),(16.2,9.4)],P); w([(16.2,9.4),(17.6,9.4)],0); w([(17.6,9.4),(b,9.4)],P); w([(a,11.2),(b,11.2)],P)
w([(19.6,9.4),(19.6,11.2)],P); w([(17.3,11.2),(17.3,TOP)],P)
lab((17,3),'living',u); lab((19.4,7.6),'kitchen',u); lab((14.7,7.6),'bathroom',u)
lab((16.9,7.6),'corridor',u); lab((16,10.3),'corridor',u); lab((20.4,10.3),'storeroom',u)
lab((15.2,13.3),'bedroom',u); lab((19.2,13.3),'bedroom',u)
door((a,10.3),1.0,'entrance'); door((16.9,5.8),0.9); door((16.2,8.6),0.8); door((17.6,8.6),0.9)
door((19.6,10.3),0.8); door((16.2,11.2),0.85); door((18.3,11.2),0.85)
# ---- unit 2 M2
u=2
a,b=D3,D4
SY=5.6
w([(a,SY),(25.6,SY)],P); w([(25.6,SY),(b,SY)],0)
w([(24.6,0),(24.6,SY)],P)
w([(23.6,SY),(23.6,9.4)],P); w([(25.6,SY),(25.6,9.4)],P)
w([(a,9.4),(23.6,9.4)],P); w([(23.6,9.4),(25.6,9.4)],0); w([(25.6,9.4),(b,9.4)],P); w([(a,11.2),(b,11.2)],P)
w([(23.0,9.4),(23.0,11.2)],P); w([(25.4,11.2),(25.4,TOP)],P)
lab((23,3),'bedroom',u); lab((27,3),'living',u); lab((27.4,7.5),'kitchen',u)
lab((22.5,7.5),'bathroom',u); lab((24.6,7.5),'corridor',u); lab((26.5,10.3),'corridor',u)
lab((22.2,10.3),'bathroom',u); lab((23.4,13.3),'bedroom',u); lab((27.4,13.3),'bedroom',u)
lab((31,1.0),'balcony',u)
door((b,10.3),1.0,'entrance'); door((24.1,SY),0.8); door((25.1,SY),0.8)
door((23.6,7.5),0.8); door((25.6,8.4),0.9); door((23.0,10.3),0.7); door((23.9,11.2),0.85); door((27.0,11.2),0.85)
door((b,1.05),0.9)
# ---- unit 3 East
u=3
a=D5; E=42.6
LX=38.5; LY=4.4
w([(37.0,BOT),(37.0,LY),(E,LY)],D)
w([(a,6.0),(LX,6.0)],P); w([(LX,LY),(LX,6.0)],0)
w([(LX,6.0),(LX,11.4)],P); w([(LX,7.6),(E,7.6)],P)
w([(37.0,6.0),(37.0,9.6)],P); w([(35.0,6.0),(35.0,9.6)],P); w([(35.0,7.7),(37.0,7.7)],P)
w([(a,9.6),(37.0,9.6)],P); w([(37.0,9.6),(LX,9.6)],0); w([(a,11.4),(E,11.4)],P); w([(37.5,11.4),(37.5,TOP)],P)
lab((39.7,2.3),'balcony',u); lab((35.5,3),'living',u); lab((40.4,6),'kitchen',u)
lab((40.4,9.5),'bedroom',u); lab((33.8,7.8),'bathroom',u); lab((36,8.6),'bathroom',u)
lab((36,6.8),'storeroom',u); lab((37.7,7.8),'corridor',u); lab((35,10.5),'corridor',u)
lab((35,13.4),'bedroom',u); lab((40,13.4),'bedroom',u)
door((a,10.5),1.0,'entrance'); door((37.75,6.0),0.9); door((40.0,LY),0.9)
door((LX,8.6),0.85); door((37.0,6.85),0.8); door((37.0,8.65),0.8); door((33.8,9.6),0.8)
door((35,11.4),0.85); door((38.0,11.4),0.85)
out={"facade":F,
 "walls":[{"path":[list(tg(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":list(tg(p)),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in Lb],
 "doors":[{"at":list(tg(p)),"width":wd,"kind":k} for p,wd,k in Dr]}
json.dump(out,open('layout.json','w'))
