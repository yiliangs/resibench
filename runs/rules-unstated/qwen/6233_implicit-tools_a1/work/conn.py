import json, math
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
import check as C

g=json.load(open('/home/agent/work/layout.json'))
facade=g['facade']; walls=g['walls']
bands=[C.wall_band(w['path'],w['thickness']) for w in walls]
bands=[b for b in bands if b]
sub=unary_union(bands+C.CORES)
inner=C.O.buffer(-facade,join_style=2)
rem=inner.difference(sub)
polys=[p for p in (rem.geoms if hasattr(rem,'geoms') else [rem]) if isinstance(p,Polygon)]
# map label->poly idx
labidx={}
for lab in g['labels']:
    pt=Point(lab['at'])
    for i,p in enumerate(polys):
        if p.contains(pt): labidx[i]=lab; break
# door bridges: subtract door rect from sub, see which polys it connects
def door_rect(d):
    return C.door_rect(d['at'],d['width'],walls,facade)
adj={i:set() for i in range(len(polys))}
for d in g['doors']:
    dr=door_rect(d)
    if dr is None: print('DOOR NOT ON WALL',d); continue
    touched=[i for i,p in enumerate(polys) if p.intersects(dr) and p.intersection(dr).area>0.02]
    for a in touched:
        for b in touched:
            if a!=b: adj[a].add(b)
# BFS from each entrance door's unit side
from collections import deque
# group polys by unit
unitpolys={}
for i,lab in labidx.items():
    u=lab.get('unit')
    if u is not None: unitpolys.setdefault(u,[]).append(i)
for u,idxs in sorted(unitpolys.items()):
    # entrance: find door kind entrance adjacent to a poly of this unit
    seen=set(); start=None
    for d in g['doors']:
        if d['kind']!='entrance': continue
        dr=door_rect(d)
        if dr is None: continue
        t=[i for i,p in enumerate(polys) if p.intersects(dr) and p.intersection(dr).area>0.02]
        if any(i in idxs for i in t):
            start=[i for i in t if i in idxs][0]; break
    if start is None:
        print(f'unit {u}: NO ENTRANCE'); continue
    q=deque([start]); seen={start}
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y in idxs and y not in seen: seen.add(y); q.append(y)
    missing=[labidx[i]['type'] for i in idxs if i not in seen]
    print(f'unit {u}: rooms={len(idxs)} reachable={len(seen)} missing={missing}')
# unused
used=set(labidx)
un=[(p.area,p.bounds) for i,p in enumerate(polys) if i not in used]
for a,b in sorted(un,reverse=True)[:8]:
    rb=C.rot(Polygon([(b[0],b[1]),(b[2],b[1]),(b[2],b[3]),(b[0],b[3])])).bounds
    print('unused',round(a,2),'rot-bounds',[round(v,2) for v in rb])
