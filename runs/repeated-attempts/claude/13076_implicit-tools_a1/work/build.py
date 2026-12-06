import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
exec(open('geo.py').read().split("a=math")[0])
a=math.atan2(-5.29,13.17); c,s=math.cos(-a),math.sin(-a)
def toG(p): x,y=p; return [round(c*x+s*y,2), round(-s*x+c*y,2)]
W=[]  # local walls: (pts, t)
def w(pts,t=0.12): W.append((pts,t))
# ---- unit 0 ----
w([(2.4,5.8),(2.4,13.7)],0.15)
w([(-2.45,9.9),(2.4,9.9)],0.12)
w([(4.6,5.8),(4.6,11.9)],0.15)
w([(2.4,8.3),(4.6,8.3)],0.12)
w([(4.6,11.9),(12.45,11.9)],0.25)
w([(4.6,11.9),(4.6,13.555)],0.25)
w([(2.7,13.555),(8.46,13.555)],0.25)
w([(3.0,13.765),(4.0,13.765)],0.17)  # filler
w([(12.475,11.7),(12.475,16.6)],0.25)
w([(4.6,9.9),(8.46,9.9),(8.46,11.9)],0)  # kitchen open

LX,LY=10.8,9.9
w([(LX,5.8),(LX,11.9)],0.15)
w([(LX,10.5),(12.45,10.5)],0.15)
# ---- unit 1 ----
w([(10.555,14.97),(10.555,16.6)],0.19)
w([(11.925,14.97),(11.925,16.6)],0.19)
w([(2.95,16.615),(12.475,16.615)],0.25)
w([(12.45,13.9),(15.0,13.9)],0.12)
w([(7.3,16.59),(7.3,26.3)],0.12)  # bedrooms east wall to notch facade
w([(3.0,21.3),(7.3,21.3)],0.12)
w([(8.7,18.0),(15.0,18.0)],0.12)
w([(8.7,18.0),(8.7,22.6)],0.12)
w([(7.3,22.6),(10.95,22.6)],0.12)
w([(10.95,22.6),(10.95,24.8)],0.12)
w([(8.7,21.2),(9.9,21.2),(9.9,22.6)],0.1)
w([(10.95,18.0),(10.95,21.2),(9.9,21.2)],0)
L=[]
def lab(p,t,u=None): L.append((p,t,u))
lab((0,8),'bedroom',0); lab((0,11.5),'bedroom',0); lab((3.5,7),'bathroom',0)
lab((3.5,11),'corridor',0); lab((6.5,10.9),'kitchen',0); lab((7,7.5),'living',0)
lab((11.6,11.2),'storeroom',0); lab((12.5,7.5),'balcony',0); lab((10.5,13.5),'corridor')
lab((13.6,12.8),'bathroom',1); lab((13.6,15.5),'corridor',1); lab((5,19),'bedroom',1); lab((5,23.5),'bedroom',1)
lab((9,23.5),'bathroom',1); lab((9.3,21.9),'storeroom',1); lab((9.7,19.5),'kitchen',1); lab((13,22),'living',1)
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
door((4.6,12.7),1.0,'entrance'); door((2.4,9.1),0.85); door((2.4,10.8),0.85); door((3.5,8.3),0.8)
door((4.6,9.2),0.9); door((LX,11.2),0.7); door((LX,7.6),0.9)
door((12.475,14.45),0.9,'entrance'); door((13.7,13.9),0.8); door((7.3,17.3),0.85); door((7.3,22.0),0.85)
door((8.0,22.6),0.8); door((8.7,21.9),0.7); door((13.7,18.0),0.9)
out={"facade":0.35,"walls":[{"path":[toG(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=toG(p),type=t,**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":toG(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
