import json
from geo import *
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, polygonize
d=json.load(open("layout.json"))
I=P.buffer(-d["facade"],join_style=2)
cores=[[[14.92, 10.14], [8.97, 10.14], [8.98, 12.59], [14.92, 12.59]],[[13.37, 29.41], [13.36, 27.12], [7.42, 27.12], [7.42, 29.55], [13.36, 29.54], [13.36, 29.41]]]
C=unary_union([Polygon(c) for c in cores])
ws=[]
for w in d["walls"]:
    t=w["thickness"]; ls=LineString(w["path"])
    ws.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
WU=unary_union(ws)
free=I.difference(WU).difference(C)
parts=list(free.geoms) if hasattr(free,"geoms") else [free]
tot={}
used=set()
for l in d["labels"]:
    p=Point(l["at"]); hit=[i for i,g in enumerate(parts) if g.contains(p)]
    if len(hit)!=1: print("BAD label",l,hit); continue
    i=hit[0]
    if i in used: print("DUP space",l)
    used.add(i)
    a=parts[i].area; u=l.get("unit","pub")
    tot[u]=tot.get(u,0)+a
    print(u,l["type"],round(a,1))
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print("unlabeled",round(g.area,2),g.representative_point())
print({k:round(v,1) for k,v in tot.items()})
for dr in d["doors"]:
    p=Point(dr["at"])
    if not WU.buffer(0.01).contains(p): print("door off wall",dr)
# door checks + connectivity
import math
def space_at(pt):
    p=Point(pt)
    for i,g in enumerate(parts):
        if g.contains(p): return i
    return None
labof={}
for l in d["labels"]:
    i=space_at(l["at"]); labof[i]=(l.get("unit","pub"),l["type"])
edges=[]
for dr in d["doors"]:
    x,y=dr["at"]; best=None
    for w in d["walls"]:
        ls=LineString(w["path"])
        if ls.distance(Point(x,y))<0.02:
            # direction
            pr=ls.project(Point(x,y)); a=ls.interpolate(max(pr-0.01,0)); b=ls.interpolate(min(pr+0.01,ls.length))
            dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n;dy/=n
            best=(w["thickness"],dx,dy)
    if not best: print("door no wall",dr); continue
    t,dx,dy=best; nx,ny=-dy,dx; off=t/2+0.05
    sides=[]
    for s in (1,-1):
        ids=set()
        for k in (-0.5,0,0.5):
            px=x+dx*k*dr["width"]+s*nx*off; py=y+dy*k*dr["width"]+s*ny*off
            ids.add(space_at((px,py)))
        sides.append(ids)
    ok=all(len(z)==1 and None not in z for z in sides)
    a=list(sides[0])[0]; b=list(sides[1])[0]
    if not ok: print("door problem",dr,sides,[labof.get(i) for z in sides for i in z])
    else:
        edges.append((a,b)); ua,ub=labof.get(a),labof.get(b)
        isent = (ua[0]=='pub')!=(ub[0]=='pub')
        if isent != (dr["kind"]=="entrance"): print("kind mismatch",dr,ua,ub)
        if not isent and ua[0]!=ub[0]: print("door between units",dr,ua,ub)
# zero walls connect
for w in d["walls"]:
    if w["thickness"]==0:
        ls=LineString(w["path"])
        for seg in zip(w["path"][:-1],w["path"][1:]):
            mx,my=(seg[0][0]+seg[1][0])/2,(seg[0][1]+seg[1][1])/2
            dx,dy=seg[1][0]-seg[0][0],seg[1][1]-seg[0][1]; n=math.hypot(dx,dy)
            a=space_at((mx-dy/n*0.05,my+dx/n*0.05)); b=space_at((mx+dy/n*0.05,my-dx/n*0.05))
            edges.append((a,b))
import collections
adj=collections.defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
pubs=[i for i,v in labof.items() if v[0]=='pub']
seen=set(pubs); st=list(pubs)
while st:
    c=st.pop()
    for n in adj[c]:
        if n not in seen: seen.add(n); st.append(n)
for i,v in labof.items():
    if i not in seen: print("unreachable",v,parts[i].representative_point())
# public corridor touches staircase?
for i in pubs:
    print("pub touches core:", parts[i].distance(C)<0.01)
# unit touching core directly
for i,v in labof.items():
    if v[0]!='pub' and parts[i].distance(C)<0.01: print("unit touches core",v)
