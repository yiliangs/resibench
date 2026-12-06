import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('in.json'))
t=math.radians(25.04);c,s=math.cos(t),math.sin(t);O=(3.57,0)
def G(p):
    x,y=p; return [round(O[0]+x*c-y*s,2),round(O[1]+x*s+y*c,2)]
F=0.3
W=[]  # local walls: (path, t)
def w(path,th): W.append((path,th))
# --- separations
w([(3.6,-0.6),(3.6,9.4)],0.3)          # west balcony
w([(33.0,0.0),(33.0,10.0)],0.3)        # east balcony
# stair walls
w([(12.675,2.8),(12.675,8.75)],0.3)
w([(12.675,2.8),(12.35,2.8),(12.35,-0.2)],0.2)   # lower W shaft
w([(12.675,8.75),(12.25,8.75),(12.25,10.0)],0.2) # upper W shaft
w([(15.495,3.0),(15.495,9.6)],0.24)
w([(15.495,3.0),(15.85,3.0),(15.85,0.0)],0.2)    # lower E shaft
# shaft west unit
w([(7.5,9.8),(7.5,8.4),(8.25,8.4),(8.25,9.8)],0.15)
# shaft cluster
w([(17.95,7.245),(21.55,7.245),(21.55,7.63),(21.0,7.63),(21.0,9.9),(20.7,9.9),(20.7,7.63),(17.95,7.63),(17.95,7.245)],0.12)
w([(29.6,9.9),(29.6,8.7),(30.45,8.7),(30.45,9.9)],0.12)
# --- unit 0
UY=4.8
w([(3.6,UY),(6.5,UY)],0)
w([(6.5,UY),(12.675,UY)],0.12)
w([(8.6,-0.5),(8.6,UY)],0.12)
w([(6.5,UY),(6.5,9.8)],0.12)
w([(6.5,6.6),(12.675,6.6)],0.12)
w([(9.6,6.6),(9.6,9.8)],0.12)
# --- unit 1
SY=4.9; NY=6.1
w([(15.495,SY),(26.3,SY)],0.12)
w([(19.5,0),(19.5,SY)],0.12)
w([(22.9,0),(22.9,SY)],0.12)
w([(26.3,0),(26.3,NY)],0.12)
w([(15.495,7.245),(17.95,7.245)],0.12)
w([(21.55,7.245),(21.55,NY),(27.6,NY)],0.12)
w([(25.3,NY),(25.3,9.9)],0.12)
w([(27.6,NY),(27.6,9.9)],0.12)
w([(27.6,NY),(33.0,NY)],0)
L=[((1.6,4.5),'balcony',0),((34.5,5.0),"balcony",1),
   ((5.5,2.5),'living',0),((10.5,2.5),'bedroom',0),((4.8,7.0),'kitchen',0),((9,5.7),'corridor',0),
   ((7.0,7.6),'bathroom',0),((11,7.8),'storeroom',0),
   ((17.5,2.5),'bedroom',1),((21.2,2.5),'bedroom',1),((24.6,2.5),'bedroom',1),((30,3),'living',1),
   ((31,7.5),'kitchen',1),((17,5.8),'corridor',1),((16.5,8.3),'bathroom',1),((23.4,7.8),'bedroom',1),((26.4,7.8),'bathroom',1)]
D=[((12.675,5.6),1.0,'entrance'),((15.495,5.6),1.0,'entrance'),
   ((3.6,2.5),0.9,'room'),((33.0,3.0),0.9,'room'),
   ((7.5,UY),0.9,'room'),((11.5,UY),0.8,'room'),((8.0,6.6),0.8,'room'),((11.0,6.6),0.8,'room'),((6.5,5.7),0.9,'room'),
   ((17.5,SY),0.8,'room'),((21.2,SY),0.8,'room'),((24.6,SY),0.8,'room'),((26.3,5.5),0.9,'room'),
   ((16.7,7.245),0.8,'room'),((23.4,NY),0.8,'room'),((25.8,NY),0.8,'room')]
out={"facade":F,
 "walls":[{"path":[G(p) for p in pa],"thickness":th} for pa,th in W],
 "labels":[dict(at=G(p),type=ty,**({} if (ty=='corridor' and u is None) else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
