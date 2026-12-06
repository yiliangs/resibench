import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
th = math.atan2(-2.48, 7.87)
c, s = math.cos(th), math.sin(th)
def uv(p):
    x, y = p; return (c*x + s*y, -s*x + c*y)
def xy(p):
    u, v = p; return (c*u - s*v, s*u + c*v)
def R(p):
    return [round(t, 2) for t in xy(p)]

out_uv = Polygon([uv(p) for p in data['outline']])
cores_uv = []
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        p = Polygon([uv(q) for q in poly['exterior']], [[uv(q) for q in h] for h in poly.get('holes', [])])
    else:
        p = Polygon([uv(q) for q in poly])
    cores_uv.append(p)
cores_u = unary_union(cores_uv)
FAC = 0.3
inner = out_uv.buffer(-FAC, join_style=2)

a = 5.3; e = 18.9; hs = 10.7; ht = 12.22
walls = []
def W(pts, t): walls.append((pts, t))

# primary
W([(a,5.0),(a,13.65)], 0.2)
W([(a,13.65),(8.83,13.65)], 0.34)
W([(8.66,13.65),(8.66,20.3)], 0.4)
W([(a,hs),(14.18,hs)], 0.15)
W([(14.18,hs),(14.18,13.8)], 0.2)
W([(15.5,ht),(15.5,13.8)], 0.15)
W([(11.5,13.8),(15.5,13.8)], 0.15)
W([(14.18,ht),(e,ht)], 0.15)
W([(e,5.0),(e,ht)], 0.2)
W([(11.5,13.8),(11.5,20.3)], 0.2)
# UNIT 1
v1, v2 = 10.6, 13.9
W([(-2.9,v1),(8.66,v1)], 0.12)
W([(2.1,5.0),(2.1,v1)], 0.12)
W([(-2.9,v2),(8.66,v2)], 0.12)
W([(1.0,v1),(1.0,v2)], 0.12)
W([(3.0,v2),(3.0,20.3)], 0.12)
W([(4.0,v2),(4.0,20.3)], 0.12)
W([(4.0,15.8),(7.0,15.8)], 0.12)
W([(6.6,v2),(6.6,15.8)], 0.12)
W([(7.0,15.8),(7.0,20.3)], 0.12)
# demising ring walls around elevator + shafts (unit1 storeroom wraps them)
for ci in (0,1,3):
    ring = cores_uv[ci].buffer(0.1, join_style=2).exterior.coords
    W([tuple(p) for p in ring], 0.2)
# UNIT 0
W([(9.0,5.0),(9.0,hs)], 0.12)
W([(9.0,9.6),(16.4,9.6)], 0.12)
W([(16.4,6.0),(16.4,9.6)], 0.12)
W([(16.4,9.6),(16.4,ht)], 0.12)
W([(14.18,9.6),(14.18,ht)], 0.12)
# UNIT 2
W([(16.5,13.8),(16.5,20.3)], 0.12)
W([(16.5,16.4),(23.5,16.4)], 0.12)
W([(18.0,ht),(18.0,13.8)], 0.12)
W([(15.5,13.8),(23.5,13.8)], 0.12)
W([(e,12.22),(23.5,12.22)], 0.12)
W([(e,9.6),(23.5,9.6)], 0.12)
W([(20.6,5.0),(20.6,9.6)], 0.12)

wall_geoms = [LineString(pts).buffer(t/2, cap_style=2, join_style=2) for pts,t in walls if t>0]
zero_lines = [LineString(pts) for pts,t in walls if t==0]
walls_u = unary_union(wall_geoms)
usable = inner.difference(cores_u).difference(walls_u)
faces = [f for f in polygonize(unary_union([usable.boundary]+zero_lines)) if usable.contains(f.representative_point())]

