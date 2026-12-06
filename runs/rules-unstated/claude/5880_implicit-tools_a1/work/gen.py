import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
outline=[[3.42, 11.07], [3.43, 10.37], [3.85, 10.37], [3.85, 10.36], [6.09, 10.38], [7.25, 10.39], [7.25, 10.41], [7.61, 10.41], [7.61, 11.08], [8.87, 11.09], [10.59, 11.1], [10.59, 10.46], [10.96, 10.46], [10.96, 10.45], [12.19, 10.46], [14.35, 10.48], [14.7, 10.49], [14.7, 11.11], [17.7, 11.14], [17.71, 10.47], [18.19, 10.47], [18.2, 9.46], [18.18, 9.46], [18.21, 6.55], [18.25, 0.49], [18.26, 0.49], [18.26, 0.13], [9.65, 0.07], [7.04, 0.05], [3.13, 0.02], [0.07, 0.0], [0.07, 0.61], [0.0, 9.84], [0.05, 9.84], [0.05, 10.34], [0.41, 10.35], [0.41, 11.05]]
core=Polygon([[10.34, 0.44], [7.94, 0.42], [7.91, 4.25], [10.31, 4.27]])
F=0.35
D=0.25; P=0.12; B=0.15
W=[]
def w(p,t): W.append({"path":p,"thickness":t})
# stair / demising
w([[7.8,0],[7.8,4.4]],D); w([[7.8,6.3],[7.8,11]],D)
w([[10.45,0],[10.45,6.3]],D)     # east stair wall
w([[6.6,4.4],[7.8,4.4]],D)       # landing south (over bedroom2)
w([[6.6,4.4],[6.6,6.3]],D)       # landing west / unit0 entrance wall
w([[6.6,6.3],[10.45,6.3]],D)     # landing north
# unit 0
w([[0,4.4],[6.6,4.4]],P)
w([[0,6.3],[6.6,6.3]],P)
w([[3.6,0],[3.6,4.4]],P)
w([[2.8,4.4],[2.8,6.3]],B)
w([[5.6,6.3],[5.6,8.4],[7.8,8.4]],0)
# unit 1
w([[10.45,4.4],[18.3,4.4]],P)
w([[10.45,6.3],[18.3,6.3]],P)
w([[14.0,0],[14.0,4.4]],P)
w([[14.0,6.3],[14.0,11.2]],P)
w([[15.2,4.4],[15.2,6.3]],B)
w([[7.8,8.4],[10.45,8.4],[10.45,6.3]],0)
L=[]
def l(x,y,t,u=None):
    d={"at":[x,y],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
l(2.0,2.2,"bedroom",0);l(5.6,2.2,"bedroom",0);l(1.5,5.35,"bathroom",0);l(4.6,5.35,"corridor",0)
l(3.0,8.2,"living",0);l(6.6,7.3,"kitchen",0)
l(8.6,5.3,"corridor")
l(12.2,2.2,"bedroom",1);l(16.0,2.2,"bedroom",1);l(16.5,5.35,"bathroom",1);l(12.8,5.35,"corridor",1)
l(16.0,8.3,"bedroom",1);l(11.5,8.5,"living",1);l(9.1,7.3,"kitchen",1)
Dd=[]
def d(x,y,wd,k="room"): Dd.append({"at":[x,y],"width":wd,"kind":k})
d(6.6,5.35,1.0,"entrance");d(10.45,5.35,1.0,"entrance")
d(3.2,4.4,0.8);d(5.0,4.4,0.8);d(2.8,5.35,0.8);d(4.8,6.3,0.9)
d(12.0,4.4,0.8);d(14.6,4.4,0.8);d(14.6,6.3,0.8);d(15.2,5.35,0.8);d(11.8,6.3,0.9)
out={"facade":F,"walls":W,"labels":L,"doors":Dd}
json.dump(out,open("layout.json","w"))
# check
O=Polygon(outline)
inner=O.buffer(-F,join_style=2)
solids=[core]
for x in W:
    if x["thickness"]>0: solids.append(LineString(x["path"]).buffer(x["thickness"]/2,cap_style=2,join_style=2))
free=inner.difference(unary_union(solids))
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
# zero walls split: approximate by cutting
from shapely.ops import split
for x in W:
    if x["thickness"]==0:
        ln=LineString(x["path"]); ng=[]
        for g in geoms: ng+=list(split(g,ln).geoms)
        geoms=ng
tot={}
used=set()
for lb in L:
    p=Point(lb["at"]); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
    a=geoms[hit[0]].area if hit else None
    used.update(hit)
    print(lb, round(a,2) if a else "NONE")
    if a and "unit" in lb: tot[lb["unit"]]=tot.get(lb["unit"],0)+a
print(tot)
for i,g in enumerate(geoms):
    if i not in used: print("unused",round(g.area,2),g.centroid)
