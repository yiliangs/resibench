import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
FAC=lay['facade']
outline=Polygon(data['outline'])
interior=outline.buffer(-FAC, join_style=2)

cores=[]
for c in data['cores']:
    pg=c['polygon']
    if isinstance(pg,dict):
        p=Polygon(pg['exterior'],pg['holes'])
    else:
        p=Polygon(pg)
    cores.append(p)
core_union=unary_union(cores)
stair=cores[0]

wall_geoms=[]
wall_info=[]
for wl in lay['walls']:
    t=wl['thickness']
    ls=LineString(wl['path'])
    if t>0:
        g=ls.buffer(t/2, cap_style=2, join_style=2)
        wall_geoms.append(g)
    wall_info.append((ls,t))
wall_union=unary_union(wall_geoms) if wall_geoms else Polygon()

free=interior.difference(core_union).difference(wall_union)
spaces=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>0.05]

# assign labels
assign={}
for i,sp in enumerate(spaces):
    assign[i]=None
for lab in lay['labels']:
    pt=Point(lab['at'])
    found=None
    for i,sp in enumerate(spaces):
        if sp.contains(pt):
            found=i; break
    if found is None:
        print('LABEL NOT IN ANY SPACE:',lab)
    else:
        if assign[found] is not None:
            print('DOUBLE LABEL space',found,assign[found],lab)
        assign[found]=lab

print('--- spaces ---')
unit_area={}
for i,sp in enumerate(spaces):
    a=assign[i]
    tag=f'{a["type"]}(u{a.get("unit","pub")})' if a else 'UNLABELED'
    print(f'{i:2d} area={sp.area:7.2f} {tag} centroid=({sp.centroid.x:.2f},{sp.centroid.y:.2f})')
    if a and a.get('unit') is not None:
        unit_area[a['unit']]=unit_area.get(a['unit'],0)+sp.area
print('--- unit net areas ---')
for p in data['programme']:
    u=p['unit_index']; got=unit_area.get(u,0)
    print(f'unit {u}: target {p["net_area"]}  got {got:.2f}  diff {got-p["net_area"]:+.2f}')
print('public corridor area:', sum(sp.area for i,sp in enumerate(spaces) if assign[i] and assign[i]['type']=='corridor' and assign[i].get('unit') is None))
print('unlabeled area:', sum(sp.area for i,sp in enumerate(spaces) if assign[i] is None))

# door adjacency graph
def space_at(pt):
    for i,sp in enumerate(spaces):
        if sp.contains(pt): return i
    return None
def nearest_wall(pt):
    best=None;bd=1e9
    for ls,t in wall_info:
        d=ls.distance(pt)
        if d<bd: bd=d;best=(ls,t)
    return best,bd

print('--- doors ---')
edges=[]
for d in lay['doors']:
    pt=Point(d['at'])
    (ls,t),dist=nearest_wall(pt)
    if dist> (t/2+0.06):
        print('DOOR NOT ON WALL',d,'dist',round(dist,3)); continue
    # perpendicular direction
    coords=list(ls.coords)
    # find segment containing projection
    proj=ls.interpolate(ls.project(pt))
    # tangent via nearby points
    eps=0.05
    p1=ls.interpolate(max(0,ls.project(pt)-eps)); p2=ls.interpolate(min(ls.length,ls.project(pt)+eps))
    tx,ty=p2.x-p1.x,p2.y-p1.y; n=math.hypot(tx,ty)
    nx,ny=-ty/n,tx/n
    off=t/2+0.10
    a=space_at(Point(proj.x+nx*off,proj.y+ny*off))
    b=space_at(Point(proj.x-nx*off,proj.y-ny*off))
    la=assign[a] if a is not None else None
    lb=assign[b] if b is not None else None
    ta=f'{la["type"]}(u{la.get("unit","pub")})' if la else ('core/out' if a is None else '?')
    tb=f'{lb["type"]}(u{lb.get("unit","pub")})' if lb else ('core/out' if b is None else '?')
    print(f'{d["kind"]:8s} w={d["width"]} {ta} <-> {tb}')
    if a is not None and b is not None:
        edges.append((a,b,d['kind']))

# connectivity per unit from entrance
from collections import defaultdict, deque
adj=defaultdict(set)
for a,b,k in edges:
    adj[a].add(b); adj[b].add(a)
print('--- connectivity ---')
for u in [0,1,2]:
    rooms=[i for i in range(len(spaces)) if assign[i] and assign[i].get('unit')==u]
    # entrance: door kind entrance touching a unit-u space and a public corridor space
    entry=set()
    for a,b,k in edges:
        if k=='entrance':
            for x,y in [(a,b),(b,a)]:
                if assign[x] and assign[x].get('unit')==u and assign[y] and assign[y]['type']=='corridor' and assign[y].get('unit') is None:
                    entry.add(x)
    if not entry:
        print(f'unit {u}: NO ENTRANCE to public corridor'); continue
    seen=set(entry); q=deque(entry)
    while q:
        x=q.popleft()
        for y in adj[x]:
            if y not in seen and assign[y] and assign[y].get('unit')==u:
                seen.add(y); q.append(y)
    missing=[i for i in rooms if i not in seen]
    print(f'unit {u}: {len(rooms)} rooms, reachable {len(seen)}, missing {[assign[i]["type"] for i in missing]}')
# corridor touches stair?
pub=[i for i in range(len(spaces)) if assign[i] and assign[i]['type']=='corridor' and assign[i].get('unit') is None]
print('corridor-stair min distance:', min([round(spaces[i].distance(stair),3) for i in pub], default='NO PUBLIC CORRIDOR'))
