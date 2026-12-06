import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, nearest_points

inp=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline'])
FAC=lay['facade']
usable=outline.buffer(-FAC, join_style=2)
cores=[]
for c in inp['cores']:
    p=c['polygon']
    rp=Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'],rp))

wall_segs=[]  # (p1,p2,t)
wall_polys=[]
for w in lay['walls']:
    path=w['path']; t=w['thickness']
    eff=t if t>0 else 0.02
    ls=LineString(path)
    wall_polys.append(ls.buffer(eff/2, join_style=2, cap_style=2))
    for a,b in zip(path[:-1],path[1:]):
        wall_segs.append((a,b,t))
for typ,rp in cores:
    wall_polys.append(rp)
free=usable.difference(unary_union(wall_polys))
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]

def comp_at(pt):
    p=Point(pt)
    for i,c in enumerate(comps):
        if c.contains(p): return i
    return None

# label -> comp
lab_comp=[]
for L in lay['labels']:
    ci=comp_at(L['at'])
    lab_comp.append((L,ci))
    if ci is None: print("LABEL NOT IN ANY COMP", L)

# comp -> unit/type
comp_info={}
for L,ci in lab_comp:
    if ci is not None:
        comp_info[ci]=(L.get('unit'),L['type'])

# doors adjacency
def door_sides(d):
    pt=d['at']; P=Point(pt)
    # find nearest wall seg
    best=None; bd=1e9
    for a,b,t in wall_segs:
        ls=LineString([a,b])
        dd=ls.distance(P)
        if dd<bd: bd=dd; best=(a,b,t,ls)
    if best is None or bd>0.3:
        return None,None,bd
    a,b,t,ls=best
    dx=b[0]-a[0]; dy=b[1]-a[1]; ln=math.hypot(dx,dy)
    if ln==0: return None,None,bd
    nx=-dy/ln; ny=dx/ln
    off=(t/2 if t>0 else 0.01)+0.2
    s1=comp_at((pt[0]+nx*off, pt[1]+ny*off))
    s2=comp_at((pt[0]-nx*off, pt[1]-ny*off))
    return s1,s2,bd

edges=[]
print("=== DOORS ===")
for d in lay['doors']:
    s1,s2,bd=door_sides(d)
    i1=comp_info.get(s1); i2=comp_info.get(s2)
    print(f"{d['kind']:8s} w={d['width']} at={d['at']} dist={bd:.3f} sides={i1} | {i2}")
    edges.append((s1,s2,d['kind']))

# connectivity per unit
from collections import defaultdict, deque
adj=defaultdict(set)
for s1,s2,kd in edges:
    if s1 is not None and s2 is not None:
        adj[s1].add(s2); adj[s2].add(s1)
print("=== UNIT CONNECTIVITY ===")
for u in (0,1,2):
    rooms=[ci for ci,(uu,tt) in comp_info.items() if uu==u]
    if not rooms: print("unit",u,"no rooms"); continue
    seen={rooms[0]}; q=[rooms[0]]
    while q:
        x=q.pop()
        for y in adj[x]:
            if y in rooms and y not in seen:
                seen.add(y); q.append(y)
    missing=[comp_info[r] for r in rooms if r not in seen]
    print(f"unit {u}: {len(rooms)} rooms, connected {len(seen)}, missing {missing}")
    # entrance to corridor
    ent=[(s1,s2) for s1,s2,kd in edges if kd=='entrance' and (s1 in rooms or s2 in rooms)]
    print("   entrance edges:", [(comp_info.get(a),comp_info.get(b)) for a,b in ent])

# corridor to stair
corr=[ci for ci,(uu,tt) in comp_info.items() if uu is None and tt=='corridor']
print("public corridor comps:", corr)
stair=[rp for typ,rp in cores if typ=='staircase'][0]
for d in lay['doors']:
    s1,s2,bd=door_sides(d)
    p=Point(d['at'])
    # check if one side corridor and door near stair
    if (s1 in corr or s2 in corr):
        # is the other side stair core?
        other = s2 if s1 in corr else s1
        if other is None:
            # sample which side is stair
            print("corridor door to non-comp (core?) at", d['at'], "near stair:", stair.distance(p)<0.4)

# room count convention
print("=== UNLABELED COMPS (area>0.2) ===")
labeled_ci={ci for L,ci in lab_comp if ci is not None}
for i,c in enumerate(comps):
    if i not in labeled_ci and c.area>0.2:
        print(f"  comp {i} area {c.area:.2f} centroid {tuple(round(v,2) for v in c.centroid.coords[0])}")
print("=== ROOM COUNTS ===")
for u in (0,1,2):
    types=[tt for ci,(uu,tt) in comp_info.items() if uu==u]
    bed=types.count('bedroom'); liv=types.count('living'); kit=types.count('kitchen')
    print(f"unit {u}: bedrooms={bed} living={liv} kitchen={kit} -> rooms={bed+liv+0.5*kit} types={types}")
print("num comps", len(comps), "labels", len(lay['labels']))
