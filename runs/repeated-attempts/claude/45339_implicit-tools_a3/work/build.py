import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
exec(open('geo.py').read().split('th=')[0])
th=math.radians(21.5); c,s=math.cos(th),math.sin(th)
def G(P):
    x=P[0]+4.35; y=P[1]-1.86
    return [round(x*c-y*s,2), round(x*s+y*c,2)]
W=[]
def w(t,*pts): W.append((pts,t))
F=0.3
# core ring / demising
w(0.3,(3.95,6.67),(16.2,6.67))
w(0.3,(3.95,9.49),(13.65,9.49))
w(0.3,(5.54,6.67),(5.54,9.49))
w(0.3,(9.15,6.67),(9.15,9.49))
w(0.3,(13.5,6.68),(13.5,9.48))
# unit0
w(0.15,(9.2,0.15),(9.2,6.68))
w(0.15,(9.2,4.575),(16.2,4.575))
w(0.15,(12.45,0.15),(12.45,4.575))
w(0.15,(13.6,4.575),(13.6,6.68))
w(0,(3.95,4.66),(9.2,4.66))
LX,LY=3.2,2.6
w(0.15,(LX,0.15),(LX,LY),(0.15,LY))
# unit1
w(0.15,(3.95,12.925),(9.215,12.925))
w(0.15,(10.875,12.925),(13.425,12.925))
w(0.15,(5.475,14.325),(13.425,14.325))
w(0.15,(13.425,9.48),(13.425,18.06))
w(0.15,(5.475,12.925),(5.475,18.06))
w(0.15,(9.475,14.325),(9.475,18.06))
w(0.15,(9.215,9.48),(9.215,12.925))
w(0.15,(10.875,9.48),(10.875,12.925))
w(0.15,(7.475,9.48),(7.475,12.925))
w(0.15,(10.875,11.125),(13.425,11.125))
w(0.25,(13.5,8.85),(17.44,8.85))
w(0,(13.425,11.3),(17.44,11.3))
L=[]
def l(x,y,t,u=None):
    d={"at":G((x,y)),"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
l(6,2,"living",0); l(6,5.5,"kitchen",0); l(1.5,1.5,"balcony",0)
l(10.8,2,"bedroom",0); l(14.3,2,"bedroom",0); l(14.8,5.6,"bathroom",0); l(11.5,5.6,"corridor",0)
l(11.3,8,"corridor")
l(5.8,11,"bedroom",1); l(8.3,11,"bathroom",1); l(10,11,"corridor",1); l(12.1,10.3,"storeroom",1)
l(12.1,12,"bathroom",1); l(3.8,15.5,"bedroom",1); l(7.4,16,"bedroom",1); l(11.4,16,"bedroom",1)
l(15.4,14.5,"living",1); l(15.4,10,"kitchen",1); l(15.4,7.8,"balcony",1)
D=[]
def dr(x,y,wd,k="room"): D.append({"at":G((x,y)),"width":wd,"kind":k})
dr(10.5,6.68,1.0,"entrance"); dr(10.05,9.48,1.0,"entrance"); dr(9.14,8.08,1.0)
dr(9.2,5.6,0.9); dr(10.8,4.575,0.8); dr(13.0,4.575,0.8); dr(13.6,5.6,0.8)
dr(LX,1.4,0.9)
dr(5.475,13.6,0.8); dr(6.5,12.925,0.8); dr(8.35,12.925,0.8); dr(12.2,12.925,0.8); dr(10.875,10.3,0.8)
dr(7.5,14.325,0.8); dr(11.5,14.325,0.8); dr(13.425,13.6,0.9); dr(15.4,8.85,0.9)
from shapely.geometry import Polygon as _P
ring=_P(d["core"]).buffer(0.155,join_style=2).simplify(0.005)
rp=[[round(x,2),round(y,2)] for x,y in ring.exterior.coords]
W2=[{"path":rp,"thickness":0.3}]
out={"facade":F,"walls":W2+[{"path":[G(p) for p in pts],"thickness":t} for pts,t in W],"labels":L,"doors":D}
json.dump(out,open('layout.json','w'))
# check
O=Polygon(d["outline"]); C=Polygon(d["core"])
inner=O.buffer(-F,join_style=2)
wg=unary_union([LineString(wl["path"]).buffer(max(wl["thickness"],0.002)/2,cap_style=2,join_style=2) for wl in out["walls"]])
sp=inner.difference(C).difference(wg)
polys=list(sp.geoms)
tot={}
used=set()
for lb in L:
    p=Point(lb["at"]); hit=[i for i,q in enumerate(polys) if q.contains(p)]
    if not hit: print("LABEL MISS",lb); continue
    i=hit[0]; 
    if i in used: print("DUP",lb)
    used.add(i); a=polys[i].area
    print(lb["type"],lb.get("unit"),round(a,2))
    if lb["type"]!="balcony": tot[lb.get("unit")]=tot.get(lb.get("unit"),0)+a
for i,q in enumerate(polys):
    if i not in used: print("UNLABELED",round(q.area,3),q.representative_point())
print({k:round(v,2) for k,v in tot.items()})
print("core-wall overlap",C.intersection(wg).area)
