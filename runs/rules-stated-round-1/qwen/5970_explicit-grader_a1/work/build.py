import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

inp = json.load(open('input.json'))
k = 0.14085; n = math.sqrt(1+k*k)
def to_ts(p):
    x,y=p; return ((x+k*y)/n, (-k*x+y)/n)
def to_xy(p):
    t,s=p; return ((t-k*s)/n, (k*t+s)/n)
O = Polygon([to_ts(p) for p in inp['outline']])
cores=[(c['type'],Polygon([to_ts(p) for p in c['polygon']])) for c in inp['cores']]
F=0.30
TL=7.5; TR=27.0   # facade room extents (clipped by outline)
def Lfac(s):
    st=[(-1.30,12.10),(2.37,11.10),(7.04,10.98),(10.50,9.98),(15.16,10.98),(22.04,10.00),
        (26.70,9.86),(30.18,8.92),(34.86,9.84),(41.74,8.82),(46.39,8.73),(49.88,7.69),(54.53,8.72)]
    v=st[0][1]
    for s0,val in st:
        if s>=s0: v=val
    return v
def Rfac(s):
    st=[(-2.43,23.64),(8.44,25.38),(10.18,25.40),(10.51,26.01),(12.24,22.54),(28.15,24.19),
        (30.17,21.37),(47.85,23.11),(49.85,20.25)]
    v=st[0][1]
    for s0,val in st:
        if s>=s0: v=val
    return v

rooms=[]  # dict unit,type,poly,open(list of room idx open to)
def R(u,typ,t0,t1,s0,s1):
    rooms.append({'u':u,'typ':typ,'poly':box(t0,s0,t1,s1),'open':[]})
    return len(rooms)-1

# ---------------- ROOMS ----------------
# public stair landings (unit=None)
R(None,'corridor',15.0,18.61,7.36,12.34)   # bottom landing
R(None,'corridor',14.2,17.52,27.05,29.83)  # mid landing
R(None,'corridor',12.5,16.34,46.75,49.52)  # top landing

# UNIT 0  s[-2.42,7.36] 4.5 (3bed+living) target100
R(0,'bedroom',TL,16.0,-1.30,2.37)
R(0,'bedroom',TL,16.0,2.37,4.90)
R(0,'bedroom',TL,16.0,4.90,7.36)
R(0,'corridor',16.0,17.4,-2.42,7.36)
R(0,'living',17.4,TR,4.90,7.36)
R(0,'kitchen',17.4,20.0,-2.42,2.37)
R(0,'bathroom',20.0,TR,-2.42,2.37)
R(0,'bathroom',17.4,20.6,2.37,4.90)
R(0,'storeroom',20.6,TR,2.37,4.90)
# UNIT 1  chunk + slice[12.34,18.30] 3.5 (2bed) target87
R(1,'bedroom',TL,15.0,7.36,10.50)
R(1,'bathroom',TL,11.5,10.50,12.34)
R(1,'corridor',11.5,15.0,10.50,12.34)
R(1,'bedroom',TL,14.8,12.34,19.00)
R(1,'corridor',14.8,16.2,12.34,19.00)
R(1,'living',16.2,TR,15.30,19.00)
R(1,'kitchen',16.2,18.7,12.34,15.30)
R(1,'bathroom',18.7,TR,12.34,15.30)
# UNIT 4  slice[18.30,27.05] 3.5 (2bed) target81
R(4,'bedroom',TL,14.8,19.00,22.60)
R(4,'bedroom',TL,14.8,22.60,27.05)
R(4,'corridor',14.8,16.2,19.00,27.05)
R(4,'living',16.2,TR,22.60,27.05)
R(4,'kitchen',16.2,18.7,19.00,20.70)
R(4,'bathroom',18.7,20.6,19.00,20.70)
R(4,'storeroom',20.6,TR,19.00,20.70)
R(4,'corridor',16.2,TR,20.70,22.60)
# UNIT 3  chunk + slice[29.83,36.60] 3.5 (2bed) target81
R(3,'bedroom',TL,14.2,27.05,29.83)
R(3,'bathroom',TL,13.8,29.83,33.20)
R(3,'bedroom',TL,13.8,33.20,36.60)
R(3,'corridor',13.8,15.2,29.83,36.60)
R(3,'living',15.2,TR,33.20,36.60)
R(3,'kitchen',15.2,17.7,29.83,33.20)
R(3,'bathroom',17.7,TR,29.83,33.20)
# UNIT 5  slice[36.60,46.75] 3.5 (2bed) target93
R(5,'bedroom',TL,13.8,37.40,41.70)
R(5,'bedroom',TL,13.8,41.70,46.75)
R(5,'corridor',13.8,15.2,37.40,46.75)
R(5,'living',15.2,TR,41.70,46.75)
R(5,'kitchen',15.2,17.7,37.40,39.20)
R(5,'bathroom',17.7,19.6,37.40,39.20)
R(5,'storeroom',19.6,TR,37.40,39.20)
R(5,'corridor',15.2,19.6,39.20,41.70)
# UNIT 2  chunk + slice[49.52,59.32] 4.5 (3bed) target107
R(2,'bathroom',TL,11.0,46.75,49.52)
R(2,'storeroom',11.0,12.5,46.75,49.52)
R(2,'bedroom',TL,12.8,49.52,52.00)
R(2,'bedroom',TL,12.8,52.00,54.50)
R(2,'bedroom',TL,12.8,54.50,59.32)
R(2,'corridor',12.8,14.2,49.52,59.32)
R(2,'living',14.2,TR,54.50,59.32)
R(2,'kitchen',14.2,16.7,49.52,52.00)
R(2,'storeroom',16.7,TR,49.52,52.00)
R(2,'bathroom',14.2,16.7,52.00,54.50)
R(2,'bathroom',16.7,TR,52.00,54.50)

