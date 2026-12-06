import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union, polygonize
from collections import defaultdict

D = json.load(open('/home/agent/work/input.json'))
ANG = math.radians(39.5); C, S = math.cos(ANG), math.sin(ANG)
def to_world(u, v): return (u*C - v*S, u*S + v*C)
def to_uv(x, y): return (x*C + y*S, -x*S + y*C)

outline = Polygon(D['outline']); FAC = 0.3
interior = outline.buffer(-FAC, join_style=2)
cores = []
for c in D['cores']:
    pg = c['polygon']; poly = Polygon(pg['exterior']) if isinstance(pg, dict) else Polygon(pg)
    cores.append((c['type'], poly))

W=[]; L=[]; DR=[]
def wall(pts,t): W.append((pts,t))
def lab(u,v,ty,un=None): L.append(((u,v),ty,un))
def door(u,v,w,k): DR.append(((u,v),w,k))

RING_T=0.15
ring_walls_world=[]
for ty,poly in cores:
    ring=poly.buffer(RING_T/2, join_style=2).exterior.coords[:]
    ring_walls_world.append((list(ring),RING_T,ty))

# ===== PUBLIC CORRIDOR =====
wall([(19.4,1.4),(41.3,1.4)],0.2)
wall([(21.475,3.2),(39.3,3.2)],0.2)
wall([(19.4,-8.5),(19.4,6.1)],0.2)
wall([(21.475,3.2),(21.475,4.2)],0.15)
wall([(41.3,-8.5),(41.3,7.4)],0.2)
lab(30.0,2.3,'corridor')

# ===== WEST BLOCK: unit0 north, unit1 south =====
wall([(10.0,4.0),(19.4,4.0)],0.2)
# unit1 (3.5,97)
wall([(14.0,-8.5),(14.0,4.0)],0.12)
wall([(14.0,-4.0),(19.6,-4.0)],0.12)
wall([(10.0,-0.5),(19.6,-0.5)],0.12)
wall([(16.5,-4.0),(16.5,-0.5)],0.12)
wall([(16.0,2.0),(16.0,4.0)],0.12)
wall([(14.0,2.0),(16.0,2.0)],0.12)
lab(12.0,-4.5,'living',1); lab(16.7,-6.0,'bedroom',1); lab(12.3,1.8,'bedroom',1)
lab(15.2,-2.2,'kitchen',1); lab(17.9,-2.2,'bathroom',1); lab(15.0,3.0,'storeroom',1); lab(17.7,1.5,'corridor',1)
door(19.4,2.3,1.0,'entrance')
door(12.0,-0.5,0.85,'room'); door(14.0,1.8,0.85,'room'); door(15.2,-4.0,0.85,'room')
door(15.2,-0.5,0.85,'room'); door(17.9,-0.5,0.8,'room'); door(15.0,2.0,0.8,'room')
# unit0 (2.5,73)
wall([(14.5,4.0),(14.5,9.5)],0.12)
wall([(17.0,4.0),(17.0,9.5)],0.12)
wall([(14.5,6.8),(17.0,6.8)],0.12)
wall([(13.0,9.5),(20.9,9.5)],0.12)
wall([(17.5,9.5),(17.5,13.5)],0.12)
wall([(13.0,13.5),(20.9,13.5)],0.12)
lab(12.2,6.8,'living',0); lab(15.7,5.4,'kitchen',0); lab(15.7,8.2,'bathroom',0)
lab(18.3,6.8,'corridor',0); lab(15.2,11.5,'bedroom',0); lab(19.2,11.5,'storeroom',0); lab(16.5,14.4,'balcony',0)
door(19.4,5.2,1.0,'entrance')
door(14.5,6.0,0.85,'room'); door(17.0,5.4,0.85,'room'); door(15.7,6.8,0.8,'room')
door(15.2,9.5,0.85,'room'); door(19.2,9.5,0.8,'room'); door(16.5,13.5,0.9,'room')

