import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import OUTLINE, STAIR, LIFT

d=json.load(open("layout.json"))
FAC=d["facade"]
outline=Polygon(OUTLINE); stair=Polygon(STAIR); lift=Polygon(LIFT)
# check 2 decimals
for w in d["walls"]:
    for x,y in w["path"]:
        assert round(x,2)==x and round(y,2)==y, ("coord",x,y)
def band(w):
    t=w["thickness"]; p=w["path"]
    return LineString(p).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(p).buffer(0.001)
fac=outline.difference(outline.buffer(-FAC))
solid=unary_union([fac]+[band(w) for w in d["walls"]]+[stair,lift])
free=outline.difference(solid)
rooms=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
def find(pt):
    q=Point(pt)
    for r in rooms:
        if r.contains(q): return r
    return None
# labels
ua={}; room_of=[]; ok=True
seen_rooms={}
for lab in d["labels"]:
    r=find(lab["at"])
    if r is None:
        print("LABEL IN WALL/VOID:",lab); ok=False; room_of.append(None); continue
    if id(r) in seen_rooms:
        print("DUPLICATE LABEL IN SAME ROOM:",lab,seen_rooms[id(r)]); ok=False
    seen_rooms[id(r)]=lab
    room_of.append(r)
    u=lab.get("unit")
    if u is not None: ua[u]=ua.get(u,0)+r.area
    print(f'{lab["type"]:10s} u={u} {r.area:6.2f}')
print("UNIT AREAS",{k:round(v,2) for k,v in ua.items()},"target 0:126 1:106")
for u,tgt in [(0,126),(1,106)]:
    dev=abs(ua[u]-tgt)/tgt*100
    print(f"unit{u} deviation {dev:.2f}%")
# room count check (swiss): living+bedroom=1, kitchen=0.5
for u in (0,1):
    cnt=sum(1 for l in d["labels"] if l.get("unit")==u and l["type"] in("living","bedroom"))
    cnt+=0.5*sum(1 for l in d["labels"] if l.get("unit")==u and l["type"]=="kitchen")
    print("unit",u,"room count",cnt)
# connectivity
def room_at(p):
    q=Point(p)
    for r in rooms:
        if r.contains(q): return r
    return None
edges=set()
def link(a,b):
    if a is not None and b is not None and a is not b:
        edges.add((min(id(a),id(b)),max(id(a),id(b))))
for dr in d["doors"]:
    p=dr["at"]; best=None; bd=1e9
    for w in d["walls"]:
        ls=LineString(w["path"]); dd=ls.distance(Point(p))
        if dd<bd: bd=dd; best=w
    path=best["path"]; t=best["thickness"]
    ls=LineString(path); pr=ls.interpolate(ls.project(Point(p)))
    seg=None
    for a,b in zip(path[:-1],path[1:]):
        if LineString([a,b]).distance(pr)<0.06: seg=(a,b); break
    if seg is None: seg=(path[0],path[1])
    (ax,ay),(bx,by)=seg; tx,ty=bx-ax,by-ay; ln=math.hypot(tx,ty); nx,ny=-ty/ln,tx/ln
    off=t/2+0.15 if t>0 else 0.15
    link(room_at((p[0]+nx*off,p[1]+ny*off)),room_at((p[0]-nx*off,p[1]-ny*off)))
for w in d["walls"]:
    if w["thickness"]==0:
        p=w["path"]
        for a,b in zip(p[:-1],p[1:]):
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; tx,ty=b[0]-a[0],b[1]-a[1]; ln=math.hypot(tx,ty); nx,ny=-ty/ln,tx/ln
            link(room_at((mx+nx*0.1,my+ny*0.1)),room_at((mx-nx*0.1,my-ny*0.1)))
id2i={id(r):i for i,r in enumerate(room_of) if r is not None}
adj={i:set() for i in range(len(room_of))}
for a,b in edges:
    if a in id2i and b in id2i:
        adj[id2i[a]].add(id2i[b]); adj[id2i[b]].add(id2i[a])
def comp(s):
    seen={s}; st=[s]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
for u in (0,1):
    idx=[i for i,l in enumerate(d["labels"]) if l.get("unit")==u]
    rem=set(idx); comps=[]
    while rem:
        c=comp(next(iter(rem)))&rem; comps.append(c); rem-=c
    print("unit",u,"components",len(comps),[[d["labels"][i]["type"] for i in c] for c in comps])
    if len(comps)!=1: ok=False
# entrance doors connect unit corridor to public corridor
pc=[i for i,l in enumerate(d["labels"]) if l["type"]=="corridor" and "unit" not in l][0]
print("public corridor links:",[d["labels"][j]["type"]+str(d["labels"][j].get("unit")) for j in adj[pc]])
# core demising: sample around core edges, ensure a wall band separates core from any unit room
print("VALID" if ok else "ISSUES FOUND")
