import json, sys
from data import D as DATA
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import shapely
J=json.load(open(sys.argv[1] if len(sys.argv)>1 else "../layout.json"))
O=Polygon(DATA["outline"]); f=J["facade"]
inner=O.buffer(-f,join_style=2)
cores=unary_union([Polygon(c["polygon"]) for c in DATA["cores"]])
wb=[];zl=[]
for wl in J["walls"]:
    ls=LineString(wl["path"])
    if wl["thickness"]>0: wb.append(ls.buffer(wl["thickness"]/2,cap_style=2,join_style=2))
    else: zl.append(ls.buffer(0.0005,cap_style=2))
walls=unary_union(wb)
free=inner.difference(walls).difference(cores).difference(unary_union(zl) if zl else Polygon())
polys=list(free.geoms) if free.geom_type=="MultiPolygon" else [free]
units={}
used=set(); rooms=[]
for lb in J["labels"]:
    p=Point(lb["at"])
    if walls.contains(p) or not inner.contains(p): print("LABEL IN WALL/OUT",lb)
    hit=[i for i,q in enumerate(polys) if q.contains(p)]
    if not hit: print("LABEL NO SPACE",lb); continue
    i=hit[0]
    if i in used: print("DUP LABEL SPACE",lb)
    used.add(i); a=polys[i].area
    rooms.append((lb.get("unit"),lb["type"],round(a,2),polys[i]))
    units.setdefault(lb.get("unit"),[]).append((lb["type"],round(a,1)))
prog={0:100,1:87,2:107,3:81,4:81,5:93}
for u in sorted(units,key=lambda x:(x is None,x)):
    s=sum(a for t,a in units[u])
    print(u, round(s,1), prog.get(u), (round(100*(s/prog[u]-1),1) if u is not None else ""), units[u])
un=[q.area for i,q in enumerate(polys) if i not in used]
print("unlabeled", round(sum(un),2), sorted([round(x,2) for x in un if x>0.05],reverse=True)[:10])
cov=(O.area-sum(un))/O.area; print("coverage",round(cov*100,2))
# doors
allw=[(LineString(w["path"]),w["thickness"]) for w in J["walls"]]
for d in J["doors"]:
    p=Point(d["at"]); dd=min(l.distance(p) for l,t in allw)
    if dd>0.02: print("DOOR off wall",d,dd)
import pickle; pickle.dump([(u,t,a,q.wkt) for u,t,a,q in rooms],open("rooms.pkl","wb"))
# connectivity
import math
cs=[Polygon(c["polygon"]) for c in DATA["cores"] if c["type"]=="staircase"]
def space_at(p):
    for k,(u,t,a,q) in enumerate(rooms):
        if q.buffer(0.02).contains(p): return k
    for c in cs:
        if c.buffer(0.02).contains(p): return "stair"
    return None
G={}
for d in J["doors"]:
    p=Point(d["at"]); best=min(allw,key=lambda lt: lt[0].distance(p)); l,t=best
    # direction of segment nearest
    cs_=list(l.coords); segs=[LineString([cs_[i],cs_[i+1]]) for i in range(len(cs_)-1)]
    sg=min(segs,key=lambda s:s.distance(p)); (x0,y0),(x1,y1)=sg.coords; L_=math.hypot(x1-x0,y1-y0)
    nx,ny=-(y1-y0)/L_,(x1-x0)/L_; off=t/2+0.1
    a=space_at(Point(p.x+nx*off,p.y+ny*off)); b=space_at(Point(p.x-nx*off,p.y-ny*off))
    # door fits in segment?
    tdist=Point(x0,y0).distance(p); 
    if tdist<d["width"]/2 or L_-tdist<d["width"]/2: print("door near seg end",d)
    na=lambda k: k if k in ("stair",None) else (rooms[k][0],rooms[k][1])
    if a is None or b is None or a==b: print("DOOR BAD",d,na(a),na(b))
    G.setdefault(a,set()).add(b); G.setdefault(b,set()).add(a)
    if d["kind"]=="entrance":
        ua=None if a=="stair" else rooms[a][0]; ub=None if b=="stair" else rooms[b][0]
        if not ((ua is None) ^ (ub is None)): print("ENTRANCE not unit<->public",d)
for i in range(len(rooms)):
    for j in range(i+1,len(rooms)):
        if rooms[i][0]==rooms[j][0] and rooms[i][0] is not None and rooms[i][3].distance(rooms[j][3])<0.005:
            G.setdefault(i,set()).add(j); G.setdefault(j,set()).add(i); print("open:",rooms[i][0],rooms[i][1],rooms[j][1])
# public corridors touching stairs
start=set(["stair"])|{k for k,(u,t,a,q) in enumerate(rooms) if u is None}
seen=set(start); st=list(start)
while st:
    x=st.pop()
    for y in G.get(x,()):
        if y not in seen: seen.add(y); st.append(y)
for k,(u,t,a,q) in enumerate(rooms):
    if k not in seen: print("UNREACHABLE",u,t,a)
allc=[Polygon(c["polygon"]) for c in DATA["cores"]]
for u,t,a,q in rooms:
    if u is not None and min(c.distance(q) for c in allc)<0.02: print("UNIT TOUCHES CORE",u,t)
mx=max(w["thickness"] for w in J["walls"]); print("max wall",mx)
for d in J["doors"]:
    p=Point(d["at"]); idx=min(range(len(allw)),key=lambda i: allw[i][0].distance(p)); l,t=allw[idx]
    cs_=list(l.coords); segs=[LineString([cs_[i],cs_[i+1]]) for i in range(len(cs_)-1)]
    sg=min(segs,key=lambda s:s.distance(p)); (x0,y0),(x1,y1)=sg.coords; L_=math.hypot(x1-x0,y1-y0)
    dx,dy=(x1-x0)/L_,(y1-y0)/L_; h=d["width"]/2
    seg=LineString([(p.x-dx*h,p.y-dy*h),(p.x+dx*h,p.y+dy*h)])
    for j,(l2,t2) in enumerate(allw):
        if j==idx: continue
        if t2>0 and l2.buffer(t2/2,cap_style=2).intersects(seg): print("door clash",d,J["walls"][j]["path"])
    if inner.exterior.distance(p)<h+0.02 and not inner.contains(seg): print("door into facade", d)