labels = []
def L(u,v,typ,unit=None): labels.append((u,v,typ,unit))
L(-0.5,8.7,'bedroom',1); L(3.7,8.7,'bedroom',1)
L(-0.8,12.2,'kitchen',1); L(3.0,12.2,'corridor',1)
L(0.5,16.5,'living',1); L(5.3,14.8,'bathroom',1); L(5.3,17.5,'bedroom',1)
L(3.5,17.0,'corridor',1); L(7.6,17.8,'storeroom',1)
L(10.0,11.4,'corridor'); L(14.8,13.0,'corridor')
L(7.0,8.7,'bedroom',0); L(12.5,8.0,'living',0); L(17.6,8.0,'kitchen',0)
L(15.2,10.9,'bathroom',0); L(11.5,10.1,'corridor',0)
L(13.5,16.5,'living',2); L(19.5,15.0,'bedroom',2); L(19.5,17.8,'bedroom',2)
L(16.8,13.0,'corridor',2); L(20.0,13.0,'kitchen',2)
L(20.0,10.8,'dining',2); L(19.6,8.0,'bathroom',2); L(21.2,8.0,'storeroom',2)

def face_at(u,v):
    p=Point(u,v)
    for f in faces:
        if f.contains(p): return f
    return None
fid_of={}; unit_net={}; used={}; rep=[]
for i,(u,v,typ,unit) in enumerate(labels):
    f=face_at(u,v)
    if f is None:
        rep.append((typ,unit,'NOFACE',u,v)); fid_of[i]=None; continue
    fid_of[i]=id(f)
    rep.append((typ,unit,round(f.area,2)))
    if id(f) not in used:
        used[id(f)]=f
        if unit is not None: unit_net[unit]=unit_net.get(unit,0)+f.area
for r in rep: print(r)
print('NET',{k:round(v,2) for k,v in sorted(unit_net.items())})
unused=[f for f in faces if id(f) not in used]
print('unused',round(sum(f.area for f in unused),2))
print('coverage', round((out_uv.area-sum(f.area for f in unused))/out_uv.area*100,2))

# doors: (u,v,width,kind, axis) axis 'u' means wall runs along v (vertical in uv, normal=u)
doors=[]
def D(u,v,w,kind,axis): doors.append((u,v,w,kind,axis))
D(a,11.4,1.0,'entrance','u')        # unit1
D(11.5,hs,1.0,'entrance','v')       # unit0
D(15.5,13.0,1.0,'entrance','u')     # unit2
D(1.0,12.0,0.8,'room','u')          # u1 kitchen-corridor
D(2.5,v2,0.8,'room','v')            # u1 living-corridor
D(1.5,v1,0.8,'room','v')            # u1 bedA-corridor
D(3.5,v1,0.8,'room','v')            # u1 bedB-corridor
D(3.5,v2,0.8,'room','v')            # u1 spine-mid corridor
D(3.0,16.5,0.8,'room','u')          # u1 living-spine
D(4.0,14.8,0.8,'room','u')          # u1 bath-spine
D(4.0,17.5,0.8,'room','u')          # u1 bedC-spine
D(7.0,17.5,0.8,'room','u')          # u1 storeroom-bedroomC
D(9.0,10.15,0.7,'room','u')         # u0 bedroom-corridor
D(12.0,9.6,0.8,'room','v')          # u0 living-corridor
D(16.4,8.0,0.9,'room','u')          # u0 living-kitchen
D(16.4,10.9,0.8,'room','u')         # u0 bath-kitchen
D(16.0,13.8,0.8,'room','v')         # u2 living-corridor
D(17.2,13.8,0.8,'room','v')         # u2 bedB-corridor
D(18.0,13.0,0.8,'room','u')         # u2 kitchen-corridor
D(16.5,17.5,0.8,'room','u')         # u2 bedA-living
D(20.0,12.22,0.8,'room','v')        # u2 dining-kitchen
D(19.6,9.6,0.8,'room','v')          # u2 bath-dining
D(21.2,9.6,0.8,'room','v')          # u2 storeroom-dining