# ===== SOUTH-MIDDLE: unit2 west, unit4 east (thin walls) =====
wall([(27.5,-10.0),(27.5,1.4)],0.15)
# unit2 (2.5,72)
wall([(23.3,-8.5),(23.3,1.5)],0.06)
wall([(23.3,-3.9),(27.5,-3.9)],0.06)
wall([(23.3,-0.9),(27.5,-0.9)],0.06)
wall([(19.4,-2.6),(23.3,-2.6)],0.06)
wall([(25.5,-0.9),(25.5,1.5)],0.06)
lab(21.3,-5.3,'living',2); lab(25.4,-6.0,'bedroom',2); lab(25.4,-2.4,'kitchen',2)
lab(21.3,-0.5,'corridor',2); lab(24.4,0.3,'bathroom',2); lab(26.5,0.3,'storeroom',2)
door(21.3,1.4,1.0,'entrance')
door(23.3,-5.3,0.85,'room'); door(23.3,-2.4,0.85,'room'); door(21.3,-2.6,0.85,'room')
door(24.4,-0.9,0.8,'room'); door(26.5,-0.9,0.8,'room')
# unit4 (5.5,134)
wall([(31.2,-10.0),(31.2,-3.8)],0.06)
wall([(33.7,-10.0),(33.7,-3.8)],0.06)
wall([(36.2,-10.0),(36.2,-3.8)],0.06)
wall([(38.7,-10.0),(38.7,-3.8)],0.06)
wall([(31.2,-3.8),(41.3,-3.8)],0.06)
wall([(31.2,-3.8),(31.2,1.5)],0.06)
wall([(34.2,-3.8),(34.2,1.5)],0.06)
wall([(36.7,-3.8),(36.7,1.5)],0.06)
wall([(38.9,-3.8),(38.9,-1.0)],0.06)
wall([(36.7,-1.0),(41.3,-1.0)],0.06)
lab(29.3,-5.0,'living',4); lab(32.45,-6.5,'bedroom',4); lab(34.95,-6.3,'bedroom',4)
lab(37.45,-6.1,'bedroom',4); lab(39.95,-5.9,'bedroom',4)
lab(32.7,-1.2,'kitchen',4); lab(35.45,-1.2,'corridor',4)
lab(37.8,-2.4,'bathroom',4); lab(40.1,-2.4,'bathroom',4); lab(39.0,0.2,'storeroom',4)
door(35.45,1.4,1.0,'entrance')
door(31.2,-6.0,0.85,'room'); door(33.7,-6.3,0.85,'room'); door(36.2,-6.1,0.85,'room'); door(38.7,-5.9,0.85,'room')
door(31.2,-1.0,0.85,'room'); door(32.7,-3.8,0.85,'room'); door(35.45,-3.8,0.85,'room')
door(37.8,-3.8,0.8,'room'); door(40.1,-3.8,0.8,'room'); door(39.0,-1.0,0.8,'room')

# ===== N-MIDDLE unit3 (3.5,99) =====
wall([(21.4,6.0),(36.2,6.0)],0.12)
wall([(23.93,6.0),(23.93,11.4)],0.12)
wall([(27.0,6.0),(27.0,11.4)],0.12)
wall([(30.0,6.0),(30.0,11.0)],0.12)
wall([(23.93,11.4),(30.0,11.4)],0.12)
wall([(30.0,11.0),(36.1,11.0)],0.12)
wall([(30.0,11.0),(30.0,11.4)],0.12)
wall([(36.2,3.2),(36.2,6.0)],0.12)
wall([(25.5,3.2),(25.5,6.0)],0.12)
wall([(30.5,3.2),(30.5,6.0)],0.12)
wall([(33.5,3.2),(33.5,6.0)],0.12)
lab(25.4,8.7,'bedroom',3); lab(28.5,8.7,'bedroom',3); lab(33.0,8.7,'living',3)
lab(23.5,4.6,'kitchen',3); lab(28.0,4.6,'corridor',3); lab(32.0,4.6,'bathroom',3)
lab(34.8,4.6,'storeroom',3); lab(27.0,12.2,'balcony',3)
door(28.0,3.2,1.0,'entrance')
door(25.4,6.0,0.85,'room'); door(28.5,6.0,0.85,'room'); door(33.0,6.0,0.85,'room')
door(23.5,6.0,0.85,'room'); door(30.5,4.6,0.8,'room'); door(32.0,6.0,0.8,'room'); door(34.8,6.0,0.8,'room')
door(25.4,11.4,0.9,'room'); door(28.5,11.4,0.9,'room'); door(33.0,11.0,0.9,'room')

