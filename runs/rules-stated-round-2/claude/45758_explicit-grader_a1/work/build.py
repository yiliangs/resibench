import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
F=0.45
W=[]  # (path, t)
def w(path,t=0.12): W.append((path,t))
# public / demising
w([[-1.3,17.0],[8.55,17.0]],0.34)
w([[9.97,17.0],[11.9,17.0]],0.34)
w([[11.73,17.1],[12.95,17.1]],0.14)
w([[11.73,15.3],[11.73,17.0]],0.38)
w([[8.55,9.0],[8.55,18.51]],0.26)
w([[12.95,9.0],[12.95,21.05]],0.26)
w([[10.03,17.0],[10.03,18.51]],0.12)
w([[4.34,18.51],[10.03,18.51]],0.12)
w([[7.15,18.51],[7.15,21.4]],0.12)
# N
w([[4.34,17.0],[4.34,20.875]],0.12)
w([[-1.3,20.875],[0.54,20.875]],0.15)
w([[2.94,20.875],[7.15,20.875]],0.15)
w([[0.54,20.875],[2.94,20.875]],0)
w([[0.54,20.875],[0.54,23.7]],0.12)
w([[0.54,23.7],[2.94,23.7]],0.12)
w([[2.94,20.875],[2.94,25.75]],0.12)
w([[6.2,25.735],[7.45,25.735]],0.45)
# W
w([[-1.22,8.6],[-1.22,12.75]],0.45)
w([[3.5,7.2],[3.5,9.24]],0)
w([[3.5,9.24],[3.5,17.0]],0.12)
w([[-1.3,13.36],[3.5,13.36]],0.12)
w([[3.5,9.24],[7.1,9.24]],0.12)
w([[3.5,12.46],[8.55,12.46]],0.12)
w([[3.5,14.66],[8.55,14.66]],0.12)
w([[6.26,14.66],[6.26,17.0]],0.12)
w([[8.55,11.24],[12.95,11.24]],0.12)
# E
w([[12.95,15.8],[19.9,15.8]],0.12)
w([[17.4,15.8],[17.4,21.0]],0)
w([[16.25,7.45],[16.25,15.8]],0.12)
w([[16.25,11.96],[19.9,11.96]],0.12)
w([[14.91,9.46],[14.91,13.86]],0.12)
w([[12.95,13.86],[14.91,13.86]],0.12)
w([[12.95,10.9],[14.91,10.9]],0.12)
w([[14.6,9.0],[14.6,9.46],[16.25,9.46]],0.12)

L=[]
def lab(x,y,t,u=None):
    d={"at":[x,y],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
# public
lab(10.7,14.4,"corridor"); 
# W unit 2
lab(1.2,9.8,"living",2); lab(4.4,8.4,"kitchen",2); lab(1.2,15.1,"bedroom",2)
lab(6.0,10.9,"bedroom",2); lab(6.0,13.6,"corridor",2); lab(4.8,15.8,"bathroom",2)
lab(7.4,15.8,"storeroom",2); lab(-1.9,10.7,"balcony",2); lab(10.7,10.2,"balcony",2)
# N unit 0
lab(1.6,19.0,"living",0); lab(6.4,17.8,"corridor",0); lab(5.7,19.7,"bathroom",0)
lab(5.0,23.2,"bedroom",0); lab(1.7,22.2,"kitchen",0); lab(-1.0,23.5,"balcony",0)
# E unit 1
lab(15.2,18.3,"living",1); lab(18.5,18.3,"kitchen",1); lab(18.0,9.8,"bedroom",1)
lab(18.0,13.9,"bedroom",1); lab(15.58,12.0,"corridor",1); lab(13.95,12.4,"bathroom",1)
lab(13.95,10.0,"storeroom",1); lab(15.4,8.5,"storeroom",1); lab(11.0,19.5,"balcony",1)

D=[]
def door(x,y,wd,k="room"): D.append({"at":[x,y],"width":wd,"kind":k})
door(8.55,14.0,1.0,"entrance"); door(12.95,14.45,1.0,"entrance"); door(8.55,17.8,1.0,"entrance")
# W
door(-1.22,10.7,0.9); door(3.5,12.95,0.9); door(3.5,14.05,0.9); door(4.9,14.66,0.9)
door(7.4,14.66,0.9); door(6.9,12.46,0.9); door(8.55,10.3,0.9)
# N
door(4.34,17.8,0.9); door(5.8,18.51,0.9); door(-0.2,20.875,0.9); door(3.65,20.875,0.9); door(2.94,24.55,0.9)
# E
door(14.2,15.8,0.9); door(12.95,19.0,0.9); door(16.25,13.2,0.9); door(16.25,10.9,0.9)
door(14.91,12.4,0.9); door(14.91,10.1,0.9); door(15.58,9.46,0.9)

def G(p):
    x,y=toG(p); return [round(x,2),round(y,2)]
out={"facade":F,
 "walls":[{"path":[G(p) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict(l,at=G(l["at"])) for l in L],
 "doors":[dict(d,at=G(d["at"])) for d in D]}
json.dump(out,open("layout.json","w"))

# local check
P=Polygon([toL(p) for p in O])
inner=P.buffer(-F,join_style=2)
band=P.difference(inner)
ws=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0]
zs=[LineString(p) for p,t in W if t==0]
C=[Polygon([toL(p) for p in v]) for v in cores.values()]
free=inner.difference(unary_union(ws+C))
free=free.difference(unary_union([z.buffer(0.001,cap_style=2) for z in zs]))
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=0
for g in sorted(geoms,key=lambda g:-g.area):
    ls=[l for l in L if g.contains(Point(l["at"]))]
    names=[(l["type"],l.get("unit")) for l in ls]
    b=g.minimum_rotated_rectangle
    print(round(g.area,2), names, [round(v,2) for v in g.bounds])
    if ls:
        used+=g.area
        u=ls[0].get("unit")
        if ls[0]["type"]!="balcony": tot[u]=tot.get(u,0)+g.area
print(tot)
wallarea=unary_union(ws).difference(band).difference(unary_union(C)).area
print("cover", (used+wallarea+band.area+sum(c.area for c in C))/P.area)
