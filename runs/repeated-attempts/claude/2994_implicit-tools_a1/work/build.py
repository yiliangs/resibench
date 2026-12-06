from inp import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
F=0.4
W=[];L=[];D=[]
def w(path,t,glob=False):
    W.append({"path":[list(p) if glob else list(tg(p)) for p in path],"thickness":t})
def lab(p,t,u=None):
    d={"at":list(tg(p)),"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
def door(p,wd,k="room"): D.append({"at":list(tg(p)),"width":wd,"kind":k})
S,N=-3,9.5
# stair edges (cover slivers)
w([(16.45,6.81),(13.79,5.59)],0.12,True); w([(10.2,13.33),(12.85,14.55)],0.12,True)
# shaft stubs at stair
w([(14.75,-1.3),(14.75,1.15)],0.14); w([(14.7,7.2),(14.7,8.5)],0.26); w([(17.9,-1.3),(17.9,1.4)],0.14)
# --- unit 0 (west)
w([(12.7,S),(12.7,N)],0.2)
w([(3.0,3.3),(12.7,3.3)],0.12)
w([(7.4,3.3),(7.4,N)],0.12)
w([(7.4,4.7),(12.7,4.7)],0.12)
w([(10.13,4.7),(10.13,N)],0.46)
w([(9.0,S),(9.0,3.3)],0)
lab((5.5,1),"living",0); lab((10.8,1),"kitchen",0); lab((5.5,5),"bedroom",0)
lab((9,4),"corridor",0); lab((8.7,6),"bathroom",0); lab((11.4,6),"storeroom",0)
lab((13.8,3),"corridor"); 
door((12.7,4.0),1.0,"entrance"); door((7.4,4.0),0.8); door((8.2,3.3),0.9); door((8.7,4.7),0.8); door((11.5,4.7),0.8)
# --- unit 1 (east)
w([(20.25,S),(20.25,5.85)],0.2)
w([(20.25,5.85),(23.7,5.85)],0.24)
w([(23.085,4.66),(23.085,N)],0.2)
w([(20.25,3.34),(32.6,3.34)],0.12)
w([(23.085,4.66),(32.6,4.66)],0.12)
w([(32.6,S),(32.6,3.34)],0.12); w([(32.6,4.66),(32.6,N)],0.12)
w([(24.4,S),(24.4,3.34)],0.12); w([(28.47,S),(28.47,3.34)],0.12)
w([(26.75,4.66),(26.75,N)],0.12); w([(28.26,4.66),(28.26,N)],0.12); w([(30.26,4.66),(30.26,N)],0.12)
w([(32.21,7.15),(32.21,8.5)],0.6)
w([(32.6,4.66),(35.4,4.66),(35.4,N)],0); w([(32.6,3.34),(32.6,4.66)],0)
lab((19,3),"corridor");
lab((21.6,4.4),"corridor",1); lab((22.3,1),"bedroom",1); lab((26.4,1),"bedroom",1); lab((30.5,1),"bedroom",1)
lab((25,6.3),"bedroom",1); lab((27.5,6.3),"storeroom",1); lab((29.2,6.3),"bathroom",1); lab((31.3,6),"bathroom",1)
lab((34,6.3),"kitchen",1); lab((35.5,2),"living",1)
door((20.25,4.5),1.0,"entrance")
for u in (23.6,27.6,31.7): door((u,3.34),0.8)
for u in (25.0,27.5,29.2,31.0): door((u,4.66),0.8)
out={"facade":F,"walls":W,"labels":L,"doors":D}
json.dump(out,open("layout.json","w"))
# check
OL=Polygon(o); inner=OL.buffer(-F,join_style=2)
solids=[OL.difference(inner)]
for x in W:
    if x["thickness"]>0: solids.append(LineString(x["path"]).buffer(x["thickness"]/2,cap_style=2,join_style=2))
cs=[Polygon(k["polygon"]) for k in cores]
free=OL.difference(unary_union(solids+cs))
lines=[LineString(x["path"]) for x in W if x["thickness"]==0]
polys=list(free.geoms) if free.geom_type=="MultiPolygon" else [free]
# split by zero lines
from shapely.ops import split
for ln in lines:
    np_=[]
    for p in polys:
        r=split(p,ln); np_+=list(r.geoms)
    polys=np_
tot={}
for p in polys:
    ls=[l for l in L if p.contains(Point(l["at"]))]
    if p.area>0.05 or ls:
        print(round(p.area,2),[ (l["type"],l.get("unit")) for l in ls])
    for l in ls: tot[l.get("unit")]=tot.get(l.get("unit"),0)+p.area
print(tot)
for l in L:
    if not any(p.contains(Point(l["at"])) for p in polys): print("BAD label",l)
