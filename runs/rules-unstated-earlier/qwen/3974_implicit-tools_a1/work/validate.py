import json, math, collections
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

obj=json.load(open("layout.json"))
OUTLINE=[[4.69,6.87],[4.28,10.41],[5.12,10.51],[4.98,11.75],[4.25,11.67],[1.31,11.33],[1.29,11.47],[0.45,11.37],[0.4,11.8],[0.0,15.22],[0.87,15.32],[0.87,15.33],[0.83,15.68],[0.84,15.68],[0.78,16.28],[0.24,21.01],[0.25,21.01],[0.21,21.31],[3.87,21.74],[3.88,21.64],[4.84,21.75],[5.56,21.84],[6.81,21.98],[12.08,22.6],[12.1,22.43],[12.11,22.43],[13.17,13.31],[13.38,11.54],[17.01,11.96],[17.01,11.94],[17.02,11.95],[18.22,1.66],[18.2,1.66],[18.24,1.39],[6.32,0.0],[6.28,0.35],[6.3,0.35],[5.53,6.97]]
CORES=[[[8.05,10.91],[7.91,12.15],[7.77,13.41],[12.73,13.99],[13.02,11.5],[12.99,11.49]],
       [[5.95,21.62],[6.02,20.99],[5.84,20.97],[5.77,21.59]],
       [[12.3,2.62],[12.4,2.63],[12.58,1.09],[12.48,1.08]]]
POLY=Polygon(OUTLINE); CU=unary_union([Polygon(c) for c in CORES])
F=obj["facade"]
inner=POLY.buffer(-F,join_style=2)
base=inner.difference(CU)
wp=[LineString(w["path"]).buffer(w["thickness"]/2,cap_style=2,join_style=2) for w in obj["walls"] if w["thickness"]>0]
wu=unary_union(wp)
free=base.difference(wu)
cs=[c for c in (free.geoms if isinstance(free,MultiPolygon) else [free]) if c.area>0.05]
assign={}
for lb in obj["labels"]:
    p=Point(lb["at"]); f=None
    for i,c in enumerate(cs):
        if c.contains(p): f=i;break
    assert f is not None, ("label missing",lb)
    assert f not in assign, ("dup",lb,assign[f])
    assign[f]=(lb["type"],lb.get("unit"),lb["at"])
ua=collections.defaultdict(float); pub=0; unused=0
facaderegion=POLY.difference(inner)
for i,c in enumerate(cs):
    if i in assign:
        ty,u,p=assign[i]
        if u is None: pub+=c.area
        else: ua[u]+=c.area
        if ty in ("living","bedroom"):
            assert c.buffer(0.03).intersection(facaderegion).area>0.05, ("no window",ty,u,p)
    else:
        unused+=c.area; print("UNUSED",c.area,tuple(round(x,2) for x in c.centroid.coords[0]))
print("components",len(cs),"labels",len(obj["labels"]))
print("UNIT0 %.2f/103  UNIT1 %.2f/92  public %.2f  unused %.2f"%(ua[0],ua[1],pub,unused))
# room counts
cnt=collections.defaultdict(lambda:collections.defaultdict(int))
for ty,u,p in assign.values():
    if u is not None: cnt[u][ty]+=1
for u in (0,1):
    rooms=cnt[u]["living"]+cnt[u]["bedroom"]+0.5*cnt[u]["kitchen"]
    print("unit",u,"rooms=",rooms,dict(cnt[u]))
# doors on walls + reachability
def ddir(p):
    bd=1e9;bd_=None;bt=None
    for w in obj["walls"]:
        if w["thickness"]<=0:continue
        ls=LineString(w["path"]);d=ls.distance(Point(p))
        if d<bd:
            bd=d;bt=w["thickness"];pr=ls.project(Point(p));co=list(ls.coords);acc=0
            for i in range(len(co)-1):
                seg=LineString([co[i],co[i+1]])
                if acc+seg.length>=pr-1e-9:
                    dx=co[i+1][0]-co[i][0];dy=co[i+1][1]-co[i][1];ln=math.hypot(dx,dy);bd_=(dx/ln,dy/ln);break
                acc+=seg.length
    return bd,bd_,bt
adj=collections.defaultdict(set);corelink=[]
for d in obj["doors"]:
    p=d["at"];bd,dr,bt=ddir(p)
    assert bd<0.15, ("door off wall",p,bd)
    dx,dy=dr;nx,ny=-dy,dx;off=bt/2+0.06
    a=Point(p[0]+nx*off,p[1]+ny*off);b=Point(p[0]-nx*off,p[1]-ny*off)
    ca=cb=None
    for i,c in enumerate(cs):
        if c.contains(a):ca=i
        if c.contains(b):cb=i
    if ca is None or cb is None: corelink.append(ca if cb is None else cb);continue
    assert ca!=cb, ("door same side",p)
    adj[ca].add(cb);adj[cb].add(ca)
pubc=[i for i,(ty,u,p) in assign.items() if u is None]
for c in corelink:
    if c is not None:
        for pc in pubc: adj[c].add(pc);adj[pc].add(c)
seen=set(pubc);st=list(pubc)
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen:seen.add(y);st.append(y)
for i,(ty,u,p) in assign.items():
    assert i in seen, ("unreachable",ty,u,p)
# cores kept clear: no room intersects core interior
for i,c in enumerate(cs):
    assert c.intersection(CU).area<0.01, ("room overlaps core",i)
print("ALL CHECKS PASSED")
