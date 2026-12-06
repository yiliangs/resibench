import full, math
from shapely.geometry import Point, LineString
from collections import defaultdict

faces,solid=full.build()
res=full.assign(faces)
# index faces
def face_at(p):
    for i,(g,hit) in enumerate(res):
        if g.contains(Point(p)): return i
    return None

# wall segments for direction lookup
segs=[]
for path,t in full.WALLS:
    if t<=0: continue
    for a,b in zip(path[:-1],path[1:]):
        segs.append((a,b,t))

def wall_dir(p):
    best=None;bd=1e9
    for a,b,t in segs:
        ls=LineString([a,b]); d=ls.distance(Point(p))
        if d<bd: bd=d;best=(a,b)
    a,b=best; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
    return (-dy/L,dx/L),bd  # perpendicular

adj=defaultdict(set)
door_info=[]
for (u,v,wd,kind) in full.DOORS:
    (nx,ny),d=wall_dir((u,v))
    p1=(u+nx*0.25,v+ny*0.25); p2=(u-nx*0.25,v-ny*0.25)
    f1=face_at(p1); f2=face_at(p2)
    door_info.append((u,v,kind,round(d,3),f1,f2))
    if f1 is not None and f2 is not None:
        adj[f1].add(f2); adj[f2].add(f1)

def desc(i):
    if i is None: return 'None'
    g,hit=res[i]
    return f"{hit[1]}:{hit[0]}" if hit else 'UNUSED'

print("DOORS (u,v,kind,walldist,f1,f2):")
for u,v,kind,d,f1,f2 in door_info:
    print(f"  ({u},{v}) {kind:8s} d={d} {desc(f1)} <-> {desc(f2)}")

# per-unit connectivity & circulation
print("\nUNIT GRAPH CHECK:")
for unit in range(4):
    idxs=[i for i,(g,h) in enumerate(res) if h and h[1]==unit]
    # entrance
    ent=[(u,v) for (u,v,kind,d,f1,f2) in door_info if kind=='entrance' and (desc(f1).startswith(f'{unit}:') or desc(f2).startswith(f'{unit}:'))]
    print(f"unit {unit}: entrances={ent}")
    # public rooms
    public={'living','dining','corridor'}
    # BFS from entry room through public rooms
    entry_rooms=set()
    for (u,v,kind,d,f1,f2) in door_info:
        if kind=='entrance':
            for f in (f1,f2):
                if f is not None and res[f][1] and res[f][1][1]==unit:
                    entry_rooms.add(f)
    # reachability through public-only
    seen=set(entry_rooms); stack=list(entry_rooms)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in seen: continue
            h=res[y][1]
            if h and h[1]==unit and h[0] in public:
                seen.add(y); stack.append(y)
    # also allow bath via bedroom exception later; check each room reached
    for i in idxs:
        typ=res[i][1][0]
        if typ in ('balcony','storeroom'): continue
        ok = i in seen
        # bathroom exception: reached through bedroom if a public bath exists
        print(f"   {typ:10s} area={res[i][0].area:6.2f} public_reach={ok}")