# ---------------- AUTO WALLS ----------------
def occupant(pt):
    pt=Point(pt)
    for i,r in enumerate(rooms):
        if r['poly'].contains(pt): return ('room',i)
    for i,(typ,cp) in enumerate(cores):
        if cp.contains(pt): return ('core',i)
    if O.contains(pt): return ('gap',)
    return ('out',)

eps=0.02
seg_map={}  # key rounded segment -> thickness
def add_seg(a,b,th):
    key=tuple(sorted([(round(a[0],3),round(a[1],3)),(round(b[0],3),round(b[1],3))]))
    seg_map[key]=max(seg_map.get(key,0),th)

for i,r in enumerate(rooms):
    coords=list(r['poly'].exterior.coords)
    for j in range(len(coords)-1):
        a=coords[j]; b=coords[j+1]
        mx=(a[0]+b[0])/2; my=(a[1]+b[1])/2
        if abs(a[0]-b[0])<1e-9:  # vertical edge t=const
            p1=(mx-eps,my); p2=(mx+eps,my)
        else:
            sx=min(max(mx,Lfac(my)+0.05),Rfac(my)-0.05)
            p1=(sx,my-eps); p2=(sx,my+eps)
        o1=occupant(p1); o2=occupant(p2)
        # determine th
        def isfacade(o):
            return o[0]=='out'
        if o1[0]=='room' and o2[0]=='room':
            if rooms[o1[1]]['u']==rooms[o2[1]]['u']:
                th=0.12
            else:
                th=0.15
        elif (o1[0]=='room' and o2[0]=='core') or (o2[0]=='room' and o1[0]=='core'):
            th=0.15
        elif (o1[0]=='room' and o2[0]=='gap') or (o2[0]=='room' and o1[0]=='gap'):
            th=0.12
        elif o1[0]=='out' or o2[0]=='out':
            continue  # facade
        else:
            continue
        add_seg(a,b,th)

# merge collinear segments into paths
from collections import defaultdict
# group by thickness and orientation
def merge_segments(seg_map):
    # build adjacency: segments sharing endpoint & collinear & same th
    segs=[(a,b,th) for (a,b),th in seg_map.items()]
    # horizontal (s const) and vertical (t const)
    paths=[]
    used=[False]*len(segs)
    # index by line
    hlines=defaultdict(list); vlines=defaultdict(list)
    for idx,(a,b,th) in enumerate(segs):
        if abs(a[1]-b[1])<1e-9:
            hlines[(round(a[1],3),th)].append((min(a[0],b[0]),max(a[0],b[0]),idx))
        else:
            vlines[(round(a[0],3),th)].append((min(a[1],b[1]),max(a[1],b[1]),idx))
    def chain(intervals):
        intervals=sorted(intervals)
        out=[]; cur=None
        for lo,hi,idx in intervals:
            if cur and lo<=cur[1]+1e-6:
                cur[1]=max(cur[1],hi); cur[2].append(idx)
            else:
                if cur: out.append(cur)
                cur=[lo,hi,[idx]]
        if cur: out.append(cur)
        return out
    for (s,th),ivs in hlines.items():
        for lo,hi,idxs in chain(ivs):
            paths.append(([(lo,s),(hi,s)],th))
    for (t,th),ivs in vlines.items():
        for lo,hi,idxs in chain(ivs):
            paths.append(([(t,lo),(t,hi)],th))
    return paths

