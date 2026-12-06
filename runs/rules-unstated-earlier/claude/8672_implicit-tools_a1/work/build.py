import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union, polygonize
from geo import *
FAC=0.3
mid=OL.buffer(-FAC/2,join_style=2)
walls=[];labels=[];doors=[]
def W(pts,t=0.1,clip=False):
    if clip:
        ls=LineString(pts).intersection(mid)
        if ls.geom_type!='LineString':
            ls=max(ls.geoms,key=lambda g:g.length)
        pts=list(ls.coords)
    walls.append((pts,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def D(at,w=0.8,kind='room'): doors.append((at,w,kind))
FAR_S=5; FAR_N=26; FAR_W=-5; FAR_E=62
# ---- cores walls
# W core
W([(7.725,FAR_S),(7.725,FAR_N)],0.25,True)
W([(7.725,14.66),(12.115,14.66)],0.2)
W([(12.115,FAR_S),(12.115,FAR_N)],0.25,True)
W([(9.2,17.8),(9.52,17.8)],0.1)
# M core
W([(25.785,FAR_S),(25.785,FAR_N)],0.25,True)
W([(25.785,14.64),(30.195,14.64)],0.2)
W([(30.195,FAR_S),(30.195,17.675)],0.25,True)
W([(28.41,17.78),(28.71,17.78)],0.1)
# gallery wall
W([(30.195,17.675),(43.855,17.675)],0.25)
# E core
W([(43.855,FAR_S),(43.855,17.675)],0.25,True)
W([(43.855,14.55),(48.295,14.55)],0.2)
W([(48.295,FAR_S),(48.295,FAR_N)],0.25,True)
W([(46.51,17.7),(46.81,17.7)],0.1)
L((10,18.6),'corridor'); L((37,18.4),'corridor')
L((9.9,12.5),'balcony',2); L((28,12.4),'balcony',0); L((46.1,12.4),'balcony',5)
# ---- unit 2 (west wing)
W([(FAR_W,15.2),(7.725,15.2)],0.1,True)
W([(4.0,FAR_S),(4.0,15.2)],0,True)
W([(FAR_W,18.0),(3.0,18.0)],0.1,True)
W([(3.0,15.2),(3.0,20.2),(4.4,20.2)],0.1)
W([(4.4,15.2),(4.4,17.9),(7.725,17.9)],0.1)
W([(4.4,19.28),(4.4,FAR_N)],0.1,True)
W([(4.4,19.28),(7.725,19.28)],0.1)
L((1.0,13.0),'living',2);L((5.8,13.0),'kitchen',2);L((0.8,16.6),'bedroom',2);L((0.8,20.0),'bedroom',2)
L((3.7,17.0),'corridor',2);L((6.0,16.5),'bathroom',2);L((6.0,19.9),'storeroom',2)
D((7.725,18.6),1.0,'entrance');D((3.5,15.2),0.9);D((3.0,16.6));D((3.0,19.4));D((5.5,17.9));D((6.0,19.28),0.7);D((7.725,12.5),0.9)
# ---- unit 1
X=17.9
W([(X,FAR_S),(X,FAR_N)],0.25,True)
W([(12.115,14.9),(13.7,14.9)],0.1)
W([(13.7,14.9),(X,14.9)],0)
W([(13.7,14.9),(13.7,FAR_N)],0.1,True)
W([(13.7,17.0),(X,17.0)],0.1)
W([(16.0,17.0),(16.0,FAR_N)],0.1,True)
L((15,12.5),'living',1);L((15.8,16.0),'kitchen',1);L((12.95,16.5),'corridor',1);L((14.85,18.2),'bathroom',1);L((16.95,18.2),'storeroom',1)
D((12.115,18.6),1.0,'entrance');D((12.95,14.9),0.9);D((13.7,18.2));D((13.7,15.9));D((16.95,17.0),0.7)
# ---- unit 0
W([(X,15.0),(25.785,15.0)],0.1)
W([(22.5,FAR_S),(22.5,15.0)],0,True)
W([(21.6,15.0),(21.6,FAR_N)],0.1,True)
W([(21.6,16.6),(23.9,16.6)],0.1)
W([(23.9,16.6),(23.9,FAR_N)],0.1,True)
L((20,12.5),'living',0);L((24,12.5),'kitchen',0);L((19.8,17),'bedroom',0);L((22.75,18),'bathroom',0);L((24.8,17.5),'corridor',0)
D((25.785,18.5),1.0,'entrance');D((22.0,15.0),0.9);D((21.6,15.8));D((22.75,16.6));D((25.785,12.4),0.9)
# ---- unit 3 / 4
Y=37.04
W([(Y,FAR_S),(Y,17.675)],0.25,True)
W([(30.195,14.4),(34.4,14.4)],0.1); W([(34.4,14.4),(Y,14.4)],0)
W([(32.7,14.4),(32.7,17.675)],0.1); W([(34.4,14.4),(34.4,17.675)],0.1)
L((33.5,12.4),'living',3);L((31.5,16),'bathroom',3);L((33.55,16),'corridor',3);L((35.6,16),'kitchen',3)
D((33.55,17.675),1.0,'entrance');D((33.55,14.4),0.9);D((32.7,16.0));D((34.4,16.0))
W([(Y,14.4),(39.6,14.4)],0); W([(39.6,14.4),(43.855,14.4)],0.1)
W([(39.6,14.4),(39.6,17.675)],0.1); W([(41.3,14.4),(41.3,17.675)],0.1)
L((40.5,12.4),'living',4);L((42.5,16),'bathroom',4);L((40.45,16),'corridor',4);L((38.4,16),'kitchen',4)
D((40.45,17.675),1.0,'entrance');D((40.45,14.4),0.9);D((41.3,16.0));D((39.6,16.0))
# ---- unit 5
W([(51.3,FAR_S),(51.3,14.8)],0,True)
W([(48.295,14.8),(FAR_E,14.8)],0.1,True)
W([(50.0,16.2),(53.8,16.2)],0.1)
W([(50.0,16.2),(50.0,FAR_N)],0.1,True)
W([(50.0,17.9),(53.8,17.9)],0.1)
W([(53.8,14.8),(53.8,FAR_N)],0.1,True)
W([(53.8,20.45),(FAR_E,20.45)],0.3,True)
L((49.8,12.5),'kitchen',5);L((54.5,12.5),'living',5);L((49.2,17.5),'corridor',5);L((51.9,17.0),'bathroom',5)
L((51.9,19.0),'bedroom',5);L((55.5,17.5),'bedroom',5);L((55.5,21.4),'storeroom',5)
D((48.295,18.45),1.0,'entrance');D((52.5,14.8),0.9);D((49.5,14.8),0.8);D((51.9,16.2));D((50.0,19.0));D((53.8,15.5));D((53.8,21.4),0.7);D((48.295,12.4),0.9)

def G(p): return [round(v,2) for v in Ri(p)]
out={"facade":FAC,
 "walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[dict(at=G(a),type=ty,**({"unit":u} if u is not None else {})) for a,ty,u in labels],
 "doors":[{"at":G(a),"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
