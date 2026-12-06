from geo import *
from shapely.geometry import LineString, Point, MultiLineString
from shapely.ops import unary_union
F=0.3
outline=Polygon(O); stair=Polygon(S)
mid=outline.buffer(-F/2,join_style=2)
W=[];L=[];D=[]
def wall(pts,t,clip=False):
    g=[tog(p) for p in pts]
    if clip:
        ls=LineString(g).intersection(mid)
        if ls.geom_type!='LineString':
            ref=Point(tog(pts[len(pts)//2])) if len(pts)>2 else LineString(g).interpolate(0.5,normalized=True)
            ls=min(ls.geoms,key=lambda q:q.distance(ref))
        g=[(round(x,2),round(y,2)) for x,y in ls.coords]
    W.append({"path":[list(p) for p in g],"thickness":t})
def lab(p,t,u=None):
    d={"at":list(tog(p)),"type":t}
    if u is not None:d["unit"]=u
    L.append(d)
def door(p,w,k="room"): D.append({"at":list(tog(p)),"width":w,"kind":k})
B=-2;T=15
# stair walls
wall([(7.61,7.5),(7.61,T)],0.2,True)
wall([(10.21,7.5),(10.21,T)],0.2,True)
# demising
wall([(7.585,5.0),(7.585,7.614)],0.25)
wall([(10.235,B),(10.235,7.614)],0.25,True)
wall([(7.585,5.0),(10.235,5.0)],0.25)
# unit0
wall([(7.585,B),(7.585,5.0)],0,True)
wall([(-2,5.0),(7.585,5.0)],0.12,True)
wall([(-2,8.4),(7.61,8.4)],0.12,True)
wall([(3.8,8.4),(3.8,T)],0.12,True)
wall([(2.8,5.0),(2.8,8.4)],0.12)
wall([(2.8,6.4),(4.6,6.4),(4.6,5.0)],0.1)
# unit1
wall([(10.235,8.2),(20,8.2)],0.12,True)
wall([(11.4,8.2),(11.4,T)],0.1,True)
wall([(13.2,8.2),(13.2,T)],0.12,True)
wall([(10.235,6.2),(15.0,6.2),(15.0,8.2)],0.12)
wall([(13.0,6.2),(13.0,3.6),(10.235,3.6)],0)
# labels
lab((3.5,2.8),"living",0); lab((8.9,3.0),"kitchen",0)
lab((1.5,6.7),"bathroom",0); lab((3.7,5.7),"storeroom",0); lab((5.5,7.4),"corridor",0)
lab((2.0,10.3),"bedroom",0); lab((5.7,10.4),"bedroom",0)
lab((8.9,6.3),"corridor")
lab((15.5,3.5),"living",1); lab((11.6,4.9),"kitchen",1); lab((12.5,7.2),"corridor",1)
lab((10.8,10.3),"storeroom",1); lab((12.3,10.3),"bathroom",1); lab((15.3,10.2),"bedroom",1)
# doors
door((7.585,7.0),1.0,"entrance"); door((10.235,6.95),1.0,"entrance")
door((6.4,5.0),0.9); door((2.8,7.4),0.8); door((4.6,5.7),0.7)
door((3.3,8.4),0.8); door((5.8,8.4),0.8)
door((10.85,8.2),0.7); door((12.3,8.2),0.8); door((14.2,8.2),0.8); door((15.0,7.2),0.9)
out={"facade":F,"walls":W,"labels":L,"doors":D}
json.dump(out,open("layout.json","w"))
# check
band=outline.difference(outline.buffer(-F,join_style=2))
wg=[LineString(w["path"]).buffer(w["thickness"]/2,cap_style=2,join_style=2) for w in W if w["thickness"]>0]
free=outline.buffer(-F,join_style=2).difference(unary_union(wg+[stair]))
# zero walls split
from shapely.ops import split
zs=[LineString(w["path"]) for w in W if w["thickness"]==0]
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zs:
    np=[]
    for p in polys:
        r=p.difference(z.buffer(0.002,cap_style=2)); np+=list(r.geoms) if r.geom_type=="MultiPolygon" else [r]
    polys=[q for q in np if q.area>0.01]
tot={}
used=set()
for l in L:
    pt=Point(l["at"])
    hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print("LABEL MISS",l);continue
    i=hit[0];used.add(i);p=polys[i]
    print(l["type"],l.get("unit"),round(p.area,2))
    tot[l.get("unit")]=tot.get(l.get("unit"),0)+p.area
print({k:round(v,1) for k,v in tot.items()})
for i,p in enumerate(polys):
    if i not in used: print("unlabelled",round(p.area,3),tol(p.representative_point().coords[0]))
for d in D:
    print(d["kind"], any(LineString(w["path"]).distance(Point(d["at"]))<0.01 for w in W))
