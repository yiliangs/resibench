import json, sys
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, split
from eval import outline, core

lay = json.load(open(sys.argv[1] if len(sys.argv)>1 else "layout.json"))
fac = lay["facade"]
interior = outline.buffer(-fac, join_style=2)
bands=[]; walls_pos=[]
for w in lay["walls"]:
    if w["thickness"]>0:
        ls=LineString(w["path"]); bands.append(ls.buffer(w["thickness"]/2,cap_style=2,join_style=2)); walls_pos.append((ls,w["thickness"]))
    else:
        walls_pos.append((LineString(w["path"]),0.0))
wu=unary_union(bands)
free=interior.difference(core).difference(wu)
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for w in lay["walls"]:
    if w["thickness"]==0:
        zl=LineString(w["path"]); nxt=[]
        for g in parts:
            try: nxt.extend(split(g,zl).geoms)
            except Exception: nxt.append(g)
        parts=nxt
polys=[g for g in parts if g.area>0.05]

def space_of(pt):
    p=Point(pt)
    for i,g in enumerate(polys):
        if g.contains(p): return i
    return None

# label -> space
lab_space={}
for lab in lay["labels"]:
    s=space_of(lab["at"])
    lab_space[(lab["at"][0],lab["at"][1])]=s
    if s is None: print("LABEL NOT IN ANY SPACE:", lab)

# door connectivity
def wall_dir_at(pt):
    p=Point(pt); best=None; bd=1e9
    for ls,t in walls_pos:
        if t<=0: continue
        d=ls.distance(p)
        if d<bd and d < t/2+0.02:
            bd=d; best=(ls,t)
    if best is None: return None
    ls,t=best
    # nearest segment direction
    coords=list(ls.coords); bd2=1e9; dirv=None
    for a,b in zip(coords[:-1],coords[1:]):
        seg=LineString([a,b]); dd=seg.distance(p)
        if dd<bd2:
            bd2=dd; dx=b[0]-a[0]; dy=b[1]-a[1]; n=(dx*dx+dy*dy)**0.5; dirv=(dx/n,dy/n)
    return dirv,t

# map spaces to unit via labels
space_unit={}
for lab in lay["labels"]:
    s=lab_space[(lab["at"][0],lab["at"][1])]
    if s is None: continue
    space_unit[s]=lab.get("unit","pub")

edges=set()
# open-plan adjacency: same-unit spaces sharing a boundary (zero-thickness separation)
for i in range(len(polys)):
    for j in range(i+1,len(polys)):
        ui=space_unit.get(i); uj=space_unit.get(j)
        if ui is not None and ui==uj and ui!="pub":
            inter=polys[i].intersection(polys[j])
            if inter.length>0.2:
                edges.add((i,j))
for dr in lay["doors"]:
    pt=dr["at"]; wd=wall_dir_at(pt)
    if wd is None:
        print("DOOR NOT ON WALL:", dr); continue
    (dx,dy),t=wd; nx,ny=-dy,dx
    off=t/2+0.06
    a=space_of((pt[0]+nx*off, pt[1]+ny*off))
    b=space_of((pt[0]-nx*off, pt[1]-ny*off))
    if a is None or b is None:
        print("DOOR SIDE MISSING:", dr, a, b); continue
    if a==b:
        print("DOOR SAME SPACE:", dr, a); continue
    edges.add((min(a,b),max(a,b)))
    print("door", dr["kind"], pt, "connects spaces", a, b)

# connectivity per unit
from collections import defaultdict, deque
adj=defaultdict(set)
for a,b in edges:
    adj[a].add(b); adj[b].add(a)
unitspaces=defaultdict(list)
for s,u in space_unit.items(): unitspaces[u].append(s)
for u,ss in unitspaces.items():
    if u=="pub": continue
    seen={ss[0]}; q=deque([ss[0]])
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y in ss and y not in seen: seen.add(y); q.append(y)
    missing=[s for s in ss if s not in seen]
    print("unit",u,"rooms",len(ss),"connected",len(seen),"MISSING",missing)
    # entrance to pub
    ent=[e for e in edges if (e[0] in ss and space_unit.get(e[1])=="pub") or (e[1] in ss and space_unit.get(e[0])=="pub")]
    print("  unit",u,"entrance links to public:",len(ent))

# demising: unit spaces must not touch each other openly (share boundary without wall)
# check core adjacency: unit space touching core boundary
for s,u in space_unit.items():
    if u=="pub": continue
    g=polys[s]
    if g.distance(core) < 0.02 and g.intersection(core.boundary).length>0.1:
        print("UNIT SPACE TOUCHES CORE (needs wall):", u, s)
print("spaces:",len(polys),"doors:",len(lay["doors"]))
