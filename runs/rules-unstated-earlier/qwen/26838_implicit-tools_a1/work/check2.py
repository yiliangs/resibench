import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geom import outline, core, to_uv

out=json.load(open("/home/agent/work/layout.json"))
F=out["facade"]
plate=Polygon(outline); interior=plate.buffer(-F,join_style=2)
solids=[Polygon(core)]
for w in out["walls"]:
    if w["thickness"]>0:
        solids.append(LineString(w["path"]).buffer(w["thickness"]/2,cap_style=2,join_style=2))
free=interior.difference(unary_union(solids))
polys=[g for g in (free.geoms if free.geom_type=="MultiPolygon" else [free]) if g.area>1e-4]
# assign labels
rooms=[]
for p in polys:
    labs=[l for l in out["labels"] if p.contains(Point(l["at"]))]
    if len(labs)==1: rooms.append((p,labs[0]))
def find(pt):
    for i,(p,l) in enumerate(rooms):
        if p.contains(pt): return i
    return None
# door adjacency
edges=set()
for d in out["doors"]:
    at=Point(d["at"]); w=d["width"]
    # find wall containing door
    best=None
    for wl in out["walls"]:
        ls=LineString(wl["path"])
        if ls.distance(at)<0.03:
            best=wl; break
    if best is None:
        print("door off wall",d); continue
    ls=LineString(best["path"])
    # tangent at nearest point
    frac=ls.project(at); p0=ls.interpolate(max(0,frac-0.05)); p1=ls.interpolate(min(ls.length,frac+0.05))
    tx,ty=p1.x-p0.x,p1.y-p0.y; n=math.hypot(tx,ty); nx,ny=-ty/n,tx/n
    off=best["thickness"]/2+0.03
    a=find(Point(at.x+nx*off,at.y+ny*off)); b=find(Point(at.x-nx*off,at.y-ny*off))
    if a is None or b is None:
        print("door side missing",d["kind"],a,b,"at uv",tuple(round(x,2) for x in to_uv((at.x,at.y))))
        continue
    edges.add((min(a,b),max(a,b)))
    if d["kind"]=="entrance":
        ta=rooms[a][1].get("unit"); tb=rooms[b][1].get("unit")
        if not ((ta is None)^(tb is None)):
            print("entrance not unit<->public:",d,ta,tb)
# connectivity from public corridor
import collections
adj=collections.defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
pub=[i for i,(p,l) in enumerate(rooms) if l.get("unit") is None]
seen=set(pub); stack=list(pub)
while stack:
    x=stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)
print("rooms total",len(rooms),"reachable from public",len(seen))
for i,(p,l) in enumerate(rooms):
    if i not in seen:
        print("  UNREACHABLE:",l["type"],l.get("unit"),"uv",tuple(round(x,2) for x in to_uv((p.centroid.x,p.centroid.y))))
# daylight: living/bedroom/kitchen must touch facade band boundary (interior boundary)
boundary=interior.boundary
for p,l in rooms:
    if l["type"] in ("living","bedroom","kitchen"):
        if p.distance(plate.boundary) >= F+0.06:
            print("  NO DAYLIGHT:",l["type"],l.get("unit"))
print("check done")