# ===== EAST BLOCK unit5 (5.5,133) with wrap loggia =====
wall([(45.3,-8.0),(45.3,-2.5)],0.1)
wall([(48.3,-8.0),(48.3,-2.5)],0.1)
wall([(41.3,-2.5),(51.3,-2.5)],0.1)
wall([(44.0,-2.5),(44.0,3.0)],0.1)
wall([(46.5,-2.5),(46.5,3.0)],0.1)
wall([(46.5,0.5),(47.8,0.5)],0.1)
wall([(47.8,-2.5),(47.8,9.5)],0.1)          # rooms | east loggia
wall([(44.0,3.0),(47.8,3.0)],0.1)
wall([(44.0,3.0),(44.0,10.9)],0.1)
wall([(39.5,8.0),(47.8,8.0)],0.1)
wall([(46.5,3.0),(46.5,8.0)],0.1)
wall([(39.1,10.9),(48.0,10.9)],0.1)         # NE loggia
wall([(46.8,9.5),(46.8,10.9)],0.1)
lab(43.3,-5.2,'living',5); lab(46.8,-5.2,'bedroom',5); lab(49.8,-5.0,'bedroom',5)
lab(42.6,2.5,'kitchen',5); lab(45.2,0.2,'corridor',5); lab(47.1,-1.0,'bathroom',5); lab(47.1,1.8,'storeroom',5)
lab(45.5,5.5,'bathroom',5); lab(47.1,5.5,'storeroom',5)
lab(41.8,9.4,'bedroom',5); lab(45.5,9.4,'bedroom',5)
lab(48.8,4.0,'balcony',5); lab(43.5,13.0,'balcony',5)
door(41.3,-0.7,1.0,'entrance')
door(44.5,-2.5,0.85,'room'); door(45.3,-5.2,0.85,'room'); door(48.3,-5.0,0.85,'room')
door(42.6,-2.5,0.85,'room'); door(44.0,0.2,0.85,'room'); door(46.5,-1.0,0.8,'room'); door(46.5,1.8,0.8,'room')
door(45.5,3.0,0.8,'room'); door(47.1,3.0,0.8,'room')
door(42.0,8.0,0.85,'room'); door(44.0,9.5,0.85,'room')
door(47.8,5.5,0.9,'room'); door(42.0,10.9,0.9,'room'); door(45.5,10.9,0.9,'room')

# ---- transform ----
walls_world=[([to_world(u,v) for u,v in pts],t) for pts,t in W]
for ring,t,ty in ring_walls_world: walls_world.append((ring,t))
labels_world=[(to_world(u,v),ty,un) for (u,v),ty,un in L]
doors_world=[(to_world(u,v),w,k) for (u,v),w,k in DR]
def core_door(u,v,w,k): doors_world.append((to_world(u,v),w,k))
core_door(20.4,6.085,1.2,'room'); core_door(40.3,5.42,1.2,'room')
core_door(21.475,5.0,0.9,'room'); core_door(39.19,4.3,0.9,'room')

import os
ROUND=os.environ.get('ROUND')
def r2(p): return [round(p[0],2),round(p[1],2)]
if ROUND:
    walls_world=[([r2(p) for p in pts],t) for pts,t in walls_world]
    labels_world=[(r2(pt),ty,un) for pt,ty,un in labels_world]
    doors_world=[(r2(pt),w,k) for pt,w,k in doors_world]

bands=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in walls_world if t>0]
core_solids=[p for _,p in cores]
free=interior.difference(unary_union(bands+core_solids))
zero=[LineString(p) for p,t in walls_world if t==0]
def cells_of(poly):
    ml=unary_union([poly.exterior]+list(poly.interiors)+zero)
    return [g for g in polygonize(ml) if poly.contains(g.representative_point())]
