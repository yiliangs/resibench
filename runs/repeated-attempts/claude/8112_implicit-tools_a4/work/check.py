import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geo import *
exec(open(sys.argv[1]).read())
# global conversion
out={"facade":F,"walls":[],"labels":[],"doors":[]}
for pts,t in walls: out["walls"].append({"path":[list(toG(p)) for p in pts],"thickness":t})
for p,typ,u in labels:
    d={"at":list(toG(p)),"type":typ}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for p,w,k in doors: out["doors"].append({"at":list(toG(p)),"width":w,"kind":k})
json.dump(out,open('layout.json','w'))
# simulate
outline=Polygon(O)
band=outline.difference(outline.buffer(-F,join_style=2))
solids=[band]+[Polygon(c) for c in (C1,C2)]
lines=[outline.exterior]
for w in out["walls"]:
    ls=LineString(w["path"])
    if w["thickness"]>0: solids.append(ls.buffer(w["thickness"]/2,cap_style=2,join_style=2))
    lines.append(ls)
# faces: partition outline by wall centrelines, then subtract solids
S=unary_union(solids)
free=outline.difference(S)
zero=[LineString(w["path"]) for w in out["walls"] if w["thickness"]==0]
# split free by zero lines
from shapely.ops import split
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
if zero:
    zl=unary_union([z.buffer(0.001) for z in zero])
    pieces=[]
    g=free.difference(zl)
    pieces=list(g.geoms) if g.geom_type=='MultiPolygon' else [g]
units={}
used=set()
for l in out["labels"]:
    pt=Point(l["at"])
    hit=[i for i,p in enumerate(pieces) if p.contains(pt)]
    if not hit: print("LABEL IN WALL",l); continue
    i=hit[0]
    if i in used: print("DUP label",l)
    used.add(i)
    a=pieces[i].area
    print(f'{l.get("unit","-")} {l["type"]:10s} {a:6.2f}')
    if "unit" in l: units[l["unit"]]=units.get(l["unit"],0)+a
for i,p in enumerate(pieces):
    if i not in used and p.area>0.05: print("UNUSED",round(p.area,2),[toL(c) for c in list(p.representative_point().coords)])
tgt={0:54,1:45,2:53,3:54,4:53,5:44}
for u in sorted(units): print(u, round(units[u],1), tgt[u], f'{(units[u]/tgt[u]-1)*100:+.1f}%')
# door check
lab={}
for l in out["labels"]:
    pt=Point(l["at"])
    for i,p in enumerate(pieces):
        if p.contains(pt): lab[i]=(l["type"],l.get("unit"))
import math
for d in out["doors"]:
    pt=Point(d["at"])
    ws=[w for w in out["walls"] if LineString(w["path"]).distance(pt)<0.02 and w["thickness"]>0]
    if not ws: print("door not in wall",d); continue
    ls=LineString(ws[0]["path"]); 
    # direction
    pr=ls.project(pt); a=ls.interpolate(max(pr-0.05,0)); b=ls.interpolate(min(pr+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    res=[]
    for sgn in (1,-1):
        q=Point(pt.x-sgn*dy*0.4, pt.y+sgn*dx*0.4)
        hit=[lab.get(i,'?') for i,p in enumerate(pieces) if p.contains(q)]
        res.append(hit)
    # span check: door ends inside free space on both sides
    ok=True
    for t in (-d["width"]/2+0.02, d["width"]/2-0.02):
        for sgn in (1,-1):
            q=Point(pt.x+dx*t-sgn*dy*0.3, pt.y+dy*t+sgn*dx*0.3)
            if S.contains(q): ok=False
    print(d["kind"], d["width"], toL(d["at"]), res, "" if ok else "BLOCKED")
