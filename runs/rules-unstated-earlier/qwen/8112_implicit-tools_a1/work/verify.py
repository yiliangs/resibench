import json
from shapely.geometry import Point
from build import build, simulate, TARGETS, CORES

p=json.load(open('/home/agent/work/params.json'))
walls,labels,doors=build(p)
rooms,un,polys=simulate(walls,labels,doors)

# map each label to polygon index
lab2poly={}
poly2lab={}
for i,(pt,ty,u) in enumerate(labels):
    for j,poly in enumerate(polys):
        if poly.contains(Point(pt)):
            lab2poly[i]=j; poly2lab.setdefault(j,[]).append((ty,u)); break
    else:
        print("LABEL NOT IN ANY POLYGON:",pt,ty,u)

def space_at(pt):
    for j,poly in enumerate(polys):
        if poly.contains(Point(pt)):
            labs=poly2lab.get(j,[])
            if labs:
                ty,u=labs[0]
                return ('public' if u is None else f'u{u}:{ty}')
            return 'unused'
    for k,c in enumerate(CORES):
        if c.contains(Point(pt)): return f'STAIR{k}'
    return 'outside'

# wall band membership for door points
from shapely.geometry import LineString
from shapely.ops import unary_union
bands=[LineString(path).buffer(max(th,0.001)/2,cap_style=2,join_style=2) for path,th in walls]
bandU=unary_union(bands)

print("DOOR CHECK (point on wall? two sides):")
edges=[]
for (pt,w,kind,orient) in doors:
    s,t=pt; e=0.13
    if orient=='h': a=(s,t+e); b=(s,t-e)
    else: a=(s+e,t); b=(s-e,t)
    sa=space_at(a); sb=space_at(b)
    onwall=bandU.contains(Point(pt))
    flag='' if (onwall and sa!=sb and 'outside' not in (sa,sb)) else '  <<< CHECK'
    print(f"  {kind:8s} at ({s:.2f},{t:.2f}) onwall={onwall}  {sa} <-> {sb}{flag}")
    edges.append((sa,sb,kind))

# open-plan adjacency: detect from zero-thickness walls
for path,th in walls:
    if th==0:
        (s0,t0),(s1,t1)=path[0],path[-1]
        ms,mt=(s0+s1)/2,(t0+t1)/2
        if abs(s1-s0)>=abs(t1-t0):  # horizontal line, normal t
            a=(ms,mt+0.05); b=(ms,mt-0.05)
        else:
            a=(ms+0.05,mt); b=(ms-0.05,mt)
        sa=space_at(a); sb=space_at(b)
        if sa!=sb and 'outside' not in (sa,sb) and 'unused' not in (sa,sb):
            edges.append((sa,sb,'open'))
            print(f"  open-plan: {sa} <-> {sb}")

# connectivity per unit
from collections import defaultdict, deque
adj=defaultdict(set)
for a,b,k in edges:
    adj[a].add(b); adj[b].add(a)
print("\nUNIT CONNECTIVITY (rooms reachable from entrance):")
for u in sorted(TARGETS):
    unit_rooms=[f'u{u}:{ty}' for (ty,uu) in [(l[1],l[2]) for l in labels] if uu==u]
    unit_rooms=[f'u{u}:{l[1]}' for l in labels if l[2]==u]
    # entrance node
    ent=[a for a,b,k in edges if k=='entrance' and (a.startswith(f'u{u}:') or b.startswith(f'u{u}:'))]
    start=ent[0] if ent else None
    seen=set(); dq=deque([start]) if start else deque()
    while dq:
        x=dq.popleft()
        if x in seen: continue
        seen.add(x)
        for y in adj[x]:
            if y.startswith(f'u{u}:') and y not in seen: dq.append(y)
    missing=[r for r in unit_rooms if r not in seen]
    print(f"  unit{u}: entrance={start} rooms={len(unit_rooms)} reachable={len([r for r in unit_rooms if r in seen])} MISSING={missing}")

print("\nMIN ROOM SIZES:")
for ty,u,a,poly in rooms:
    if u is not None and a is not None:
        if (ty=='bedroom' and a<10) or (ty=='living' and a<12) or (ty=='kitchen' and a<4) or (ty=='bathroom' and a<2.5):
            print(f"  SMALL unit{u} {ty} {a:.2f}")
print("  (none flagged = ok)")
print("\nUNUSED:", [(round(a,2),tuple(round(x,2) for x in c)) for a,c in un if a>0.05])