polys=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
cells=[]
for p in polys: cells+=cells_of(p)
assign=[]
for pt,ty,un in labels_world:
    P=Point(pt); hit=[i for i,c in enumerate(cells) if c.contains(P)]
    assign.append((ty,un,hit[0] if hit else None,pt))
unit_area=defaultdict(float); unlabeled=[]
for i,c in enumerate(cells):
    hits=[a for a in assign if a[2]==i]
    if not hits: unlabeled.append((i,round(c.area,2),to_uv(*c.representative_point().coords[0])))
    else:
        ty,un=hits[0][0],hits[0][1]
        if un is not None and ty!='balcony': unit_area[un]+=c.area
print('=== UNIT NET AREAS ===')
targets={p['unit_index']:p['net_area'] for p in D['programme']}
for un in sorted(targets):
    a=unit_area[un]; print(f'unit {un}: net {a:6.2f} target {targets[un]:5.1f} diff {a-targets[un]:+6.2f} ({100*(a-targets[un])/targets[un]:+.1f}%)')
print('total net',round(sum(unit_area.values()),2),'target',sum(targets.values()))
print('=== UNLABELED ==='); [print(f'  cell {i} area {a} uv({u:.2f},{v:.2f})') for i,a,(u,v) in unlabeled]
print('=== LABEL PROBLEMS ===')
for ty,un,hit,pt in assign:
    if hit is None: uv=to_uv(*pt); print(f'  {ty} u{un} uv({uv[0]:.2f},{uv[1]:.2f}) NOT in cell')
cnt=defaultdict(list)
for ty,un,hit,pt in assign:
    if hit is not None: cnt[hit].append((ty,un))
for i,lst in cnt.items():
    if len(lst)>1: print(f'  cell {i} multi: {lst}')

# ---- door connectivity ----
# build graph: nodes = cells + cores; edge per door connecting the two sides
def cell_at(pt):
    P=Point(pt)
    for i,c in enumerate(cells):
        if c.contains(P): return ('cell',i)
    for j,(ty,cp) in enumerate(cores):
        if cp.contains(P): return ('core',j)
    return None
adj=defaultdict(set)
door_issues=[]
for (pt,w,k) in doors_world:
    P=Point(pt)
    # find wall containing pt, get perpendicular
    best=None
    for pts,t in walls_world:
        if t<=0: continue
        ls=LineString(pts); d=ls.distance(P)
        if d<=t/2+0.02:
            # local direction
            proj=ls.interpolate(ls.project(P))
            # tangent via nearby points
            s=ls.project(P); p1=ls.interpolate(max(0,s-0.05)); p2=ls.interpolate(min(ls.length,s+0.05))
            tx,ty2=p2.x-p1.x,p2.y-p1.y; L=math.hypot(tx,ty2) or 1
            nx,ny=-ty2/L,tx/L
            best=(t,nx,ny); break
    if best is None:
        door_issues.append(('no wall',to_uv(*pt),k)); continue
    t,nx,ny=best; off=t/2+0.12
    a=cell_at((pt[0]+nx*off,pt[1]+ny*off)); b=cell_at((pt[0]-nx*off,pt[1]-ny*off))
    if a is None or b is None:
        door_issues.append(('side empty',to_uv(*pt),k,a,b)); continue
    if a==b:
        door_issues.append(('same side',to_uv(*pt),k)); continue
    adj[a].add(b); adj[b].add(a)
print('=== DOOR ISSUES ==='); [print('  ',x) for x in door_issues]
# check each unit room connected to its entrance & corridor to stairs
lab_of_cell={}
for ty,un,hit,pt in assign:
    if hit is not None: lab_of_cell[hit]=(ty,un)
def reachable(start):
    seen={start}; stack=[start]
    while stack:
        n=stack.pop()
        for m in adj[n]:
            if m not in seen: seen.add(m); stack.append(m)
    return seen
corridor_cell=[i for i,(ty,un) in lab_of_cell.items() if ty=='corridor' and un is None]
print('corridor cells',corridor_cell)
if corridor_cell:
    reach=reachable(('cell',corridor_cell[0]))
    stair_cores=[j for j,(ty,cp) in enumerate(cores) if ty=='staircase']
    print('stairs reachable from corridor:',[j in [r[1] for r in reach if r[0]=='core'] for j in stair_cores])
