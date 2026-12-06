import json, math
import build
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

w,l,d = build.design()
W,L,D = build.to_world_design(w,l,d)
out = {"facade": build.FACADE, "walls": W, "labels": L, "doors": D}
json.dump(out, open("layout.json","w"))
print("wrote layout.json:", len(W),"walls",len(L),"labels",len(D),"doors")

# ---------- independent verification from the file ----------
data = json.load(open("layout.json"))
outline = Polygon(build.INPUT["outline"])
cores = [Polygon(c["polygon"]) for c in build.INPUT["cores"]]
ctypes = [c["type"] for c in build.INPUT["cores"]]
fac = data["facade"]
interior = outline.buffer(-fac)
def band(path,t):
    ls=LineString(path)
    if t==0: return ls.buffer(0.0005)
    return ls.buffer(t/2, cap_style=1 if path[0]==path[-1] else 2, join_style=2)
wu = unary_union([band(x["path"],x["thickness"]) for x in data["walls"]])
free = interior.difference(unary_union([wu]+cores))
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.03]
lab_of={}
for lab in data["labels"]:
    p=Point(lab["at"]); hit=[i for i,g in enumerate(cells) if g.contains(p)]
    assert len(hit)==1, ("label",lab,len(hit))
    assert hit[0] not in lab_of, ("dup",lab)
    lab_of[hit[0]]=lab
# door adjacency
adj={i:set() for i in range(len(cells))}
for dd in data["doors"]:
    p=Point(dd["at"]); best=min(data["walls"],key=lambda x:LineString(x["path"]).distance(p))
    ls=LineString(best["path"]); assert ls.distance(p)<0.12, ("door off wall",dd)
    t=best["thickness"]; frac=ls.project(p); pt=ls.interpolate(frac)
    p1=ls.interpolate(max(0,frac-0.02)); p2=ls.interpolate(min(ls.length,frac+0.02))
    dx=p2.x-p1.x; dy=p2.y-p1.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.18
    a=Point(pt.x+nx*off,pt.y+ny*off); b=Point(pt.x-nx*off,pt.y-ny*off)
    ca=[i for i,g in enumerate(cells) if g.contains(a)]; cb=[i for i,g in enumerate(cells) if g.contains(b)]
    assert ca and cb and ca[0]!=cb[0], ("door no connect",dd)
    adj[ca[0]].add(cb[0]); adj[cb[0]].add(ca[0])
# areas + counts
tot={}; counts={}
for i,g in enumerate(cells):
    lab=lab_of.get(i)
    if not lab: continue
    u=lab.get("unit"); tot[u]=tot.get(u,0)+g.area
    if u is not None:
        counts.setdefault(u,{}).setdefault(lab["type"],0)
        counts[u][lab["type"]]+=1
print("net areas:", {str(k):round(v,2) for k,v in tot.items()})
for prog in build.INPUT["programme"]:
    u=prog["unit_index"]; c=counts[u]
    rooms=c.get("living",0)+c.get("bedroom",0)+0.5*c.get("kitchen",0)
    print(f"unit {u}: net {tot[u]:.2f} (target {prog['net_area']}), rooms {rooms} (target {prog['rooms']}), types {c}")
    assert abs(tot[u]-prog["net_area"])<1.0
    assert rooms==prog["rooms"]
# connectivity from public corridor
pub=[i for i,l in lab_of.items() if l["type"]=="corridor" and l.get("unit") is None]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
missing=[lab_of[i] for i in lab_of if i not in seen]
print("unreachable:", missing)
assert not missing
# core access
for ci,ct in enumerate(ctypes):
    if ct in ("staircase","elevator"):
        assert any(cells[i].distance(cores[ci])<0.05 for i in pub), ct
# cross-unit isolation: remove entrance doors -> units must not connect to each other
adj2={i:set() for i in range(len(cells))}
for dd in data["doors"]:
    if dd["kind"]=="entrance": continue
    p=Point(dd["at"]); best=min(data["walls"],key=lambda x:LineString(x["path"]).distance(p))
    ls=LineString(best["path"]); t=best["thickness"]; frac=ls.project(p); pt=ls.interpolate(frac)
    p1=ls.interpolate(max(0,frac-0.02)); p2=ls.interpolate(min(ls.length,frac+0.02))
    dx=p2.x-p1.x; dy=p2.y-p1.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n; off=t/2+0.18
    a=Point(pt.x+nx*off,pt.y+ny*off); b=Point(pt.x-nx*off,pt.y-ny*off)
    ca=[i for i,g in enumerate(cells) if g.contains(a)]; cb=[i for i,g in enumerate(cells) if g.contains(b)]
    if ca and cb: adj2[ca[0]].add(cb[0]); adj2[cb[0]].add(ca[0])
def comp(start):
    seen={start}; st=[start]
    while st:
        x=st.pop()
        for y in adj2[x]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
u0cells=[i for i,l in lab_of.items() if l.get("unit")==0]
u1cells=[i for i,l in lab_of.items() if l.get("unit")==1]
c0=comp(u0cells[0]); c1=comp(u1cells[0])
assert set(u0cells)<=c0 and set(u1cells)<=c1
assert not (c0 & set(u1cells)), "unit0 connects unit1 without entrance"
assert not (c1 & set(u0cells)), "unit1 connects unit0 without entrance"
assert not (c0 & set(pub)) and not (c1 & set(pub)), "unit touches public corridor without entrance"
print("ALL CHECKS PASSED")
