import numpy as np
from shapely.geometry import Point, LineString
import design as D

rooms,res,tot = D.simulate(verbose=False)
# map label->room
lab_room=[]
for (pt,typ,unit) in D.labels:
    q=Point(D.xy(*pt)); r=None
    for rm in rooms:
        if rm.contains(q): r=rm; break
    lab_room.append((pt,typ,unit,r))

# wall centerlines with thickness
wls=[(LineString([D.xy(*p) for p in pts]),th) for pts,th in D.walls]

def door_on_wall(pt):
    q=Point(D.xy(*pt))
    best=None
    for ls,th in wls:
        d=ls.distance(q)
        if d<=th/2+0.02:
            if best is None or d<best[0]: best=(d,ls,th)
    return best

print("=== doors not on any wall ===")
for pt,w,kind in D.doors:
    if door_on_wall(pt) is None:
        print("  FLOAT", pt, kind, [round(z,1) for z in pt])

# for each room, does a door sit on its boundary wall?
print("=== rooms with no door on boundary ===")
for pt,typ,unit,r in lab_room:
    if r is None: 
        print("  MISSING LABEL", pt, typ, unit); continue
    has=False
    for dpt,w,kind in D.doors:
        q=Point(D.xy(*dpt))
        if r.boundary.distance(q) <= 0.20:
            has=True; break
    if not has:
        c=r.representative_point()
        print("  NO DOOR", typ, unit, round(r.area,2), [round(z,1) for z in D.st((c.x,c.y))])

# connectivity graph via doors: find rooms on each side of door
def side_rooms(pt):
    b=door_on_wall(pt)
    if b is None: return []
    d,ls,th=b
    q=Point(D.xy(*pt))
    # tangent
    proj=ls.interpolate(ls.project(q))
    # get direction via nearby interpolation
    p1=ls.interpolate(max(0,ls.project(q)-0.05)); p2=ls.interpolate(min(ls.length,ls.project(q)+0.05))
    tx,ty=p2.x-p1.x,p2.y-p1.y
    n=np.hypot(tx,ty); 
    if n==0: return []
    nx,ny=-ty/n,tx/n
    off=th/2+0.06
    out=[]
    for sgn in (1,-1):
        qq=Point(proj.x+sgn*nx*off, proj.y+sgn*ny*off)
        for rm in rooms:
            if rm.contains(qq): out.append(rm); break
    return out

# assign index to rooms
rid={id(r):i for i,r in enumerate(rooms)}
adj={i:set() for i in range(len(rooms))}
ent=[]
for pt,w,kind in D.doors:
    sr=side_rooms(pt)
    if len(sr)==2:
        a,b=rid[id(sr[0])],rid[id(sr[1])]
        adj[a].add(b); adj[b].add(a)
        if kind=='entrance': ent.append((a,b,pt))
# label room indices
lab_idx=[]
for pt,typ,unit,r in lab_room:
    lab_idx.append((typ,unit,rid[id(r)] if r is not None else None))
public=[i for typ,unit,i in lab_idx if unit is None and i is not None]
print("=== entrance doors ===")
for a,b,pt in ent:
    ta=[(t,u) for t,u,i in lab_idx if i==a]; tb=[(t,u) for t,u,i in lab_idx if i==b]
    print("  ",pt,ta,tb)
# check each unit room reachable from an entrance room within unit
from collections import deque
print("=== unit connectivity ===")
for u in range(4):
    idxs=[i for t,uu,i in lab_idx if uu==u and i is not None]
    # entrance rooms of unit
    starts=set()
    for a,b,pt in ent:
        if a in idxs: starts.add(a)
        if b in idxs: starts.add(b)
    seen=set(starts); dq=deque(starts)
    while dq:
        x=dq.popleft()
        for y in adj[x]:
            if y in idxs and y not in seen:
                seen.add(y); dq.append(y)
    missing=[(t,round(rooms[i].area,1)) for t,uu,i in lab_idx if uu==u and i is not None and i not in seen]
    print(f"  unit{u}: rooms={len(idxs)} reachable={len(seen)} unreachable={missing}")
