from geo import *
import json
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union, polygonize
W=[]
def w(path,t): W.append((path,t))
# demising
w([(2.5,13.58),(8.45,13.58),(8.45,13.1),(15.0,13.1)],0.2)
w([(2.7,16.62),(15.1,16.62)],0.2)
w([(10.55,14.6),(10.55,16.62)],0.18)
w([(11.925,14.97),(11.925,16.62)],0.19)
# north unit 0
w([(7.48,16.62),(7.48,25.0)],0.15)
w([(2.98,20.5),(7.48,20.5)],0.15)
w([(2.98,24.83),(7.48,24.83)],0.2)
w([(9.0,16.62),(9.0,22.4)],0.12)
w([(7.48,22.4),(10.0,22.4),(10.0,24.83)],0.12)
w([(10.0,23.0),(14.97,23.0)],0)
# south unit 1
w([(2.6,13.75),(2.6,9.0)],0.15)
w([(2.6,9.0),(2.6,5.8)],0)
w([(2.6,9.0),(5.6,9.0)],0.12)
w([(5.6,5.8),(5.6,11.6)],0.15)
w([(2.6,11.6),(12.52,11.6)],0.15)
w([(9.4,5.8),(9.4,11.6)],0.15)
w([(12.6,11.6),(12.6,13.1)],0.12)
L=[]
def lab(p,t,u=None):
    d={"at":bw(p),"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
lab((5.2,18.5),'bedroom',0); lab((5.2,22.6),'bedroom',0); lab((5.2,25.6),'balcony',0)
lab((8.2,19.5),'corridor',0); lab((8.7,23.6),'bathroom',0); lab((12.0,19.5),'living',0); lab((12.5,24.6),'kitchen',0)
lab((0,10),'living',1); lab((4.0,7.4),'kitchen',1); lab((4.0,10.3),'bathroom',1); lab((7.5,8.5),'bedroom',1)
lab((11.5,8.0),'bedroom',1); lab((6,12.5),'corridor',1); lab((13.8,12.4),'storeroom',1)
lab((13.6,15.0),'corridor')
D=[]
def door(p,wd,k='room'): D.append({"at":bw(p),"width":wd,"kind":k})
door((13.6,16.62),1.0,'entrance'); door((9.0,18.0),0.85); door((7.48,19.4),0.85); door((7.48,21.6),0.85)
door((8.25,22.4),0.8); door((5.2,24.83),0.85)
door((11.0,13.1),1.0,'entrance'); door((2.6,12.5),0.9); door((4.4,11.6),0.8); door((8.6,11.6),0.85); door((10.2,11.6),0.85); door((12.6,12.35),0.8)
out={"facade":0.2,"walls":[{"path":[bw(p) for p in pth],"thickness":t} for pth,t in W],"labels":L,"doors":D}
json.dump(out,open('layout.json','w'))
