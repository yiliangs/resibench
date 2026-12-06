import json, math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import geom, design

rooms, free, wr, interior = geom.compute_rooms(design.FAC, design.walls, design.labels)
# index rooms by label
R = []
for r in rooms:
    if r['poly'] is None: continue
    R.append(r)

def room_at(p):
    pt=Point(p)
    for i,r in enumerate(R):
        if r['poly'].covers(pt): return i
    return None

def wall_at(p):
    pt=Point(p)
    best=None
    for w in design.walls:
        if w['thickness']<=0: continue
        ls=LineString(w['path'])
        if ls.distance(pt) < w['thickness']/2+0.02:
            # project to get tangent
            t=ls.project(pt)
            a=ls.interpolate(max(t-0.05,0)); b=ls.interpolate(min(t+0.05,ls.length))
            best=(w,(b.x-a.x,b.y-a.y))
    return best

adj = {i:set() for i in range(len(R))}
for d in design.doors:
    w=wall_at(d['at'])
    if not w: continue
    ww,(tx,ty)=w
    L=math.hypot(tx,ty) or 1
    nx,ny=-ty/L,tx/L   # normal
    off=ww['thickness']/2+0.03
    p1=(d['at'][0]+nx*off, d['at'][1]+ny*off)
    p2=(d['at'][0]-nx*off, d['at'][1]-ny*off)
    a=room_at(p1); b=room_at(p2)
    if a is not None and b is not None and a!=b:
        adj[a].add(b); adj[b].add(a)

def lbl(i): return R[i]['label']
def name(i):
    l=lbl(i); return f"u{l.get('unit')} {l['type']}"

# unit connectivity (only unit rooms, public corridor excluded)
print("=== unit connectivity ===")
for u in sorted(design.PROG):
    idx = [i for i in range(len(R)) if lbl(i).get('unit')==u]
    if not idx: continue
    seen={idx[0]}; stack=[idx[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if lbl(y).get('unit')==u and y not in seen:
                seen.add(y); stack.append(y)
    disc = [name(i) for i in idx if i not in seen]
    if disc: print(f"  unit{u} DISCONNECTED: {disc}")
    else: print(f"  unit{u} ok ({len(idx)} rooms)")

print("=== kitchen areas ===")
for i in range(len(R)):
    if lbl(i)['type']=='kitchen':
        print(f"  {name(i)} {R[i]['area']:.2f}")

print("=== bedroom doors ===")
PUBLIC={'living','dining','corridor'}
for i in range(len(R)):
    if lbl(i)['type']!='bedroom': continue
    u=lbl(i).get('unit')
    nbrs=[j for j in adj[i]]
    desc=[]
    bad=False
    for j in nbrs:
        lj=lbl(j); tj=lj['type']
        if lj.get('unit')!=u:
            desc.append(f"{name(j)}(OTHERUNIT/public)");
            if tj not in PUBLIC: bad=True
            continue
        if tj in PUBLIC: desc.append(f"{tj}(pub)")
        elif tj=='balcony': desc.append("balcony")
        elif tj in ('bathroom','storeroom'):
            # check reached only through this bedroom
            # remove bedroom i, see if j reachable from any public room of unit
            pubidx=[k for k in range(len(R)) if lbl(k).get('unit')==u and lbl(k)['type'] in PUBLIC]
            seen=set(); stack=list(pubidx)
            while stack:
                x=stack.pop()
                if x in seen or x==i: continue
                seen.add(x)
                for y in adj[x]:
                    if lbl(y).get('unit')==u and y!=i and y not in seen: stack.append(y)
            if j in seen: desc.append(f"{tj}(SHARED->BAD)"); bad=True
            else: desc.append(f"{tj}(exclusive)")
        else:
            desc.append(f"{tj}(BAD)"); bad=True
    print(f"  {name(i)}: {desc} {'<<BAD' if bad else ''}")
