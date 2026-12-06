from geo import *
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
import numpy as np, json, sys

Lay = json.load(open(sys.argv[1] if len(sys.argv)>1 else "layout.json"))
FAC = Lay["facade"]
usable = OUTLINE.buffer(-FAC)
wallreg = unary_union([LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2)
                       for w in Lay["walls"] if w["thickness"]>0])
zerolines = [LineString(w["path"]) for w in Lay["walls"] if w["thickness"]==0]
space = usable.difference(wallreg).difference(CORE_U)
arr = unary_union([space.boundary]+zerolines)
faces = [g for g in polygonize(arr) if g.area>0.02 and g.intersection(space).area>0.5*g.area]
faces = [g.intersection(space) for g in faces]
faces = [g for g in faces if g.area>0.02]

# assign labels
labels = Lay["labels"]
face_label = {}
unlabeled=[]
for i,f in enumerate(faces):
    hit=None
    for lb in labels:
        if f.covers(Point(lb["at"])):
            hit=lb; break
    if hit is None: unlabeled.append((i,round(f.area,2),f.centroid.coords[0]))
    else: face_label[i]=hit
# seeds not landing
badseeds=[lb for lb in labels if not any(f.covers(Point(lb["at"])) for f in faces)]

# areas per unit
from collections import defaultdict
net=defaultdict(float); rooms=defaultdict(list)
for i,lb in face_label.items():
    if "unit" in lb:
        net[lb["unit"]]+=faces[i].area
        rooms[lb["unit"]].append((lb["type"],round(faces[i].area,1)))
pub = sum(faces[i].area for i,lb in face_label.items() if lb["type"]=="corridor" and "unit" not in lb)

# coverage
facband = OUTLINE.difference(usable).area
covered = sum(faces[i].area for i in face_label) + wallreg.intersection(usable).area + CORE_U.intersection(usable).area + facband
print("faces",len(faces),"unlabeled",len(unlabeled),"badseeds",len(badseeds))
for u in unlabeled[:20]: print("  UNLAB",u)
for b in badseeds[:20]: print("  BADSEED",b)
print("public corridor area",round(pub,1))
prog={p["unit_index"]:p for p in INPUT["programme"]}
for u in sorted(net):
    cnt=sum(1 for t,_ in rooms[u] if t in("living","bedroom"))+0.5*sum(1 for t,_ in rooms[u] if t=="kitchen")
    tgt=prog[u]["net_area"]; tr=prog[u]["rooms"]
    print(f"unit {u}: net {net[u]:6.1f} target {tgt} dev {100*(net[u]-tgt)/tgt:+5.1f}%  rooms {cnt} target {tr}  {rooms[u]}")
print("coverage %", round(100*covered/OUTLINE.area,2))

# connectivity graph
adj=defaultdict(set)
# open (zero-line) adjacency: faces sharing boundary along zero lines
for zl in zerolines:
    for i in range(len(faces)):
        for j in range(i+1,len(faces)):
            if faces[i].distance(zl)<1e-6 and faces[j].distance(zl)<1e-6:
                adj[i].add(j); adj[j].add(i)
# door adjacency
def wall_dir(pt):
    best=None;bd=1e9
    for w in Lay["walls"]:
        ls=LineString(w["path"]); d=ls.distance(Point(pt))
        if d<bd: bd=d;best=w
    if best is None: return None
    ls=LineString(best["path"])
    # nearest segment direction
    coords=list(ls.coords); bd2=1e9;dirv=None
    for a,b in zip(coords[:-1],coords[1:]):
        seg=LineString([a,b]); dd=seg.distance(Point(pt))
        if dd<bd2: bd2=dd; v=np.array(b)-np.array(a); dirv=v/np.linalg.norm(v)
    return dirv, best["thickness"]
for dr in Lay["doors"]:
    pt=np.array(dr["at"]); wd=wall_dir(pt)
    if wd is None: continue
    dirv,th=wd; n=np.array([-dirv[1],dirv[0]])
    off=th/2+0.06
    pa=Point(pt+n*off); pb=Point(pt-n*off)
    fa=[i for i,f in enumerate(faces) if f.covers(pa)]
    fb=[i for i,f in enumerate(faces) if f.covers(pb)]
    if fa and fb:
        adj[fa[0]].add(fb[0]); adj[fb[0]].add(fa[0])
    else:
        print("  DOOR not between faces",dr["at"],dr["kind"],bool(fa),bool(fb))
# check each unit connected to public corridor via entrance
pubfaces=[i for i,lb in face_label.items() if lb["type"]=="corridor" and "unit" not in lb]
def reach(start,allowed):
    seen={start};st=[start]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen and y in allowed: seen.add(y);st.append(y)
    return seen
for u in sorted(net):
    uf=[i for i,lb in face_label.items() if lb.get("unit")==u]
    allowed=set(uf)|set(pubfaces)
    # start from a public face, see if all unit faces reached
    ok=all(any(r in reach(p,allowed) for p in pubfaces) for r in uf)
    if not ok:
        missing=[i for i in uf if not any(i in reach(p,allowed) for p in pubfaces)]
        print(f"  unit {u} DISCONNECTED faces",[(face_label[i]['type'],round(faces[i].area,1)) for i in missing])
print("done")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(11,15))
cmap={0:"#e6194B",1:"#3cb44b",2:"#4363d8",3:"#f58231",4:"#911eb4",5:"#42d4f4"}
for i,f in enumerate(faces):
    lb=face_label.get(i)
    if lb is None: col="#cccccc"
    elif "unit" in lb: col=cmap[lb["unit"]]
    else: col="#ffe119"
    geoms=list(f.geoms) if f.geom_type=="MultiPolygon" else [f]
    for g in geoms:
        x,y=g.exterior.xy; ax.fill(x,y,color=col,alpha=0.5); ax.plot(x,y,color="k",lw=0.4)
    if lb: ax.text(*f.centroid.coords[0], lb["type"][:3]+str(lb.get("unit","")), fontsize=6, ha="center")
for w in Lay["walls"]:
    p=np.array(w["path"]); ax.plot(p[:,0],p[:,1],color="k",lw=max(0.5,w["thickness"]*4))
for c in CORES:
    x,y=c.exterior.xy; ax.fill(x,y,color="red",alpha=0.6)
for dr in Lay["doors"]:
    ax.plot(*dr["at"],"o",color="blue",ms=3)
x,y=OUTLINE.exterior.xy; ax.plot(x,y,color="k",lw=2)
ax.set_aspect("equal"); fig.savefig("layout.png",dpi=110,bbox_inches="tight")
print("saved layout.png")
