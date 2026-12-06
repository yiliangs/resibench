import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split, polygonize
G=json.load(open('/home/agent/work/tools/in.json'))
a=math.atan2(3.78,9.6); c,s=math.cos(a),math.sin(a)
def toG(p):
    X=p[0]+4.35; Y=p[1]-1.86
    return [round(X*c-Y*s,2), round(X*s+Y*c,2)]
def toL(p):
    x,y=p; return (x*c+y*s-4.35, -x*s+y*c+1.86)
F=0.3
D=0.25; B=0.2; P=0.15
walls=[]  # local
def W(pts,t): walls.append(([list(p) for p in pts],t))
# ---- demising & core
W([(3.65,6.705),(17.45,6.705)],D)
W([(3.95,9.455),(10.6,9.455)],D)
W([(10.6,6.705),(10.6,9.455)],D)
W([(5.6,6.705),(5.6,9.455)],0.22)
# ---- unit 0
W([(3.6,0.15),(3.6,4.76)],B)
W([(3.6,3.6),(10.6,3.6)],P)
W([(13.4,3.6),(16.21,3.6)],P)   # y=3.6 line: bed2 top / corridor bottom / vest bottom / loggia bottom
W([(3.95,4.8),(8.6,4.8)],P)
W([(7.0,4.8),(7.0,6.705)],P)
W([(8.6,3.6),(8.6,6.705)],P)
W([(7.2,0.15),(7.2,3.6)],P)
W([(10.6,3.6),(10.6,6.705)],P)
W([(13.4,3.6),(13.4,6.705)],P)
Z=[]  # zero walls
Z.append([(10.6,3.6),(13.4,3.6)])
# ---- unit 1
W([(2.18,14.1),(12.0,14.1)],B)
W([(3.95,12.9),(14.0,12.9)],P)  # hall bottom
W([(12.0,6.705),(12.0,14.1)],B)
W([(12.0,9.4),(17.45,9.4)],B)
W([(14.0,9.4),(14.0,12.9)],P)
W([(14.0,YL:=12.7),(17.45,12.7)],P)
W([(5.8,14.1),(5.8,18.06)],P)
W([(9.4,14.1),(9.4,18.06)],P)
W([(7.6,9.455),(7.6,12.9)],P)
W([(7.6,11.0),(10.6,11.0)],P)
W([(10.6,9.455),(10.6,12.9)],P)
Z.append([(14.0,14.1),(17.59,14.1)])
Z.append([(12.0,14.1),(14.0,14.1)])
labels=[
 ((1.5,2.0),'bedroom',0),((5.4,1.8),'bedroom',0),((6.0,4.2),'corridor',0),((5.5,5.7),'bathroom',0),
 ((7.8,5.7),'storeroom',0),((9.6,5.0),'corridor',0),((12.0,5.2),'kitchen',0),((10.0,1.8),'living',0),
 ((14.7,5.0),'balcony',0),
 ((9.8,8.0),'corridor',None),
 ((4.0,16.0),'bedroom',1),((7.6,16.0),'bedroom',1),((13.5,16.2),'living',1),((15.8,13.4),'kitchen',1),
 ((15.8,11.0),'balcony',1),((14.8,8.1),'bedroom',1),((13.0,11.2),'bathroom',1),((5.8,11.2),'bedroom',1),
 ((9.1,12.0),'bathroom',1),((9.1,10.2),'storeroom',1),((7.0,13.5),'corridor',1),((11.3,8.5),'corridor',1),
]
doors=[((9.8,6.705),1.0,'entrance'),((10.6,8.1),1.0,'entrance'),
 ((3.6,4.15),0.8,'room'),((6.6,3.6),0.8,'room'),((5.5,4.8),0.8,'room'),((8.6,5.75),0.8,'room'),((9.6,3.6),0.9,'room'),
 ((14.8,3.6),0.9,'room'),
 ((4.9,14.1),0.8,'room'),((6.5,14.1),0.8,'room'),((10.9,14.1),0.9,'room'),((6.8,12.9),0.8,'room'),
 ((9.6,12.9),0.8,'room'),((10.6,10.2),0.8,'room'),((12.0,8.1),0.8,'room'),((12.0,11.2),0.8,'room'),
 ((15.8,12.7),0.9,'room'),
]
out={"facade":F,"walls":[],"labels":[],"doors":[]}
for pts,t in walls: out["walls"].append({"path":[toG(p) for p in pts],"thickness":t})
for z in Z: out["walls"].append({"path":[toG(p) for p in z],"thickness":0})
for p,t,u in labels:
    d={"at":toG(p),"type":t}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for p,w,k in doors: out["doors"].append({"at":toG(p),"width":w,"kind":k})
json.dump(out,open('/home/agent/work/layout.json','w'))