wall_paths=merge_segments(seg_map)
# core walls
for typ,cp in cores:
    wall_paths.append((list(cp.buffer(0.075,join_style=2).exterior.coords),0.15))

# ---------------- SIMULATE ----------------
def simulate(wall_paths):
    region=O.buffer(-F)
    for typ,cp in cores: region=region.difference(cp)
    for pts,th in wall_paths:
        if th>0:
            region=region.difference(LineString(pts).buffer(th/2,cap_style=2,join_style=2))
    polys=[region] if region.geom_type=='Polygon' else list(region.geoms)
    return polys

polys=simulate(wall_paths)
# assign labels by room centroid containment
unit_area=defaultdict(float)
print("=== cells ===")
for p in sorted(polys,key=lambda q:-q.area):
    if p.area<0.05: continue
    c=p.representative_point()
    # find room whose poly contains c
    lab=None
    for r in rooms:
        if r['poly'].contains(c):
            lab=(r['typ'],r['u']); break
    if lab: unit_area[lab[1]]+=p.area
    print(f"{p.area:7.2f} ({c.x:6.2f},{c.y:6.2f}) {lab}")
print("=== unit net areas ===")
targets={0:100,1:87,2:107,3:81,4:81,5:93}
for u in sorted(unit_area, key=lambda x:(x is None, x)):
    if u is None: continue
    t=targets[u]; a=unit_area[u]
    print(f"unit {u}: {a:6.2f}  target {t}  range[{0.9*t:.1f},{1.1*t:.1f}]  {'OK' if 0.9*t<=a<=1.1*t else 'XX'}")
# coverage
built=unary_union([p for p in polys])
for typ,cp in cores: built=built.union(cp)
for pts,th in wall_paths:
    if th>0: built=built.union(LineString(pts).buffer(th/2,cap_style=2,join_style=2))
built=built.union(O.difference(O.buffer(-F)))
cov=built.intersection(O).area/O.area
print(f"coverage {cov*100:.2f}%  (need>=95)")
print("unused", O.area-built.intersection(O).area)

# ---------------- DOORS (t,s,width,kind) ----------------
doors_ts=[
 # unit0
 (20.0,7.285,1.0,'entrance'),
 (17.4,6.1,0.85,'room'),
 (16.0,0.5,0.85,'room'),(16.0,3.6,0.85,'room'),(16.0,6.1,0.85,'room'),
 (17.4,0.5,0.85,'room'),
 (17.4,3.6,0.85,'room'),(20.3,2.37,0.85,'room'),
 (20.6,3.6,0.85,'room'),
 # unit1
 (15.6,12.34,1.0,'entrance'),
 (14.8,15.6,0.85,'room'),(16.2,17.0,0.85,'room'),(16.2,13.8,0.85,'room'),
 (20.0,15.30,0.85,'room'),
 (15.0,9.0,0.85,'room'),(11.5,11.4,0.85,'room'),(15.0,11.4,0.85,'room'),(13.0,10.50,0.85,'room'),(14.9,12.34,0.85,'room'),
 (18.535,9.8,1.2,'room'),
 # unit4
 (20.0,26.975,1.0,'entrance'),
 (16.2,24.8,0.85,'room'),(14.8,20.8,0.85,'room'),(14.8,24.8,0.85,'room'),
 (16.2,19.8,0.85,'room'),(19.6,20.70,0.85,'room'),(16.2,21.6,0.85,'room'),(19.0,22.60,0.85,'room'),
 (21.5,20.70,0.85,'room'),
 # unit3
 (14.7,29.83,1.0,'entrance'),
 (13.8,34.9,0.85,'room'),(13.8,31.5,0.85,'room'),(15.2,34.9,0.85,'room'),
 (15.2,31.5,0.85,'room'),(19.5,33.20,0.85,'room'),
 (14.2,28.4,0.85,'room'),(17.445,28.4,1.2,'room'),(14.0,29.83,0.85,'room'),
 # unit5
 (18.5,46.675,1.0,'entrance'),
 (15.2,44.2,0.85,'room'),(13.8,39.5,0.85,'room'),(13.8,44.2,0.85,'room'),
 (15.2,38.3,0.85,'room'),(18.6,39.20,0.85,'room'),(19.6,38.3,0.85,'room'),
 (15.2,40.4,0.85,'room'),
 # unit2
 (13.5,49.52,1.0,'entrance'),
 (12.8,50.8,0.85,'room'),(12.8,53.2,0.85,'room'),(12.8,56.8,0.85,'room'),
 (14.2,56.8,0.85,'room'),(14.2,50.8,0.85,'room'),(14.2,53.2,0.85,'room'),
 (16.7,50.8,0.85,'room'),(16.7,53.2,0.85,'room'),
 (10.0,49.52,0.85,'room'),(16.265,48.1,1.2,'room'),(11.8,49.52,0.85,'room'),
]

