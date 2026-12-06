import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import get_parts
import design as D

def r2(p):
    return [round(p[0],2), round(p[1],2)]

out = {"facade": D.FACADE, "walls": [], "labels": [], "doors": []}
for path, t in D.WALLS:
    out["walls"].append({"path": [r2(D.to_xy(p)) for p in path], "thickness": t})
for at, typ, unit in D.LABELS:
    lab = {"at": r2(D.to_xy(at)), "type": typ}
    if unit is not None: lab["unit"] = unit
    out["labels"].append(lab)
for at, w, kind in D.DOORS:
    out["doors"].append({"at": r2(D.to_xy(at)), "width": w, "kind": kind})

with open("/home/agent/work/layout.json","w") as f:
    json.dump(out, f)

# ---- independent re-verification in xy from the written file ----
data = json.load(open("/home/agent/work/layout.json"))
outline = Polygon(D.OUTLINE)
cores = [Polygon(p) for _,p in D.CORES]
fac = data["facade"]
interior = outline.buffer(-fac, join_style=2)
band = outline.difference(interior)
polys, lines = [], []
for w in data["walls"]:
    ls = LineString(w["path"])
    if w["thickness"] == 0: lines.append(ls)
    else: polys.append(ls.buffer(w["thickness"]/2, cap_style=2, join_style=2))
rem = interior.difference(unary_union(polys + cores))
pieces = [g for g in get_parts(rem) if isinstance(g, Polygon)]
spaces = []
for pc in pieces:
    lns = [ln for ln in lines if ln.intersects(pc)]
    if not lns: spaces.append(pc); continue
    for f in polygonize(unary_union([pc.boundary]+lns)):
        if pc.covers(f.representative_point()): spaces.append(f)
spaces = [s for s in spaces if s.area > 0.05]

def find(pt):
    p = Point(pt)
    for s in spaces:
        if s.covers(p): return s
    return None

labelled = []
problems = []
for s in spaces:
    lab = None
    for L in data["labels"]:
        if s.covers(Point(L["at"])): lab = L; break
    if lab is None:
        problems.append(("UNLABELLED", round(s.area,3)))
    else: labelled.append((s, lab))
for L in data["labels"]:
    if find(L["at"]) is None: problems.append(("LABEL IN WALL", L))
tot = {}
for s,L in labelled:
    u = L.get("unit")
    if u is not None: tot[u] = tot.get(u,0)+s.area
print("xy nets:", {k: round(v,2) for k,v in tot.items()})
for s,L in labelled:
    print(f"  {L['type']:10s} u={L.get('unit')} {s.area:6.2f}")

def name(s):
    for s2,L in labelled:
        if s2 is s: return f"{L['type']}{L.get('unit','')}"
    return "???"

for dr in data["doors"]:
    at = dr["at"]; p = Point(at); best=None
    for w in data["walls"]:
        ls = LineString(w["path"])
        if ls.distance(p) <= max(w["thickness"]/2,0.001)+0.02: best=(w,ls); break
    if best is None: problems.append(("DOOR OFF WALL", dr)); continue
    w,ls = best
    pr = ls.project(p); eps=0.05
    p1 = ls.interpolate(max(pr-eps,0)); p2 = ls.interpolate(min(pr+eps,ls.length))
    dx,dy = p2.x-p1.x, p2.y-p1.y; L2=math.hypot(dx,dy); dx,dy=dx/L2,dy/L2
    n=(-dy,dx); off=max(w["thickness"]/2,0)+0.06
    sa=find((at[0]+n[0]*off,at[1]+n[1]*off)); sb=find((at[0]-n[0]*off,at[1]-n[1]*off))
    ok=True
    for sg in (1,-1):
        e=(at[0]+dx*sg*dr["width"]/2, at[1]+dy*sg*dr["width"]/2)
        for s2 in (1,-1):
            q=(e[0]+n[0]*s2*off, e[1]+n[1]*s2*off)
            s=find(q)
            if s is not sa and s is not sb: ok=False
    print(f"  door {dr['kind']:8s} {name(sa)} <-> {name(sb)} {'OK' if ok else 'BLOCKED'}")
    if not ok: problems.append(("DOOR BLOCKED", dr))

# wall endpoints inside facade band or on another wall/core
for w in data["walls"]:
    ls = LineString(w["path"])
    for e in (ls.coords[0], ls.coords[-1]):
        p = Point(e)
        if band.covers(p) or any(c.covers(p) for c in cores): continue
        on = False
        for w2 in data["walls"]:
            if w2 is w: continue
            ls2 = LineString(w2["path"])
            if ls2.distance(p) <= w2["thickness"]/2 + 0.011: on=True; break
        if not on: problems.append(("WALL END DANGLING", e, w["path"]))

# leaks / reachability
import collections
idx={id(s):i for i,(s,_) in enumerate(labelled)}
adj=collections.defaultdict(set)
for i in range(len(labelled)):
    for j in range(i+1,len(labelled)):
        si,li=labelled[i]; sj,lj=labelled[j]
        sh=si.boundary.intersection(sj.boundary).length
        if sh>0.1:
            if li.get("unit")!=lj.get("unit"): problems.append(("LEAK",li,lj,round(sh,2)))
            adj[i].add(j); adj[j].add(i)
for dr in data["doors"]:
    at=dr["at"]; p=Point(at)
    for w in data["walls"]:
        ls=LineString(w["path"])
        if ls.distance(p)<=max(w["thickness"]/2,0.001)+0.02:
            pr=ls.project(p); eps=0.05
            p1=ls.interpolate(max(pr-eps,0)); p2=ls.interpolate(min(pr+eps,ls.length))
            dx,dy=p2.x-p1.x,p2.y-p1.y; L2=math.hypot(dx,dy); n=(-dy/L2,dx/L2)
            off=max(w["thickness"]/2,0)+0.06
            sa=find((at[0]+n[0]*off,at[1]+n[1]*off)); sb=find((at[0]-n[0]*off,at[1]-n[1]*off))
            if sa is not None and sb is not None and id(sa) in idx and id(sb) in idx:
                adj[idx[id(sa)]].add(idx[id(sb)]); adj[idx[id(sb)]].add(idx[id(sa)])
            break
start=next(i for i,(s,L) in enumerate(labelled) if L["type"]=="corridor" and "unit" not in L)
seen={start}; q=[start]
while q:
    x=q.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); q.append(y)
for i,(s,L) in enumerate(labelled):
    if i not in seen: problems.append(("UNREACHABLE",L))

print("PROBLEMS:", problems if problems else "none")
