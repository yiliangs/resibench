import math,json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import outline,cores
A=math.radians(5.0)
def tow(p): # local->world
    x,y=p; return [round(x*math.cos(A)-y*math.sin(A),2), round(x*math.sin(A)+y*math.cos(A),2)]
F=0.4
W=[] # (path, t)
def w(path,t): W.append((path,t))
D=0.25; I=0.12
# --- cores / landing
w([(10.0,1.5),(10.0,9.025)],D)            # unit0/unit1 + unit0/landing
w([(10.0,9.025),(13.44,9.025)],D)         # stair south
w([(13.44,9.155),(15.245,9.155)],D)       # lift south
w([(13.44,9.025),(13.44,14.08),(14.0,14.65)],0.28) # stair east / lift west
w([(13.44,10.805),(15.245,10.805)],D)     # lift north
w([(15.245,6.2),(15.245,10.805)],D)     # landing east / lift east
w([(10.0,6.2),(15.245,6.2)],D)        # landing south
w([(10.665,9.025),(10.665,14.655),(11.83,14.655),(12.97,15.81)],D) # stair west/top
# shaft rings
w([(8.31,11.92),(8.72,11.92),(8.72,12.70),(8.31,12.70)],I) # s5
w([(10.665,13.02),(10.43,13.02),(10.43,13.53),(10.665,13.53)],I) # s1
w([(8.49,3.82),(9.12,3.82),(9.12,4.08),(8.49,4.08),(8.49,3.82)],I) # s4
w([(10.53,6.2),(10.53,6.70),(11.98,6.70),(11.98,6.2)],I) # s2
w([(10.53,6.41),(11.98,6.41)],0.2)
w([(10.37,0.4),(10.37,0.81),(10.98,0.81),(10.98,0.4)],I) # s3
# --- unit 0
w([(6.9,3.0),(6.9,6.6)],0)                # living/kitchen open
w([(6.9,6.6),(6.9,18.2)],I)               # spine west
w([(10.665,14.655),(10.665,15.3)],I)
w([(6.9,6.6),(10.0,6.6)],I)               # kitchen/hall
w([(1.0,10.6),(6.9,10.6)],I)              # living/bedA
w([(2.4,14.0),(6.9,14.0)],I)              # bedA/bedB
w([(6.9,15.3),(10.665,15.3)],I)           # bedC south
w([(8.31,9.0),(8.31,15.3)],I)             # wet wall
w([(8.31,9.0),(10.0,9.0)],I)
w([(8.31,10.86),(10.665,10.86)],I)
w([(8.31,12.96),(10.665,12.96)],I)
# --- unit 1
w([(12.06,0.5),(12.06,6.2)],0)          # kitchen/living open
w([(15.245,3.8),(15.245,6.2)],I)        # hall/living
w([(15.245,3.8),(16.9,3.8)],I)
w([(16.9,0.5),(16.9,12.06)],I)            # hall east
w([(16.9,4.96),(21.3,4.96)],I)
w([(16.9,8.66),(21.3,8.66)],I)
w([(16.9,10.66),(21.3,10.66)],I)
w([(15.245,10.805),(15.245,15.6)],I)      # bath1/hall+store
w([(15.245,12.06),(16.9,12.06)],I)
w([(16.9,12.06),(16.9,15.6)],I)
labels=[((4.5,6),'living',0),((1.9,8.5),'living',0),((8.0,5.0),'kitchen',0),((7.5,8),'corridor',0),
 ((4.5,12),'bedroom',0),((4.5,16),'bedroom',0),((9,16.5),'bedroom',0),((9.3,10),'storeroom',0),
 ((9.3,11.5),'bathroom',0),((9.3,14.3),'bathroom',0),
 ((12.5,8),'corridor',None),
 ((11.0,3.0),'kitchen',1),((14,3),'living',1),((16,6),'corridor',1),((19,3),'bedroom',1),((19,7),'bedroom',1),
 ((19,9.6),'bathroom',1),((19,13),'bedroom',1),((14.3,12),'bathroom',1),((16,13.5),'storeroom',1)]
doors=[((10.0,7.9),1.0,'entrance'),((6.9,8.0),0.9,'room'),((8.5,6.6),0.9,'room'),((6.9,12.0),0.8,'room'),
 ((6.9,14.6),0.8,'room'),((7.6,15.3),0.8,'room'),((8.31,9.9),0.8,'room'),((8.31,11.4),0.8,'room'),((8.31,14.1),0.8,'room'),
 ((11.8,9.025),1.0,'room'),((14.35,9.155),0.9,'room'),
 ((15.245,7.9),1.0,'entrance'),((15.245,5.2),0.9,'room'),((16.9,4.4),0.8,'room'),((16.9,6.8),0.8,'room'),
 ((16.9,9.6),0.8,'room'),((16.9,11.4),0.8,'room'),((15.245,11.5),0.8,'room'),((16.0,12.06),0.8,'room')]
out={"facade":F,
 "walls":[{"path":[tow(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=tow(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in labels],
 "doors":[{"at":tow(p),"width":wd,"kind":k} for p,wd,k in doors]}
json.dump(out,open('layout.json','w'))
