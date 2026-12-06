import json,math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
exec(open('geo.py').read().split("a=math")[0])
a=math.atan2(5.7,7.44); ca,sa=math.cos(a),math.sin(a)
def T(p):
    u,v=p; rx=u+9.35; ry=v-8.45
    return [round(rx*ca-ry*sa,2), round(rx*sa+ry*ca,2)]
F=0.3
walls=[]; labels=[]; doors=[]
def W(pts,t=0.12): walls.append({"path":[T(p) for p in pts],"thickness":t})
def L(p,typ,unit=None):
    d={"at":T(p),"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
def D(p,w=0.85,kind="room"): doors.append({"at":T(p),"width":w,"kind":kind})
# demising / corridor
W([(0.15,8.6),(12.17,8.6)],0.2)
W([(7.0,8.6),(7.0,13.07)],0.2)
W([(7.0,13.07),(13.2,13.07)],0.2)
# unit 0
W([(8.4,0.15),(8.4,8.6)]); W([(8.4,4.6),(11.99,4.6)])
W([(6.4,0.15),(6.4,8.6)]); W([(6.4,3.6),(8.4,3.6)])
W([(1.83,5.4),(3.4,5.4)]); W([(3.4,5.4),(3.4,8.6)],0)
L((4.5,2.5),"living",0); L((1.8,7.0),"kitchen",0); L((10,6.5),"bedroom",0); L((10,2.5),"bedroom",0)
L((7.4,6),"corridor",0); L((7.4,1.8),"bathroom",0)
D((7.6,8.6),1.0,"entrance"); D((6.4,7.6),0.9); D((8.4,6.2)); D((8.4,4.1)); D((7.4,3.6),0.8)
# unit 1
W([(7.0,13.07),(7.0,16.1)])
W([(0.15,13.4),(7.0,13.4)])
W([(3.2,13.4),(3.2,17.6)]); W([(5.2,13.4),(5.2,16.1)]); W([(5.2,16.1),(9.4,16.1)])
W([(9.4,13.07),(9.4,17.6)]); W([(0.15,17.6),(12.0,17.6)])
W([(4.9,17.6),(4.9,21.7)]); W([(7.6,17.6),(7.6,21.7)])
L((3.5,11),"living",1); L((1.7,15.5),"bedroom",1); L((4.2,15),"corridor",1); L((6.1,14.8),"bathroom",1)
L((8.2,14.6),"bathroom",1); L((10.8,15.3),"balcony",1); L((3.2,19.6),"bedroom",1); L((6.25,19.6),"kitchen",1); L((9.9,19.6),"bedroom",1)
D((7.0,11.5),1.0,"entrance"); D((4.2,13.4),0.9); D((3.2,14.6)); D((5.2,14.8),0.8); D((8.2,16.1),0.8)
D((9.4,16.85),0.9); D((3.6,17.6)); D((6.25,17.6)); D((8.6,17.6))
L((8.5,10.8),"corridor")
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
# check
outl=Polygon(O); inner=outl.buffer(-F,join_style=2)
solid=[outl.difference(inner), Polygon(C)]
for w in walls:
    if w["thickness"]>0: solid.append(LineString(w["path"]).buffer(w["thickness"]/2,cap_style=2,join_style=2))
lines=[LineString(w["path"]) for w in walls if w["thickness"]==0]
free=outl.difference(unary_union(solid))
from shapely.ops import split
for l in lines: free=unary_union([g for g in split(free,l).geoms]) if False else free
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
# split by zero lines
parts=[]
for g in geoms:
    cur=[g]
    for l in lines:
        nxt=[]
        for c in cur: nxt+=list(split(c,l).geoms)
        cur=nxt
    parts+=cur
tot={}
for lb in labels:
    p=Point(lb["at"]); hit=[g for g in parts if g.contains(p)]
    ar=hit[0].area if hit else -1
    print(lb["type"],lb.get("unit"),round(ar,2))
    if lb["type"]!="balcony": tot[lb.get("unit")]=tot.get(lb.get("unit"),0)+ar
print(tot)
print("unlabeled",[round(g.area,2) for g in parts if not any(g.contains(Point(l["at"])) for l in labels)])