for un in sorted(targets):
    rooms=[i for i,(ty,u) in lab_of_cell.items() if u==un]
    ent=[d for d in doors_world if d[2]=='entrance']
    # find entrance cell for unit: entrance door side that is unit room
    ok=True
    if rooms:
        reach=reachable(('cell',rooms[0]))
        for i in rooms:
            if ('cell',i) not in reach: ok=False; print(f'  unit {un} room cell {i} {lab_of_cell[i]} DISCONNECTED')
    print(f'unit {un} rooms {len(rooms)} connected={ok}')

# ---- room counts & daylight ----
print('=== ROOM COUNTS ===')
prog={p['unit_index']:p['rooms'] for p in D['programme']}
for un in sorted(targets):
    tys=[ty for ty,u in lab_of_cell.values() if u==un]
    nl=tys.count('living'); nb=tys.count('bedroom'); nk=tys.count('kitchen'); nd=tys.count('dining')
    expect=prog[un]-0.5
    ok=(nl+nb+nd==expect) and nk==1
    print(f'  unit {un}: living {nl} bed {nb} dining {nd} kitchen {nk} -> rooms {nl+nb+nd}+0.5 (target {prog[un]}) {"OK" if ok else "BAD"}')
print('=== DAYLIGHT (living/bedroom facade or loggia access) ===')
facade_edge=interior.boundary.buffer(0.05)
balcony_cells=[i for i,(ty,u) in lab_of_cell.items() if ty=='balcony']
bal_touch={i: cells[i].intersection(facade_edge).length for i in balcony_cells}
for i,(ty,u) in lab_of_cell.items():
    if ty in ('living','bedroom'):
        direct=cells[i].intersection(facade_edge).length
        via=False
        for b in balcony_cells:
            if ('cell',b) in adj[('cell',i)] and bal_touch[b]>0.5: via=True
        if direct<0.5 and not via:
            uv=to_uv(*cells[i].representative_point().coords[0])
            print(f'  NO DAYLIGHT unit {u} {ty} uv({uv[0]:.1f},{uv[1]:.1f}) direct={direct:.2f}')
print('=== WALL/CORE OVERLAP ===')
for pts,t in walls_world:
    if t<=0: continue
    b=LineString(pts).buffer(t/2,cap_style=2,join_style=2)
    for ty,cp in cores:
        ov=b.intersection(cp).area
        if ov>0.005:
            uv0=to_uv(*pts[0]); uv1=to_uv(*pts[-1])
            print(f'  wall overlaps {ty} by {ov:.3f} t={t} uv({uv0[0]:.2f},{uv0[1]:.2f})->({uv1[0]:.2f},{uv1[1]:.2f})')
print('=== UNIT5 CELLS ===')
for i,c in enumerate(cells):
    hits=[(a[0],a[1]) for a in assign if a[2]==i]
    if any(u==5 for _,u in hits) or not hits:
        uv=to_uv(*c.representative_point().coords[0])
        print(f'  {i:2d} {c.area:6.2f} uv({uv[0]:5.2f},{uv[1]:5.2f}) {hits}')
json.dump({'walls':walls_world,'labels':labels_world,'doors':doors_world},open('/home/agent/work/model.json','w'))
print('cells',len(cells),'free',round(free.area,2))

if ROUND:
    out={"facade":0.3,
         "walls":[{"path":[[round(x,2),round(y,2)] for x,y in pts],"thickness":round(t,2)} for pts,t in walls_world],
         "labels":[({"at":[round(pt[0],2),round(pt[1],2)],"type":ty,**({"unit":un} if un is not None else {})}) for pt,ty,un in labels_world],
         "doors":[{"at":[round(pt[0],2),round(pt[1],2)],"width":round(w,2),"kind":k} for pt,w,k in doors_world]}
    json.dump(out,open('/home/agent/work/layout.json','w'),separators=(',',':'))
    print('WROTE layout.json: walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
