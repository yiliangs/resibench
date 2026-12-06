import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import polygonize, unary_union
from geom import OUTLINE, CORES, PROG, to_uv
import build as B

model=json.load(open('/home/agent/work/layout.json'))
FACADE=model['facade']
OUT=Polygon(OUTLINE); INTER=OUT.buffer(-FACADE)
CORE_POLYS=[Polygon(c['polygon'] if isinstance(c['polygon'],list) else c['polygon']['exterior']) for c in CORES]
CORE_U=unary_union(CORE_POLYS)
walls=[(LineString(w['path']),w['thickness']) for w in model['walls']]
wall_u=unary_union([ls for ls,_ in walls])

def clear_of_walls(p):
    pt=Point(p)
    if OUT.boundary.distance(pt) < FACADE+0.02: return False,'facade'
    for ls,t in walls:
        if t>0 and ls.distance(pt) < t/2+0.02: return False,'wall'
    if CORE_U.contains(pt): return False,'core'
    return True,''

print("== label clearance ==")
bad=0
for lab in model['labels']:
    ok,why=clear_of_walls(lab['at'])
    if not ok:
        bad+=1; print("  BAD",lab,why, "uv=",tuple(round(x,2) for x in to_uv(lab['at'])))
print("  bad labels:",bad)

# faces for adjacency
ib=INTER.boundary
core_rings=[]
for c in CORES:
    pts=c['polygon'] if isinstance(c['polygon'],list) else c['polygon']['exterior']
    core_rings.append(LineString(pts+[pts[0]]))
all_lines=unary_union([ib]+[ls for ls,_ in walls]+core_rings)
faces=[f.intersection(INTER) for f in polygonize(all_lines)]
faces=[f for f in faces if not f.is_empty and f.area>1e-6]
def face_label(f):
    for lab in model['labels']:
        if f.contains(Point(lab['at'])): return lab
    return None
def face_at(p):
    pt=Point(p)
    for f in faces:
        if f.contains(pt): return f
    return None

print("== doors ==")
dbad=0
for d in model['doors']:
    p=d['at']; pt=Point(p)
    # on a wall centerline?
    on=None
    for ls,t in walls:
        if ls.distance(pt)<0.06:
            on=(ls,t); break
    if on is None:
        dbad+=1; print("  NOT ON WALL",d,"uv=",tuple(round(x,2) for x in to_uv(p))); continue
    ls,t=on
    # find wall direction at projection
    proj=ls.interpolate(ls.project(pt))
    eps=0.05
    # tangent
    pr=ls.project(pt)
    a=ls.interpolate(max(0,pr-0.05)); b=ls.interpolate(min(ls.length,pr+0.05))
    tx=b.x-a.x; ty=b.y-a.y; ln=math.hypot(tx,ty) or 1
    nx=-ty/ln; ny=tx/ln
    off=(t/2+0.08) if t>0 else 0.08
    f1=face_at((p[0]+nx*off,p[1]+ny*off))
    f2=face_at((p[0]-nx*off,p[1]-ny*off))
    l1=face_label(f1) if f1 else None
    l2=face_label(f2) if f2 else None
    def desc(l): return (l.get('unit','PUB'),l['type']) if l else 'NONE'
    # check opening fits: width along wall within segment free of junctions
    print(f"  {d['kind']:<8} w={d['width']} uv={tuple(round(x,2) for x in to_uv(p))} t={t} sides={desc(l1)} | {desc(l2)}")
    if d['kind']=='entrance':
        units=set()
        for l in (l1,l2):
            if l and 'unit' in l: units.add(l['unit'])
        pub=any(l is None or 'unit' not in l for l in (l1,l2))
        if not(len(units)==1 and pub):
            dbad+=1; print("    ^^ entrance not unit<->public")
print("  door problems:",dbad)

print("== unit room reachability (via doors) ==")
# build graph of faces connected by doors (any door) and 0-thickness walls
# adjacency via doors:
from collections import defaultdict, deque
adj=defaultdict(set)
for d in model['doors']:
    p=d['at']; pt=Point(p)
    on=None
    for ls,t in walls:
        if ls.distance(pt)<0.06: on=(ls,t);break
    if not on: continue
    ls,t=on; pr=ls.project(pt)
    a=ls.interpolate(max(0,pr-0.05)); b=ls.interpolate(min(ls.length,pr+0.05))
    tx=b.x-a.x; ty=b.y-a.y; ln=math.hypot(tx,ty) or 1
    nx=-ty/ln; ny=tx/ln; off=(t/2+0.08) if t>0 else 0.08
    f1=face_at((p[0]+nx*off,p[1]+ny*off)); f2=face_at((p[0]-nx*off,p[1]-ny*off))
    if f1 and f2:
        adj[id(f1)].add(id(f2)); adj[id(f2)].add(id(f1))
# also 0-thickness walls connect faces (open plan)
for ls,t in walls:
    if t==0:
        # sample along
        for s in [0.25,0.5,0.75]:
            pp=ls.interpolate(s,normalized=True)
            pr=ls.project(pp); a=ls.interpolate(max(0,pr-0.05)); b=ls.interpolate(min(ls.length,pr+0.05))
            tx=b.x-a.x; ty=b.y-a.y; ln=math.hypot(tx,ty) or 1
            nx=-ty/ln; ny=tx/ln
            f1=face_at((pp.x+nx*0.08,pp.y+ny*0.08)); f2=face_at((pp.x-nx*0.08,pp.y-ny*0.08))
            if f1 and f2: adj[id(f1)].add(id(f2)); adj[id(f2)].add(id(f1))
fmap={id(f):f for f in faces}
for i,p in enumerate(PROG):
    # find entrance face for unit
    labs=[(f,face_label(f)) for f in faces if face_label(f) and face_label(f).get('unit')==i]
    # start from any unit face, see if all reachable
    if not labs: print("  unit",i,"NO FACES"); continue
    start=labs[0][0]; seen={id(start)}; q=deque([start])
    while q:
        f=q.popleft()
        for nid in adj[id(f)]:
            if nid not in seen: seen.add(nid); q.append(fmap[nid])
    missing=[l['type'] for f,l in labs if id(f) not in seen]
    print(f"  unit{i}: faces={len(labs)} reachable={len([1 for f,l in labs if id(f) in seen])} missing={missing}")