def face_side(u,v,axis,sgn):
    d=0.25
    if axis=='u': p=Point(u+sgn*d,v)
    else: p=Point(u,v+sgn*d)
    for f in faces:
        if f.contains(p): return id(f)
    return None
print('DOOR CHECK')
door_ok=True
for (u,v,w,kind,axis) in doors:
    f1=face_side(u,v,axis,1); f2=face_side(u,v,axis,-1)
    ok = f1 is not None and f2 is not None and f1!=f2
    # width fit: sample along wall at +/- w/2
    for sgn in (1,-1):
        if axis=='u': pu,pv=u,v+sgn*w/2*0.9
        else: pu,pv=u+sgn*w/2*0.9,v
        g1=face_side(pu,pv,axis,1); g2=face_side(pu,pv,axis,-1)
        if g1!=f1 or g2!=f2: ok=False
    if not ok: door_ok=False
    print(round(u,2),round(v,2),kind,'OK' if ok else 'BAD')
print('ALL DOORS OK', door_ok)

# connectivity graph over faces
import collections
face_list=faces
idx={id(f):i for i,f in enumerate(face_list)}
adj=collections.defaultdict(set)
for (u,v,w,kind,axis) in doors:
    f1=face_side(u,v,axis,1); f2=face_side(u,v,axis,-1)
    if f1 in idx and f2 in idx:
        adj[idx[f1]].add(idx[f2]); adj[idx[f2]].add(idx[f1])
# open-plan zero walls connect faces sharing boundary
for zl in zero_lines:
    touching=[i for i,f in enumerate(face_list) if f.boundary.distance(zl)<1e-6 and f.boundary.intersection(zl).length>0.05]
    for i in touching:
        for j in touching:
            if i!=j: adj[i].add(j)
# label -> face index
lab_idx=[]
for (u,v,typ,unit) in labels:
    f=face_at(u,v); lab_idx.append(idx[id(f)] if f else None)
# public corridor faces
pub=[i for i,(u,v,typ,unit) in enumerate(labels) if typ=='corridor' and unit is None]
pubfaces=set(lab_idx[i] for i in pub)
# stair adjacency for public
stair=cores_uv[2]
print('public touches stair', any(face_list[i].distance(stair)<1e-6 for i in pubfaces))
# each unit rooms reachable from its entrance face
entrance_faces={}
for (u,v,w,kind,axis) in doors:
    if kind=='entrance':
        f1=face_side(u,v,axis,1); f2=face_side(u,v,axis,-1)
        # the unit side is the face whose label has a unit
        for f in (f1,f2):
            if f in idx:
                i=idx[f]
                units_here=[labels[k][3] for k in range(len(labels)) if lab_idx[k]==i and labels[k][3] is not None]
                if units_here: entrance_faces[units_here[0]]=i
for unit in (0,1,2):
    start=entrance_faces.get(unit)
    seen=set(); stack=[start]
    while stack:
        x=stack.pop()
        if x in seen: continue
        seen.add(x); stack.extend(adj[x]-seen)
    room_faces=[lab_idx[k] for k in range(len(labels)) if labels[k][3]==unit]
    missing=[labels[k][0] for k in range(len(labels)) if labels[k][3]==unit and lab_idx[k] not in seen]
    print('unit',unit,'entrance face',start,'unreachable rooms',missing)

# emit JSON
out={'facade':FAC,
     'walls':[{'path':[R(p) for p in pts],'thickness':t} for pts,t in walls],
     'labels':[{'at':R((u,v)),'type':typ,**({'unit':unit} if unit is not None else {})} for (u,v,typ,unit) in labels],
     'doors':[{'at':R((u,v)),'width':w,'kind':kind} for (u,v,w,kind,axis) in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print('WROTE layout.json', len(out['walls']),'walls',len(out['labels']),'labels',len(out['doors']),'doors')
