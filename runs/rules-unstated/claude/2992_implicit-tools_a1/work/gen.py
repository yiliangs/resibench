import json
from shapely.geometry import Polygon,LineString,Point
from frames import W,E
from inp import D
FAC=0.4
O=Polygon(D['outline'])
MID=O.buffer(-FAC/2,join_style=2).exterior
walls=[];labels=[];doors=[]
def r2(p): return [round(p[0],2),round(p[1],2)]
def extend(fr,a,b,target):
    # extend from local a (inside) through b direction to global target line; returns global point
    ga,gb=fr.g(a),fr.g(b)
    dx,dy=gb[0]-ga[0],gb[1]-ga[1]; n=(dx*dx+dy*dy)**.5; dx/=n;dy/=n
    far=(gb[0]+dx*6,gb[1]+dy*6)
    ray=LineString([ga,far])
    X=ray.intersection(target)
    pts=[X] if X.geom_type=='Point' else list(getattr(X,'geoms',[]))
    pts=[p for p in pts if p.geom_type=='Point']
    p=min(pts,key=lambda p:Point(ga).distance(p))
    return (p.x,p.y)
def wall(fr,pts,t,s=None,e=None):
    g=[fr.g(p) for p in pts]
    if s is not None: g[0]=extend(fr,pts[1],pts[0],s)
    if e is not None: g[-1]=extend(fr,pts[-2],pts[-1],e)
    walls.append({"path":[r2(p) for p in g],"thickness":t})
    return LineString(g)
def lab(fr,p,t,u=None):
    d={"at":r2(fr.g(p)),"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)
def door(fr,p,w,k="room"): doors.append({"at":r2(fr.g(p)),"width":w,"kind":k})
F=MID
# stair walls (E frame)
SW=wall(E,[(-4.01,1),(-4.01,8)],0.45,F,F)
wall(E,[(-4.2,8.4),(-4.2,8.8)],0.12,e=MID)
SE=wall(E,[(-1.04,1),(-1.04,8)],0.40,F,F)
# ---------------- unit 0 (W frame) ----------------
u=0
P=0.12
lw=1.6   # loggia/living
bw=2.0   # bedroom/hall
kw=6.4   # living/kitchen
va=4.6   # main long wall
vb=6.0   # hall/north row
s1,s2=3.6,6.4 # store|bath|...
s3=8.0
wall(W,[(-2,va),(lw,va)],0.3,s=F)
wall(W,[(lw,1),(lw,va)],0.3,s=F)
wall(W,[(lw,va),(5,va)],P,e=SW)
wall(W,[(bw,va),(bw,8)],P,e=F)
wall(W,[(kw,1),(kw,va)],0,s=F)
wall(W,[(bw,vb),(5,vb)],P,e=SW)
wall(W,[(s1,vb),(s1,8)],P,e=F)
wall(W,[(s2,vb),(s2,8)],P,e=F)
wall(W,[(s3,vb),(s3,8)],P,e=F)
wall(W,[(5.45,8.47),(5.45,8.8)],0.42,e=F)  # shaft chase
lab(W,(-0.5,2.5),"balcony",u); lab(W,(3.8,2.5),"living",u); lab(W,(8.0,2.5),"kitchen",u)
lab(W,(-0.3,6.8),"bedroom",u); lab(W,(5,5.3),"corridor",u)
lab(W,(2.8,7.5),"storeroom",u); lab(W,(4.6,7.5),"bathroom",u); lab(W,(7.2,7.5),"corridor",u); lab(W,(9.0,7.5),"bathroom",u)
door(W,(lw,2.6),0.9); door(W,(bw,5.3),0.9); door(W,(4.2,va),0.9)
door(W,(2.8,vb),0.8); door(W,(4.4,vb),0.8); door(W,(8.9,vb),0.8)
# entrance unit 0 : point on SW centreline at W v=5.3
ent0=extend(W,(8,5.3),(9,5.3),SW); doors.append({"at":r2(ent0),"width":1.0,"kind":"entrance"})
# ---------------- unit 1 (E frame) ----------------
u=1
xa,xb,xc=3.0,6.9,10.8   # bedroom splits south
ha=4.6; hb=5.95; sh=7.06
wall(E,[(-1.04,ha),(xc,ha)],P)
for x in (xa,xb): wall(E,[(x,1),(x,ha)],P,s=F)
wall(E,[(xc,1),(xc,8)],P,s=F,e=F)
wall(E,[(-1.04,sh),(4.85,sh)],0.2)
wall(E,[(4.245,hb),(4.245,8)],0.15,e=F)
wall(E,[(1.45,sh),(1.45,8)],P,e=F)
wall(E,[(4.245,hb),(xc,hb)],P)
wall(E,[(7.2,hb),(7.2,8)],P,e=F)
# day zone
lx=16.0
wall(E,[(lx,1),(lx,ha)],0.3,s=F)
wall(E,[(lx,ha),(19,ha)],0.3,e=F)
wall(E,[(xc,6.0),(14.4,6.0),(14.4,8)],0,e=F)
wall(E,[(14.4,6.0),(lx,6.0),(lx,ha)],0)
wall(E,[(13.415,8.47),(13.415,8.8)],0.45,e=F)
lab(E,(1,2.5),"bedroom",u); lab(E,(5,2.5),"bedroom",u); lab(E,(8.8,2.5),"bedroom",u); lab(E,(9,7.5),"bedroom",u)
lab(E,(1.5,5.5),"corridor",u); lab(E,(0.2,8),"storeroom",u); lab(E,(2.8,8),"bathroom",u); lab(E,(5.7,7.5),"bathroom",u)
lab(E,(13,3),"living",u); lab(E,(12.5,7.5),"kitchen",u); lab(E,(17,7),"dining",u); lab(E,(17.8,2.6),"balcony",u)
door(E,(2.2,ha),0.9); door(E,(3.7,ha),0.9); door(E,(7.6,ha),0.9); door(E,(7.9,hb),0.9)
door(E,(5.0,hb),0.8); door(E,(2.8,sh),0.8); door(E,(0.3,sh),0.8)
door(E,(xc,5.27),0.9); door(E,(lx,2.6),0.9); door(E,(17.4,ha),0.9)
doors.append({"at":r2(E.g((-1.04,5.8))),"width":1.0,"kind":"entrance"})
json.dump({"facade":FAC,"walls":walls,"labels":labels,"doors":doors},open('layout.json','w'))
