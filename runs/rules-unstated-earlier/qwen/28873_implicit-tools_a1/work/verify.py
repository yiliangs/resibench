import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import importlib.util
spec = importlib.util.spec_from_file_location("b", "/home/agent/work/build.py")
# reuse geometry by re-executing build quietly
import io, contextlib
b = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(b)

L = json.load(open("/home/agent/work/layout.json"))
interior, cores, walls = b.interior, b.cores, L["walls"]
solid = unary_union([LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2)
                     for w in walls if w["thickness"]>0])
cuts = unary_union([LineString(w["path"]).buffer(0.001, cap_style=2) for w in walls if w["thickness"]==0])
free = interior.difference(unary_union(cores)).difference(solid).difference(cuts)
polys = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]

def space_of(pt):
    p = Point(pt)
    for i, poly in enumerate(polys):
        if poly.contains(p): return ("room", i)
    for i, c in enumerate(cores):
        if c.buffer(0.12).contains(p): return ("core", i)
    return None

names = {}
for i, poly in enumerate(polys):
    for l in L["labels"]:
        if poly.contains(Point(l["at"])):
            names[i] = (l["type"], l.get("unit"))

adj = {i:set() for i in range(len(polys))}
# open-plan adjacency across zero-thickness walls
for w in walls:
    if w["thickness"]==0:
        ls = LineString(w["path"])
        n = max(2, int(ls.length/0.1))
        for k in range(n+1):
            d = ls.length*k/n
            p = ls.interpolate(d)
            a = ls.interpolate(max(0,d-0.05)); c = ls.interpolate(min(ls.length,d+0.05))
            vx,vy = c.x-a.x, c.y-a.y; nn = math.hypot(vx,vy)
            nx,ny = -vy/nn, vx/nn
            si = space_of((p.x+nx*0.01, p.y+ny*0.01))
            sj = space_of((p.x-nx*0.01, p.y-ny*0.01))
            if si and sj and si[0]=="room" and sj[0]=="room" and si[1]!=sj[1]:
                adj[si[1]].add(sj[1]); adj[sj[1]].add(si[1])

core_nodes = {("core",i) for i in range(len(cores))}
for n in core_nodes: adj[n]=set()

def local_dir(w, pt):
    ls = LineString(w["path"]); d = ls.project(Point(pt))
    a = ls.interpolate(max(0,d-0.05)); c = ls.interpolate(min(ls.length,d+0.05))
    vx, vy = c.x-a.x, c.y-a.y
    n = math.hypot(vx,vy)
    return (-vy/n, vx/n)

for door in L["doors"]:
    pt = door["at"]
    hit = None
    for w in walls:
        if w["thickness"]>0 and LineString(w["path"]).distance(Point(pt))<0.02:
            hit = w; break
    assert hit, door
    nx, ny = local_dir(hit, pt)
    off = hit["thickness"]/2 + 0.12
    s1 = space_of((pt[0]+nx*off, pt[1]+ny*off))
    s2 = space_of((pt[0]-nx*off, pt[1]-ny*off))
    assert s1 and s2, (door, s1, s2)
    def node(s):
        return s[1] if s[0]=="room" else ("core", s[1])
    n1, n2 = node(s1), node(s2)
    adj.setdefault(n1,set()).add(n2); adj.setdefault(n2,set()).add(n1)
    print("door", door["kind"], pt, "->", names.get(s1[1], s1) if s1[0]=="room" else s1, "|",
          names.get(s2[1], s2) if s2[0]=="room" else s2)

# BFS from staircase core (core 0)
start = ("core", 0)
seen = {start}; stack=[start]
while stack:
    n = stack.pop()
    for m in adj.get(n,()):
        if m not in seen:
            seen.add(m); stack.append(m)
unreach = [names[i] for i in range(len(polys)) if i not in seen]
print("unreachable rooms:", unreach)

# entrance door per unit connects unit space to public corridor or core
pub = [i for i in range(len(polys)) if names.get(i)==("corridor",None)]
for u in (0,1):
    ok=False
    for door in L["doors"]:
        if door["kind"]!="entrance": continue
        pt=door["at"]
        for w in walls:
            if w["thickness"]>0 and LineString(w["path"]).distance(Point(pt))<0.02:
                nx,ny=local_dir(w,pt); off=w["thickness"]/2+0.12
                s1=space_of((pt[0]+nx*off,pt[1]+ny*off)); s2=space_of((pt[0]-nx*off,pt[1]-ny*off))
                us={names.get(s[1]) for s in (s1,s2) if s and s[0]=="room"}
                if ("corridor",None) in us and any(t[1]==u for t in us if t): ok=True
    print(f"unit {u} entrance ok:", ok)

# facade contact for habitable rooms
facade_band = interior.boundary
for i,poly in enumerate(polys):
    t,u = names[i]
    if t in ("living","bedroom","kitchen","bathroom"):
        d = poly.distance(b.outline.exterior)
        print(f"unit{u} {t:9s} facade dist {d:.2f}", "OK" if d<0.31 else "NO WINDOW!")

# corridor clear width probe (public west arm)
print("west arm clear width:", 7.42-6.0-0.2)
print("all checks done")
