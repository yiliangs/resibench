import json, numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import layout_gen as g
from geom import *
import doors as dd

labels,faces,info,solids=g.assign_labels(g.walls)
face_of={hit[0]:f for f,(hit,a,loc) in zip(faces,info) if hit}
print("== room sizes / min width ==")
for rid,u,t,rects in g.ROOMS:
    if u is None: continue
    f=face_of.get(rid)
    if f is None: print("NO FACE",rid); continue
    # min width estimate: largest inscribed circle via negative buffer
    w=0.0
    for r in np.arange(0.1,3.0,0.05):
        if f.buffer(-r).area>0.05: w=2*r
        else: break
    print(f"u{u} {t:9s} {rid:5s} area {f.area:6.2f} minwidth~{w:.2f}")
print("== public ==")
for f,(hit,a,loc) in zip(faces,info):
    if hit is None or hit[1] is None:
        print("pub area",round(a,2))
        for r in np.arange(0.1,2.0,0.05):
            if f.buffer(-r).area>0.05: w=2*r
            else: break
        print("pub minwidth~",round(w,2))

print("== circulation ==")
adj={}
for d in dd.doors:
    r1,r2=d["_pair"]
    adj.setdefault(r1,set()).add(r2); adj.setdefault(r2,set()).add(r1)
# open pairs
for a,b in g.OPEN:
    adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
for u in range(6):
    ent=f"{u}ha"
    seen={ent}; stack=[ent]
    while stack:
        x=stack.pop()
        for y in adj.get(x,()):
            if y not in seen and (y.startswith(f"{u}") or y==ent): seen.add(y); stack.append(y)
    rooms=[rid for rid,uu,t,rr in g.ROOMS if uu==u]
    miss=[r for r in rooms if r not in seen]
    print("unit",u,"reachable",len(seen & set(rooms)),"/",len(rooms),"missing",miss)

print("== stair doors on ring ==")
for d in dd.doors:
    if d["_pair"][1].startswith("stair"):
        p=Point(d["at"])
        on=False
        for w in g.walls:
            if w["thickness"]==0.2 and len(w["path"])>3:
                ls=LineString(w["path"])
                if ls.distance(p)<0.02: on=True
        print(d["_local"], "on ring:",on)
print("== wall thickness max ==", max(w["thickness"] for w in g.walls), "facade",FACADE)
