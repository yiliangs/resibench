from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
def G(p): return list(toG((p[0]+5.25, p[1]-2.04)))
W=[]
def w(path,t): W.append({"path":[G(p) for p in path],"thickness":t})
E=13.2; N=16.3
# demising / core walls
w([(-0.2,6.2),(E,6.2)],0.2)          # A
w([(-0.2,9.19),(E,9.19)],0.2)        # B
w([(11.48,6.2),(11.48,9.19)],0.2)    # stair east
w([(5.3,6.2),(5.3,9.19)],0.2)        # lobby west
# south unit
w([(-0.2,3.8),(6.0,3.8)],0)
w([(6.0,3.8),(E,3.8)],0.12)
w([(6.0,-0.2),(6.0,6.2)],0.12)
w([(9.3,-0.2),(9.3,3.8)],0.12)
w([(10.4,3.8),(10.4,6.2)],0.12)
# north unit
w([(5.0,9.19),(5.0,N)],0.12)
w([(-0.2,13.6),(5.0,13.6)],0)
w([(5.0,12.4),(E,12.4)],0.12)
w([(8.5,12.4),(8.5,N)],0.12)
w([(9.6,9.19),(9.6,12.4)],0.12)
w([(6.9,9.19),(6.9,11.25),(9.6,11.25)],0.12)
L=[]
def l(p,t,u=None):
    d={"at":G(p),"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
l((3,2),"living",1); l((3,5),"kitchen",1); l((7.6,2),"bedroom",1); l((11,2),"bedroom",1)
l((8,5),"corridor",1); l((11.5,5),"bathroom",1)
l((6.5,7.5),"corridor")
l((2.5,7.6),"balcony",0); l((2.5,11.5),"living",0); l((2.5,14.8),"kitchen",0)
l((6,10.5),"corridor",0); l((8,10.2),"bathroom",0); l((11,10.8),"bedroom",0)
l((6.8,14),"bedroom",0); l((10.5,14),"bedroom",0); l((12.1,7.7),"storeroom",0)
D=[]
def d(p,wd,k="room"): D.append({"at":G(p),"width":wd,"kind":k})
d((7.4,6.2),1.0,"entrance"); d((5.95,9.19),1.0,"entrance")
d((6.0,5.0),0.9); d((7.6,3.8),0.8); d((9.85,3.8),0.8); d((10.4,5.0),0.8)
d((5.0,10.6),0.9); d((2.7,9.19),0.9); d((6.0,12.4),0.8); d((9.05,12.4),0.8)
d((9.6,11.8),0.8); d((8.0,11.25),0.8); d((12.05,9.19),0.7)
out={"facade":0.3,"walls":W,"labels":L,"doors":D}
json.dump(out,open("layout.json","w"))
# check
outline=Polygon(O); inner=outline.buffer(-0.3,join_style=2)
solid=[outline.difference(inner)]
for x in W:
    ls=LineString(x["path"])
    solid.append(ls.buffer(x["thickness"]/2,cap_style=2,join_style=2) if x["thickness"]>0 else ls.buffer(0.001,cap_style=2))
solid.append(Polygon(S)); solid.append(Polygon(ST))
free=outline.difference(unary_union(solid))
tot={}
for lb in L:
    p=Point(lb["at"]); f=[g for g in free.geoms if g.contains(p)]
    a=f[0].area if f else None
    print(lb["type"],lb.get("unit"),round(a,2) if a else "NONE")
    if lb["type"]!="balcony" and lb.get("unit") is not None: tot[lb["unit"]]=tot.get(lb["unit"],0)+a
print(tot)
print("unlabeled:",[round(g.area,2) for g in free.geoms if not any(g.contains(Point(lb["at"])) for lb in L)])
