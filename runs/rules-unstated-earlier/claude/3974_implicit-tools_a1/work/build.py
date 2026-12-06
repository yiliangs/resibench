import json
from geo import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
F=0.3
W=[]  # local walls: (path, t)
def w(t,*pts): W.append(([list(p) for p in pts],t))
# --- public / cores
w(0.24,(9.6,9.77),(14.7,9.77))          # staircase south
w(0.24,(14.39,9.78),(14.39,12.54))       # staircase east
w(0.24,(6.45,12.55),(14.5,12.55))        # corridor+staircase north
w(0.3,(6.45,11.25),(6.45,12.54))         # corridor west (to unit1)
w(0.24,(5.6,7.3),(9.6,7.3))              # lobby south
w(0.24,(9.6,7.3),(9.6,9.78))             # lobby east / unit0 entrance wall
# shafts rings
w(0.1,(12.46,-0.43),(12.68,-0.43),(12.68,1.24),(12.46,1.24),(12.46,-0.43))
w(0.1,(8.17,20.09),(8.47,20.09),(8.47,20.85),(8.17,20.85),(8.17,20.09))
# --- unit 0
w(0.12,(9.6,-0.58),(9.6,7.3))
w(0.12,(6.45,3.6),(9.6,3.6))
w(0.12,(11.0,2.6),(11.0,8.3))
w(0.12,(9.6,2.6),(12.57,2.6))
w(0.32,(12.57,1.24),(12.57,2.6))
w(0,(12.57,2.6),(12.57,4.0),(13.8,4.0))
w(0.12,(13.8,4.0),(18.14,4.0))
w(0.12,(13.8,4.0),(13.8,9.78))
w(0.12,(13.8,6.8),(18.14,6.8))
w(0.12,(11.0,6.6),(13.8,6.6))
w(0.12,(11.0,8.3),(13.8,8.3))
w(0.1,(12.9,6.6),(12.9,8.3))
# --- unit 1
w(0.2,(6.4,12.54),(6.4,15.4))
w(0.12,(8.0,12.54),(8.0,15.4))
w(0.12,(9.6,12.54),(9.6,16.8))
w(0.12,(2.79,15.4),(8.0,15.4))
w(0.12,(2.79,16.8),(11.4,16.8))
w(0.1,(4.0,15.4),(4.0,16.8))
w(0.12,(6.3,16.8),(6.3,20.89))
w(0.32,(8.32,16.8),(8.32,20.09))
w(0.12,(11.4,16.8),(11.4,20.89))
w(0,(9.6,15.2),(12.2,15.2),(12.2,12.54))
L=[]
def lab(p,t,u=None): L.append((p,t,u))
lab((8,8.5),'corridor'); 
lab((8,3),'bedroom',0); lab((8,5.5),'bedroom',0); lab((10.3,6),'corridor',0)
lab((11,1),'bathroom',0); lab((12,5.5),'kitchen',0); lab((15.5,2),'living',0)
lab((16,5.4),'bedroom',0); lab((16,8.2),'bedroom',0); lab((11.9,7.4),'bathroom',0); lab((13.35,7.4),'storeroom',0)
lab((4,13.5),'bedroom',1); lab((7.2,14),'bathroom',1); lab((8.8,14),'corridor',1)
lab((3.45,16.1),'storeroom',1); lab((4.6,18.5),'bedroom',1); lab((7.2,18.5),'bathroom',1)
lab((9.9,18.5),'bedroom',1); lab((12.5,16),'living',1); lab((10.9,13.8),'kitchen',1)
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
door((9.6,8.6),1.0,'entrance'); door((8.8,12.54),0.9,'entrance')
door((9.6,3.1),0.8); door((9.6,5.0),0.8); door((10.3,2.6),0.8); door((11.0,5.0),0.9)
door((11.9,8.3),0.8); door((13.35,8.3),0.7); door((13.8,9.0),0.8); door((16.0,4.0),0.8)
door((8.0,14.0),0.8); door((5.0,15.4),0.8); door((4.0,16.1),0.7); door((5.2,16.8),0.8)
door((7.2,16.8),0.8); door((9.0,16.8),0.8); door((9.6,16.1),0.9)
out={"facade":F,"walls":[{"path":[list(toG(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":list(toG(p)),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":list(toG(p)),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
