import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
outline=[[1.42, 4.0], [1.41, 4.45], [1.42, 4.45], [1.38, 7.42], [1.35, 9.01], [1.3, 12.45], [0.13, 12.43], [0.07, 16.11], [0.0, 16.11], [0.0, 16.38], [2.01, 16.41], [2.01, 16.44], [15.42, 16.65], [15.42, 16.34], [15.58, 6.21], [15.67, 0.58], [15.69, 0.58], [15.69, 0.24], [2.24, 0.03], [0.21, 0.0], [0.21, 0.34], [0.29, 0.34], [0.23, 3.98]]
cores=[[[8.19, 7.74], [7.63, 7.73], [7.59, 10.48], [9.65, 10.52], [9.7, 7.81], [8.24, 7.79], [8.24, 7.77], [8.19, 7.77]],[[8.36, 7.62], [9.7, 7.64], [9.72, 6.21], [8.38, 6.18]]]
F=0.45
O=Polygon(outline)
def W(p,t=0.12): return {"path":p,"thickness":t}
walls=[
 W([[1.55,6.08],[15.45,6.08]],0.2),          # wall A
 W([[6.0,6.08],[6.0,10.63]],0.2),            # landing west
 W([[3.6,10.63],[9.83,10.63]],0.2),          # landing/stair top
 W([[9.83,6.08],[9.83,12.75]],0.2),          # east of cores
 W([[1.0,3.75],[9.9,3.75]]),
 W([[9.9,3.75],[12.6,3.75]],0),
 W([[12.6,3.75],[12.6,6.08]],0),
 W([[4.2,0.2],[4.2,3.75]]),
 W([[3.0,3.75],[3.0,6.08]]),
 W([[7.6,3.75],[7.6,6.08]]),
 W([[9.9,3.75],[9.9,6.08]]),
 W([[1.5,9.05],[6.0,9.05]]),
 W([[3.6,9.05],[3.6,12.75]]),
 W([[1.0,12.75],[11.4,12.75]]),
 W([[11.4,12.75],[15.2,12.75]],0),
 W([[4.6,12.75],[4.6,16.3]]),
 W([[8.0,12.75],[8.0,16.35]]),
 W([[11.4,12.75],[11.4,16.4]]),
]
def L(x,y,t,u=None):
    d={"at":[x,y],"type":t}
    if u is not None: d["unit"]=u
    return d
labels=[
 L(2.4,2.0,"bedroom",0), L(8,2,"living",0), L(5.0,4.9,"corridor",0), L(2.4,4.9,"storeroom",0),
 L(8.75,4.9,"bathroom",0), L(11.2,4.9,"kitchen",0), L(3.8,7.6,"bedroom",0),
 L(6.8,8.5,"corridor"),
 L(2.6,11,"bathroom",1), L(4.75,9.8,"bathroom",1), L(6.5,11.7,"corridor",1),
 L(2.6,14.5,"bedroom",1), L(6.3,14.5,"bedroom",1), L(9.7,14.5,"bedroom",1),
 L(13.3,14.5,"kitchen",1), L(12.5,9.5,"living",1),
]
def D(x,y,w=0.8,k="room"): return {"at":[x,y],"width":w,"kind":k}
doors=[D(6.85,6.08,1.0,"entrance"),D(6.85,10.63,1.0,"entrance"),
 D(5.6,3.75,0.9),D(3.6,3.75),D(4.5,6.08),D(3.0,4.9,0.7),D(7.6,4.9),
 D(3.6,11.7),D(4.75,10.63,0.7),D(4.1,12.75),D(6.3,12.75),D(9.0,12.75),D(9.83,11.7,0.9)]
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
# check
inner=O.buffer(-F,join_style=2)
solids=[O.difference(inner)]+[Polygon(c) for c in cores]
zero=[]
for w in walls:
    ls=LineString(w["path"])
    if w["thickness"]>0: solids.append(ls.buffer(w["thickness"]/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.001,cap_style=2))
free=O.difference(unary_union(solids+zero))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for l in labels:
    p=Point(l["at"])
    hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print("LABEL MISS",l); continue
    i=hit[0]
    if i in used: print("DUP",l)
    used.add(i)
    a=polys[i].area; print(l["type"],l.get("unit"),round(a,1))
    tot[l.get("unit")]=tot.get(l.get("unit"),0)+a
print({k:round(v,1) for k,v in tot.items()})
for i,g in enumerate(polys):
    if i not in used and g.area>0.05: print("unlabeled",round(g.area,2),g.representative_point())
for c in cores:
    for w in walls:
        if w["thickness"]>0 and LineString(w["path"]).buffer(w["thickness"]/2,cap_style=2).intersection(Polygon(c)).area>1e-4: print("wall overlaps core",w)