# ---------------- CONNECTIVITY CHECK ----------------
def room_at(pt):
    pt=Point(pt)
    for i,r in enumerate(rooms):
        if r['poly'].contains(pt): return i
    return None
adj=defaultdict(set)
for (t,s,w,kind) in doors_ts:
    # find wall orientation: sample around
    cands=[]
    for dx,dy in [(0.03,0),(-0.03,0),(0,0.03),(0,-0.03)]:
        ri=room_at((t+dx,s+dy))
        if ri is not None: cands.append(ri)
    cands=list(set(cands))
    for a in cands:
        for b in cands:
            if a!=b:
                adj[a].add(b); adj[b].add(a)
# entrance count per unit
ent=defaultdict(int)
for (t,s,w,kind) in doors_ts:
    if kind=='entrance':
        for dx,dy in [(0.03,0),(-0.03,0),(0,0.03),(0,-0.03)]:
            ri=room_at((t+dx,s+dy))
            if ri is not None and rooms[ri]['u'] is not None:
                ent[rooms[ri]['u']]+=1; break
print("entrance counts", dict(ent))
# connectivity per unit via public rooms
from collections import deque
for u in range(6):
    idxs=[i for i,r in enumerate(rooms) if r['u']==u]
    if not idxs: continue
    seen={idxs[0]}; dq=deque([idxs[0]])
    while dq:
        x=dq.popleft()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); dq.append(y)
    missing=[i for i in idxs if i not in seen]
    print(f"unit {u} connected {len(seen)}/{len(idxs)}", "MISSING" if missing else "OK",
          [(rooms[i]['typ']) for i in missing])

# ---------------- EXPORT ----------------
def clip_path(pts):
    g=LineString(pts).intersection(O)
    segs=[]
    if g.is_empty: return segs
    if g.geom_type=='LineString': segs=[list(g.coords)]
    elif g.geom_type=='MultiLineString': segs=[list(x.coords) for x in g.geoms]
    return segs

out_walls=[]
for pts,th in wall_paths:
    for seg in clip_path(pts):
        if len(seg)>=2:
            out_walls.append({"path":[[round(x,2),round(y,2)] for x,y in (to_xy(p) for p in seg)],
                              "thickness":round(th,2)})
out_labels=[]
for p in polys:
    if p.area<0.05: continue
    c=p.representative_point()
    for r in rooms:
        if r['poly'].contains(c):
            xy=to_xy((c.x,c.y))
            lab={"at":[round(xy[0],2),round(xy[1],2)],"type":r['typ']}
            if r['u'] is not None: lab["unit"]=r['u']
            out_labels.append(lab); break
out_doors=[]
for (t,s,w,kind) in doors_ts:
    xy=to_xy((t,s))
    out_doors.append({"at":[round(xy[0],2),round(xy[1],2)],"width":w,"kind":kind})
json.dump({"facade":F,"walls":out_walls,"labels":out_labels,"doors":out_doors},
          open('layout.json','w'))
print("exported layout.json:", len(out_walls),"walls",len(out_labels),"labels",len(out_doors),"doors")
