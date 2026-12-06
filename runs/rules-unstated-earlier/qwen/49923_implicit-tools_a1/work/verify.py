import json, math
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import build
from geom import DATA, OUT, CORES, to_xy, to_st

P=json.load(open('params.json'))
w,l,d=build.make(P)
nets,pub,unl,comps,cl=build.simulate(w,l,d)
cu=unary_union(CORES)
core_types=[]
for c,core in zip(DATA['cores'],CORES):
    core_types.append((c['type'],core))

def comp_at(pt):
    for i,c in enumerate(comps):
        if c.contains(Point(pt)): return i
    return None

def core_at(pt):
    for typ,core in core_types:
        if core.contains(Point(pt)): return typ
    return None

def side_label(pt):
    ci=comp_at(pt)
    if ci is not None: return ('room',)+cl[ci]
    ct=core_at(pt)
    if ct: return ('core',ct)
    return ('none',)

# wall lookup in xy
wls=[]
for path,th in w:
    xy=[to_xy(p) for p in path]
    wls.append((LineString(xy),th,xy))

def find_wall(pt):
    best=None; bd=1e9
    for ls,th,xy in wls:
        dist=ls.distance(Point(pt))
        if dist<bd: bd=dist; best=(ls,th,xy)
    return best,bd

problems=[]
door_edges=[]
for k,(at,width,kind) in enumerate(d):
    p=to_xy(at)
    (ls,th,xy),dist=find_wall(p)
    if dist>0.03:
        problems.append(f"door {k} {at} not on wall (dist {dist:.3f})"); continue
    # tangent
    proj=ls.project(Point(p))
    p0=ls.interpolate(max(0,proj-0.05)); p1=ls.interpolate(min(ls.length,proj+0.05))
    tx,ty=p1.x-p0.x,p1.y-p0.y
    ln=math.hypot(tx,ty); tx,ty=tx/ln,ty/ln
    nx,ny=-ty,tx
    off=th/2+0.08
    a=(p[0]+nx*off,p[1]+ny*off); b=(p[0]-nx*off,p[1]-ny*off)
    la=side_label(a); lb=side_label(b)
    door_edges.append((k,kind,la,lb,at))
    if la[0]=='none' or lb[0]=='none':
        problems.append(f"door {k} {at} side in empty space: {la} {lb}")
    if la==lb:
        problems.append(f"door {k} {at} both sides same: {la}")
    if kind=='entrance':
        ok = (la[0]=='core' and la[1]=='staircase') or (lb[0]=='core' and lb[1]=='staircase') \
             or (la[0]=='room' and la[2] is None) or (lb[0]=='room' and lb[2] is None)
        if not ok: problems.append(f"entrance {k} {at} bad sides {la} {lb}")
        # one side must be a unit room
        if not((la[0]=='room' and la[2] is not None) or (lb[0]=='room' and lb[2] is not None)):
            problems.append(f"entrance {k} {at} no unit side {la} {lb}")

# connectivity per unit via doors
# nodes: component indices; public corridor comps = cl unit None
from collections import defaultdict, deque
adj=defaultdict(set)
for k,kind,la,lb,at in door_edges:
    ia=comp_at(to_xy(at))  # not used
    # find comps of sides
    ca=None; cb=None
    p=to_xy(at)
    (ls,th,xy),_=find_wall(p)
    proj=ls.project(Point(p)); p0=ls.interpolate(max(0,proj-0.05)); p1=ls.interpolate(min(ls.length,proj+0.05))
    tx,ty=p1.x-p0.x,p1.y-p0.y; ln=math.hypot(tx,ty); nx,ny=-ty/ln,tx/ln
    off=th/2+0.08
    ca=comp_at((p[0]+nx*off,p[1]+ny*off)); cb=comp_at((p[0]-nx*off,p[1]-ny*off))
    if ca is not None and cb is not None:
        adj[ca].add(cb); adj[cb].add(ca)
# open-plan (zero-thickness) walls connect spaces without a door
for path,th in w:
    if th!=0: continue
    ls=LineString([to_xy(p) for p in path])
    mid=ls.interpolate(ls.length/2)
    p0=ls.interpolate(max(0,ls.length/2-0.05)); p1=ls.interpolate(min(ls.length,ls.length/2+0.05))
    tx,ty=p1.x-p0.x,p1.y-p0.y; ln=math.hypot(tx,ty) or 1; nx,ny=-ty/ln,tx/ln
    ca=comp_at((mid.x+nx*0.08,mid.y+ny*0.08)); cb=comp_at((mid.x-nx*0.08,mid.y-ny*0.08))
    if ca is not None and cb is not None:
        adj[ca].add(cb); adj[cb].add(ca)
    # entrance to stair core: link unit comp to public corridor virtually (stair connects to corridor via stair door)
# check each unit's comps connected to a comp that has an entrance door
ent_comps=set()
for k,kind,la,lb,at in door_edges:
    if kind=='entrance':
        for side in (la,lb):
            if side[0]=='room' and side[2] is not None:
                # find comp
                p=to_xy(at); (ls,th,xy),_=find_wall(p)
                proj=ls.project(Point(p)); p0=ls.interpolate(max(0,proj-0.05)); p1=ls.interpolate(min(ls.length,proj+0.05))
                tx,ty=p1.x-p0.x,p1.y-p0.y; ln=math.hypot(tx,ty); nx,ny=-ty/ln,tx/ln; off=th/2+0.08
                for q in ((p[0]+nx*off,p[1]+ny*off),(p[0]-nx*off,p[1]-ny*off)):
                    ci=comp_at(q)
                    if ci is not None and cl.get(ci,(None,None))[1]==side[2]:
                        ent_comps.add(ci)
for u in range(6):
    ucomps=[i for i in cl if cl[i][1]==u]
    # BFS from entrance comps of this unit
    start=[i for i in ent_comps if cl.get(i,(None,None))[1]==u]
    seen=set(start); dq=deque(start)
    while dq:
        x=dq.popleft()
        for y in adj[x]:
            if y not in seen and cl.get(y,(None,None))[1]==u:
                seen.add(y); dq.append(y)
    missing=[i for i in ucomps if i not in seen]
    if missing:
        problems.append(f"unit {u} rooms not reachable from entrance: {[cl[i] for i in missing]}")
    if not start:
        problems.append(f"unit {u} has no entrance comp")

# public corridor connected to both stairs (via core doors) - check corridor comps count
pubcomps=[i for i in cl if cl[i][1] is None]
print("public corridor components:",len(pubcomps),"areas",[round(comps[i].area,1) for i in pubcomps])
print("nets",[round(x,1) for x in nets],"pub",round(pub,1))
print("PROBLEMS:" if problems else "ALL DOOR/CONNECTIVITY CHECKS PASSED")
for pr in problems: print("  -",pr)
print("door count",len(d),"entrances",sum(1 for x in d if x[2]=='entrance'))
