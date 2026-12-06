import json
from inp import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
F=0.3
M=18.71  # mirror axis sum
walls=[]; labels=[]; doors=[]
def W(path,t,mirror=True):
    walls.append((path,t))
    if mirror: walls.append(([(M-u,v) for u,v in path],t))
def L(at,typ,unit=None):
    if unit is None: labels.append((at,typ,None)); return
    labels.append((at,typ,0)); labels.append(((M-at[0],at[1]),typ,1))
def D(at,w,kind,mirror=True):
    doors.append((at,w,kind))
    if mirror: doors.append(((M-at[0],at[1]),w,kind))
# shared
W([(9.35,-3.1),(9.35,5.84)],0.25,False)
W([(9.35,13.5),(9.35,17.45)],0.25,False)
W([(6.37,5.84),(12.34,5.84)],0.25,False)
W([(7.65,11.6),(7.65,13.5)],0.2)
W([(7.65,13.5),(11.06,13.5)],0.25,False)
# loggia walls
W([(0.15,11.4),(0.15,17.45)],0.3)
W([(3.3,0.15),(15.45,0.15)],0.3,False)
# unit 0 (mirrored)
W([(6.37,5.3),(6.37,11.735),(7.65,11.735)],0.25)
W([(6.37,0.15),(6.37,5.3)],0)
W([(0.15,5.3),(6.37,5.3)],0.15)
W([(4.9,5.3),(4.9,11.725)],0.15)
W([(0.15,8.575),(4.9,8.575)],0.15)
W([(0.15,11.725),(4.9,11.725)],0.15)
W([(2.9,11.725),(2.9,13.5)],0.15)
W([(0.15,13.5),(7.65,13.5)],0.15)
W([(4.4,13.5),(4.4,17.45)],0.15)
W([(6.25,13.5),(6.25,17.45)],0.15)
L((3,2.7),'living',1); L((7.9,2.8),'kitchen',1)
L((2.5,7),'bedroom',1); L((2.5,10.1),'bedroom',1)
L((1.5,12.6),'bathroom',1); L((5.6,8.5),'corridor',1)
L((2.3,15.4),'bedroom',1); L((5.3,15.4),'bathroom',1); L((7.8,15.4),'bedroom',1)
L((-1.4,14.4),'balcony',1); L((6.4,-1.5),'balcony',1)
L((9.35,12.5),'corridor')
D((7.65,12.6),1.0,'entrance')
D((5.6,5.3),0.9,'room'); D((4.9,7.6),0.8,'room'); D((4.9,10.6),0.8,'room')
D((2.9,12.6),0.8,'room'); D((3.6,13.5),0.8,'room'); D((5.3,13.5),0.8,'room'); D((6.95,13.5),0.8,'room')
D((0.15,15.6),0.9,'room'); D((5.0,0.15),1.0,'room'); D((7.8,0.15),0.9,'room')
out={"facade":F,
 "walls":[{"path":[list(tog(p)) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict({"at":list(tog(a)),"type":ty},**({"unit":u} if u is not None else {})) for a,ty,u in labels],
 "doors":[{"at":list(tog(a)),"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
