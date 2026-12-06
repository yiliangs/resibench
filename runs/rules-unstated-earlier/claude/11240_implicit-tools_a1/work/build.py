import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
FAC=0.4
TU=0.3   # unit/stair walls
TP=0.12  # partitions
OL=[fw(p) for p in O]
outline=Polygon(OL)
uBC=18.0
NB=12.6  # north facade centre-ish west part (ends inside band)
NE=10.22
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def D(at,w,kind='room'): doors.append((at,w,kind))
# ---- stair C2 (u 7.85-10.58, v 6.2-12.42)
yl2=4.3
xa=7.85-TU/2+0.01; xb=10.575+TU/2-0.01
W([(xa,-1.0),(xa,NB)],TU)
W([(11.8,0.2),(11.8,yl2)],TU)
W([(xb,yl2),(xb,NB)],TU)
W([(xa,yl2),(11.8,yl2)],TU)
L((9.2,5.4),'corridor')
# ---- stair C1 (u 25.44-28.19, v 3.89-10.11)
yl1=2.15
xc=25.44-TU/2+0.01; xd=28.19+TU/2-0.01
W([(24.3,-2.2),(24.3,yl1)],TU)
W([(xc,yl1),(xc,NE)],TU)
W([(xd,-3.3),(xd,NE)],TU)
W([(24.3,yl1),(xd,yl1)],TU)
L((26.8,3.0),'corridor')
# ---- B/C
W([(uBC,-2.2),(uBC,NB)],TU)
# ---- Unit A (u .. xa), 4.5
u=2
yb=8.7
W([(0.2,yb),(xa,yb)],TP)
W([(3.7,yb),(3.7,NB)],TP)
L((2.0,10.6),'bedroom',u); L((5.6,10.6),'bedroom',u)
L((9.2,1.5),'bedroom',u)
D((xa,3.4),0.8); D((2.95,yb),0.8); D((5.6,yb),0.8)
# hall: u 2.4..7.6 v 7.4..8.7 + u 6.0..7.6 v 2.6..7.4
W([(0.2,5.8),(6.0,5.8)],TP)
W([(2.4,5.8),(2.4,yb)],TP)
W([(2.4,7.4),(6.0,7.4)],TP)
W([(6.0,2.6),(6.0,7.4)],TP)
W([(6.0,2.6),(xa,2.6)],TP)
W([(4.4,5.8),(4.4,7.4)],TP)
L((6.8,5.0),'corridor',u)
L((1.3,7.2),'bathroom',u); D((2.4,8.05),0.8)
L((3.4,6.6),'bathroom',u); D((3.4,7.4),0.7)
L((5.2,6.6),'storeroom',u); D((5.2,7.4),0.7)
D((6.0,3.12),0.85)
D((xa,5.35),1.0,'entrance')
W([(3.4,5.8),(3.4,3.6),(6.0,3.6)],0)
L((4.7,4.7),'kitchen',u); L((2.5,2.0),'living',u)
# ---- Unit B (u xb..uBC) 3.5
u=1
W([(xb,yb),(uBC,yb)],TP)
W([(14.3,yb),(14.3,NB)],TP)
L((12.9,10.6),'bedroom',u); L((16.1,10.6),'bedroom',u)
# hall vertical u xb..12.3 v 4.3..8.7, horizontal 12.3..15.1 v 7.4..8.7
W([(12.9,4.3),(12.9,7.4),(15.3,7.4),(15.3,yb)],TP)
W([(11.8,4.3),(12.9,4.3)],TP)
W([(12.9,5.3),(15.3,5.3),(15.3,7.4)],TP)
L((11.8,6.5),'corridor',u)
L((14.0,6.5),'bathroom',u); D((14.0,7.4),0.8)
W([(15.3,5.6),(uBC,5.6)],0)
L((16.5,7.0),'kitchen',u); D((15.3,8.05),0.9)
L((14.5,2.5),'living',u); D((12.38,4.3),0.8)
D((11.9,yb),0.8); D((14.8,yb),0.8)
D((xb,5.35),1.0,'entrance')
# ---- Unit C (uBC..xc) 3.5
u=0
yc=6.4
W([(uBC,yc),(xc,yc)],TP)
W([(21.7,yc),(21.7,NE)],TP)
L((19.9,8.3),'bedroom',u); L((23.5,8.3),'bedroom',u)
# hall u 23.6..xc v 1.6..6.4 ; horiz 20.5..23.6 v 5.1..6.4
W([(23.1,yl1),(24.3,yl1)],TP)
W([(23.1,yl1),(23.1,5.1),(20.5,5.1),(20.5,yc)],TP)
W([(20.5,3.3),(23.1,3.3)],TP)
W([(20.5,3.3),(20.5,5.1)],TP)
L((24.3,4.0),'corridor',u)
L((22.0,4.2),'bathroom',u); D((22.0,5.1),0.8)
W([(uBC,3.3),(20.5,3.3)],0)
L((19.3,4.8),'kitchen',u); 
L((21.0,0.5),'living',u); D((23.7,yl1),0.8)
D((21.1,yc),0.8); D((23.0,yc),0.8)
D((xc,3.0),1.0,'entrance')
# ---- Unit D (xd..35.96) 4.5 + S1
u=3
yd=6.3
W([(xd,yd),(35.85,yd)],TP)
W([(31.7,yd),(31.7,NE)],TP)
L((30.0,8.2),'bedroom',u); L((33.8,8.2),'bedroom',u)
L((26.5,-0.5),'bedroom',u); D((xd,0.9),0.8)
# hall u 28.44..30.0 v 0.3..6.3 ; horiz 30..32.6 v 5.0..6.3
W([(xd,0.3),(30.0,0.3),(30.0,5.0)],TP)
W([(30.0,3.0),(32.8,3.0),(32.8,yd)],TP)
W([(30.0,5.0),(32.8,5.0)],TP)
W([(32.8,3.0),(35.85,3.0)],0)
L((29.2,2.0),'corridor',u)
L((31.4,4.0),'bathroom',u); D((31.4,5.0),0.8)
L((34.2,4.6),'kitchen',u); D((32.8,5.65),0.9)
L((33.0,0.5),'living',u); D((30.0,1.5),0.9)
D((30.6,yd),0.8); D((32.25,yd),0.8)
D((xd,3.0),1.0,'entrance')
