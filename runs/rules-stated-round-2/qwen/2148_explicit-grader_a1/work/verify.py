import build as b
from shapely.geometry import Point, LineString
rooms=b.rooms
# build adjacency from doors + open edges
adj={r:set() for r in rooms}
def seg_contains(a,b,p,tol=0.06):
    return LineString([a,b]).distance(Point(p))<tol and \
           min(a[0],b[0])-tol<=p[0]<=max(a[0],b[0])+tol and \
           min(a[1],b[1])-tol<=p[1]<=max(a[1],b[1])+tol
# open pairs adjacency (shared boundary)
for key,rids in b.edge_map.items():
    if len(rids)==2:
        rl=list(rids)
        if frozenset(rl) in b.OPEN_PAIRS:
            adj[rl[0]].add(rl[1]); adj[rl[1]].add(rl[0])
# doors: connect rooms whose polygons border the door point
rpoly={r:b.STpoly(rc) for r,(t,u,rc) in rooms.items()}
for (S,T,w,k) in b.doors:
    p=Point(S,T)
    near=[r for r in rooms if rpoly[r].distance(p)<0.12 and rpoly[r].exterior.distance(p)<0.12]
    near=[r for r in near if rooms[r][1]==rooms[near[0]][1]] if near else []
    for i in range(len(near)):
        for j in range(i+1,len(near)):
            adj[near[i]].add(near[j]); adj[near[j]].add(near[i])
    if len(near)<2 and k=='room':
        print("door connects <2 rooms:",(round(S,2),round(T,2)),near)
# entrance rooms
ent={'u0cor':'u0', 'u2cor':'u2', 'u3cor':'u3', 'u1corB':'u1'}
PUBLIC={'corridor','living','dining'}
for u in [0,1,2,3]:
    rids=[r for r,(t,uu,rc) in rooms.items() if uu==u and t!='balcony']
    # connectivity
    start=[r for r in rids if rooms[r][0]=='corridor']
    seen=set(start); stack=list(start)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in rids and y not in seen: seen.add(y); stack.append(y)
    missing=[r for r in rids if r not in seen]
    print(f"unit{u}: rooms={len(rids)} disconnected={missing}")
    # access: every room reached from entrance via public rooms only (bedroom/bath/kitchen private)
    pubstart=[r for r in start]
    seenp=set(pubstart); stack=list(pubstart)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in rids and y not in seenp and rooms[y][0] in PUBLIC:
                seenp.add(y); stack.append(y)
    # private rooms must be adjacent to a public reached room (or ensuite)
    for r in rids:
        t=rooms[r][0]
        if t in PUBLIC: 
            if r not in seenp: print(f"  PUBLIC not reached: {r}")
            continue
        nbrpub=[y for y in adj[r] if y in seenp]
        if not nbrpub:
            print(f"  private room {r} ({t}) has no reached public neighbour; nbrs={[(y,rooms[y][0]) for y in adj[r]]}")
