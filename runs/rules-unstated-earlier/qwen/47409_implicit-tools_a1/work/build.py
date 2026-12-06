import json, math, itertools
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from collections import defaultdict

inp = json.load(open('/home/agent/work/input.json'))
d = (0.6040096014370102, -0.7969770394257942)
n = (0.7969770394257942, 0.6040096014370102)
def to_st(p): return (p[0]*d[0]+p[1]*d[1], p[0]*n[0]+p[1]*n[1])
def to_xy(s,t): return (s*d[0]+t*n[0], s*d[1]+t*n[1])
raw=[to_st(p) for p in inp['outline']]
s0=min(p[0] for p in raw); t0=min(p[1] for p in raw)
OUT=[(p[0]-s0,p[1]-t0) for p in raw]
outline=Polygon(OUT)
cores=[(c['type'],Polygon([(to_st(p)[0]-s0,to_st(p)[1]-t0) for p in c['polygon']])) for c in inp['cores']]
FAC=0.3
facade_band=outline.difference(outline.buffer(-FAC))

UP=[(0.0,8.02,16.567),(8.03,10.36,13.353),(10.37,10.87,14.653),(10.91,12.98,15.256),
    (12.98,16.04,16.399),(16.04,19.07,15.258),(19.14,25.83,14.652),(25.85,28.19,13.322),
    (28.46,34.87,14.632),(34.92,37.94,15.229),(37.94,41.05,16.38),(41.05,43.15,15.22),
    (43.15,43.56,14.63),(43.65,46.0,13.33),(46.1,54.03,16.565)]
def up_min(s1,s2):
    v=[t for a,b,t in UP if not(b<=s1 or a>=s2)]; return min(v) if v else 16.567

# boundaries
B1=5.3; B2=16.2; B3=22.95; B4=36.15; B5=49.5; PA=42.0
T1=4.7; T2=6.1; T3=13.06
PUB=[(B1,7.94,4.76,16.567),(7.94,10.55,4.76,6.0),
     (24.3,25.76,4.76,13.0),(25.76,28.36,4.76,6.0),(25.76,26.64,6.0,7.16),
     (PA,43.56,4.76,13.0),(43.56,B5,4.76,6.0)]
R=[]
def room(s1,s2,t1,t2,u,ty): R.append((s1,s2,t1,t2,u,ty))
# unit4 (3.5,76) end left
room(0,3.2,0,T1,4,'living'); room(3.2,B1,0,T1,4,'storeroom')
room(0,2.4,T1,8.6,4,'kitchen'); room(2.4,B1,T1,8.6,4,'corridor')
room(0,2.4,8.6,T3,4,'bathroom'); room(2.4,B1,8.6,T3,4,'bedroom')
room(0,B1,T3,16.567,4,'bedroom')
# unit0 (3.5,100)
room(B1,7.0,0,T1,0,'bathroom'); room(7.0,7.94,0,T1,0,'storeroom')
room(7.94,11.3,0,T1,0,'bedroom'); room(11.3,B2,0,T1,0,'living')
room(10.55,13.2,T1,9.0,0,'kitchen'); room(13.2,B2,T1,9.0,0,'corridor')
room(13.2,B2,9.0,15.258,0,'bedroom')
room(10.55,13.2,9.0,T3,0,'storeroom'); room(10.55,13.2,T3,14.353,0,'storeroom')
room(13.2,16.04,15.258,16.399,0,'storeroom'); room(10.91,12.98,14.353,15.256,0,'storeroom')
# unit2 (5.5,111)
room(16.2,19.6,0,T1,2,'bedroom'); room(19.6,B3,0,T1,2,'living')
room(B3,25.7,0,T1,2,'bedroom'); room(25.7,28.36,0,T1,2,'bedroom')
room(16.2,19.6,T1,9.0,2,'bedroom'); room(19.6,B3,T1,9.0,2,'corridor')
room(16.2,19.6,9.0,T3,2,'kitchen'); room(19.6,B3,9.0,T3,2,'bathroom')
room(16.2,19.07,T3,15.258,2,'storeroom'); room(19.07,B3,T3,14.652,2,'bathroom')
room(B3,25.76,T3,14.652,2,'storeroom')
# unit1 (3.5,101) zone D
room(28.36,31.6,0,T1,1,'bedroom'); room(31.6,B4,0,T1,1,'living')
room(28.36,31.6,T1,6.6,1,'corridor'); room(28.36,31.6,6.6,10.5,1,'bedroom'); room(28.36,31.6,10.5,T3,1,'bathroom')
room(31.6,B4,T1,9.5,1,'corridor'); room(31.6,B4,9.5,T3,1,'kitchen')
room(28.36,B4,T3,14.632,1,'storeroom')
# unit3 (5.5,111) zone E
room(B4,39.1,0,T1,3,'bedroom'); room(39.1,41.9,0,T1,3,'bedroom'); room(41.9,44.5,0,T1,3,'bedroom'); room(44.5,B5,0,T1,3,'living')
room(B4,37.8,T1,9.0,3,'bathroom'); room(37.8,39.1,T1,9.0,3,'storeroom')
room(39.1,PA,T1,9.0,3,'kitchen'); room(39.1,PA,9.0,T3,3,'corridor')
room(B4,39.1,9.0,14.93,3,'bedroom'); room(39.1,PA,T3,15.22,3,'bathroom')
room(PA,43.56,T3,14.92,3,'storeroom')
# unit5 (3.5,77) end right
room(46.22,B5,6.1,11.0,5,'storeroom')
room(B5,52.0,0,T1,5,'bedroom'); room(52.0,54.5,0,T1,5,'living')
room(B5,52.0,T1,9.0,5,'kitchen'); room(52.0,54.5,T1,9.0,5,'corridor')
room(B5,52.0,9.0,T3,5,'bathroom'); room(52.0,54.5,9.0,T3,5,'storeroom')
room(B5,53.0,T3,16.565,5,'bedroom')

# ---- walls from room edges ----
EPS=1e-6
def edges_of(r):
    s1,s2,t1,t2,u,ty=r
    return [('H',t1,s1,s2),('H',t2,s1,s2),('V',s1,t1,t2),('V',s2,t1,t2)]
edge_rooms=defaultdict(list)
for r in R:
    for e in edges_of(r): edge_rooms[e].append(r)
def other_side(e,r):
    s1,s2,t1,t2,u,ty=r; kind,c,a,b=e
    if kind=='H':
        out=-1 if abs(c-t1)<EPS else 1; probe=((a+b)/2,c+out*0.05)
    else:
        out=-1 if abs(c-s1)<EPS else 1; probe=(c+out*0.05,(a+b)/2)
    p=Point(probe)
    for r2 in R:
        if r2 is r: continue
        if box(r2[0],r2[2],r2[1],r2[3]).buffer(0.001).contains(p): return ('room',r2)
    for pb in PUB:
        if box(pb[0],pb[2],pb[1],pb[3]).buffer(0.001).contains(p): return ('pub',)
    for typ,cp in cores:
        if cp.buffer(0.02).contains(p): return ('core',)
    if outline.buffer(-FAC+0.06).contains(p): return ('inside',)
    if outline.buffer(0.05).contains(p): return ('facade',)
    return ('outside',)
walls=[]
def add_wall(p1,p2,th): walls.append((p1,p2,th))
seg_th={}
for e,rs in edge_rooms.items():
    kind,c,a,b=e; r=rs[0]; os_=other_side(e,r); th=None
    if os_[0]=='room': th=0.12 if os_[1][4]==r[4] else 0.2
    elif os_[0]=='pub': th=0.15
    elif os_[0]=='core': th=0.15
    elif os_[0]=='inside': th=0.12
    if th is not None:
        seg_th.setdefault((kind,round(c,4)),[]).append((a,b,th))
def merge(iv):
    out=[]; by=defaultdict(list)
    for a,b,th in iv: by[round(th,3)].append((a,b))
    for th,ls in by.items():
        ls.sort(); cur=None
        for a,b in ls:
            if cur and a<=cur[1]+1e-6: cur=(cur[0],max(cur[1],b))
            else:
                if cur: out.append((cur[0],cur[1],th))
                cur=(a,b)
        if cur: out.append((cur[0],cur[1],th))
    return out
for (kind,c),iv in seg_th.items():
    for a,b,th in merge(iv):
        if kind=='H': add_wall((a,c),(b,c),th)
        else: add_wall((c,a),(c,b),th)
# public walls
add_wall((B1,4.7),(B1,13.06),0.2); add_wall((7.94,6.1),(7.94,13.06),0.15)
add_wall((B1,4.7),(10.55,4.7),0.12)
add_wall((7.94,6.1),(10.55,6.1),0.2); add_wall((10.55,4.7),(10.55,6.1),0.2)
add_wall((7.94,7.27),(8.78,7.27),0.35)
add_wall((B3,4.7),(B3,13.06),0.2); add_wall((25.76,7.16),(25.76,13.06),0.15)
add_wall((B3,13.06),(25.76,13.06),0.12); add_wall((B3,4.7),(28.36,4.7),0.12)
add_wall((26.64,6.1),(28.36,6.1),0.2); add_wall((28.36,4.7),(28.36,6.1),0.2)
add_wall((25.76,7.16),(26.64,7.16),0.2); add_wall((26.64,6.1),(26.64,7.83),0.15)
add_wall((PA,4.7),(PA,13.06),0.2); add_wall((43.56,6.1),(43.56,13.06),0.15)
add_wall((PA,13.06),(43.56,13.06),0.12); add_wall((PA,4.7),(46.22,4.7),0.12)
add_wall((43.56,6.1),(B5,6.1),0.2); add_wall((B5,4.7),(B5,6.1),0.2)
add_wall((46.22,4.7),(B5,4.7),0.12)
add_wall((46.22,6.1),(B5,6.1),0.2)
add_wall((43.56,7.27),(43.694,7.27),0.35); add_wall((45.23,7.27),(46.12,7.27),0.35)
add_wall((45.23,6.1),(45.23,7.85),0.15); add_wall((43.694,6.1),(43.694,7.85),0.15)
add_wall((7.94,13.06),(10.55,13.06),0.12); add_wall((25.76,13.06),(28.36,13.06),0.12)
add_wall((43.56,13.06),(46.22,13.06),0.12)
# seal unit0 above stair C region s[7.94,10.55] t[13.06,..] facade 13.35 -> cap wall already; unit0 storeroom above passage only.
# unit2 left boundary wall at 16.2 vs unit0 right B2=16.0 -> gap 0.2 between units? need demising wall continuous
# fix: set B2=16.2 so units share edge
labels=[]
for s1,s2,t1,t2,u,ty in R: labels.append(((s1+s2)/2,(t1+t2)/2,ty,u))
labels += [( (B1+7.94)/2,9.0,'corridor',None),(6.6,14.8,'corridor',None),(9.2,5.4,'corridor',None),
           ((B3+25.76)/2,9.0,'corridor',None),(27.4,5.4,'corridor',None),
           ((PA+43.56)/2,9.0,'corridor',None),(44.9,5.4,'corridor',None)]
doors=[]
def door(s,t,w,k): doors.append((s,t,w,k))
door(B1,7.5,1.0,'entrance'); door(10.55,5.4,1.0,'entrance')
door(B3,7.0,1.0,'entrance'); door(28.36,5.5,1.0,'entrance')
door(PA,11.5,1.0,'entrance'); door(B5,5.4,1.0,'entrance')
door(7.94,10.0,1.2,'room'); door(25.76,10.0,1.2,'room'); door(43.56,10.0,1.2,'room')
door(9.5,6.1,1.1,'room'); door(27.4,6.1,1.1,'room'); door(44.4,6.1,1.1,'room')

# verify
lines=[LineString([p1,p2]) for p1,p2,th in walls]
inner=outline.buffer(-FAC); lines.append(inner.exterior)
for typ,cp in cores: lines.append(cp.exterior)
faces=list(polygonize(unary_union(lines)))
unit_areas=defaultdict(float); face_info=[]; unl=[]
for f in faces:
    lab=None
    for (ls,lt,ty,u) in labels:
        if f.contains(Point(ls,lt)): lab=(ty,u); break
    if lab is None: unl.append(f); continue
    net=f.difference(facade_band)
    for p1,p2,th in walls:
        if th>0: net=net.difference(LineString([p1,p2]).buffer(th/2,cap_style=2))
    for typ,cp in cores: net=net.difference(cp)
    face_info.append((lab,net.area,f))
    if lab[1] is not None: unit_areas[lab[1]]+=net.area
targets={0:100,1:101,2:111,3:111,4:76,5:77}
for u in sorted(targets): print('unit',u,'net %.1f'%unit_areas[u],'target',targets[u],'diff %+.1f'%(unit_areas[u]-targets[u]))
print('unlabeled>0.3:',[(round(f.area,2),tuple(round(v,2) for v in f.centroid.coords[0])) for f in unl if f.area>0.3])
cnt=defaultdict(lambda: defaultdict(int))
for (ty,u),a,f in face_info:
    if u is not None: cnt[u][ty]+=1
for u in sorted(cnt): print(u,dict(cnt[u]))
json.dump({'walls':walls,'labels':labels,'doors':doors,'rooms':R,'pub':PUB,'B':[B1,B2,B3,B4,B5]},open('/home/agent/work/layout_st.json','w'))

# ================= doors: adjacency + connectivity =================
from shapely.geometry import MultiLineString
# map face -> label
face_lab={}
for (ty,u),a,f in face_info: face_lab[f]=(ty,u)
# also public faces labelled corridor None already in face_info
faces_all=[f for (lab,a,f) in face_info]
def lab_of(f): return face_lab.get(f)
# adjacency via shared boundary on walls
wall_union=unary_union([LineString([p1,p2]) for p1,p2,th in walls if th>0])
adj=defaultdict(list)  # face idx -> list of (face idx, door point)
for i in range(len(faces_all)):
    for j in range(i+1,len(faces_all)):
        f1=faces_all[i]; f2=faces_all[j]
        sh=f1.boundary.intersection(f2.boundary)
        if sh.is_empty: continue
        segs=[]
        if sh.geom_type=='LineString': segs=[sh]
        elif sh.geom_type=='MultiLineString': segs=list(sh.geoms)
        for s in segs:
            if s.length>0.5 and wall_union.buffer(0.06).contains(s):
                pt=s.interpolate(s.length*0.5)
                adj[i].append((j,(pt.x,pt.y),s)); adj[j].append((i,(pt.x,pt.y),s))
                break
# door edges set
def door_edge(s,t):
    p=Point(s,t)
    for i in range(len(faces_all)):
        for j,pt,seg in adj[i]:
            if seg.distance(p)<0.06: return (min(i,j),max(i,j))
    return None
# build graph from existing doors
graph=defaultdict(set)
door_pts=[]
core_doors=[d for d in doors if d[3]=='room' and abs(d[1]-6.1)<0.01 or (d[3]=='room' and abs(d[0]-7.94)<0.01 and abs(d[1]-10)<0.01) or (d[3]=='room' and abs(d[0]-25.76)<0.01 and abs(d[1]-10)<0.01) or (d[3]=='room' and abs(d[0]-43.56)<0.01 and abs(d[1]-10)<0.01)]
for (s,t,w,k) in doors:
    if (s,t,w,k) in core_doors:
        door_pts.append((s,t,w,k)); continue
    e=door_edge(s,t)
    if e is None:
        print('DOOR NOT ON ADJACENCY',s,t,k); continue
    graph[e[0]].add(e[1]); graph[e[1]].add(e[0]); door_pts.append((s,t,w,k))
# find public faces (corridor None) and stair cores
pub_idx=[i for i,f in enumerate(faces_all) if lab_of(f)==('corridor',None)]
# BFS from public over existing doors
seen=set(pub_idx); stack=list(pub_idx)
while stack:
    x=stack.pop()
    for y in graph[x]:
        if y not in seen: seen.add(y); stack.append(y)
# for each unit room not seen, connect via adjacency to a seen face of same unit or public
added=[]
changed=True
while changed:
    changed=False
    for i,f in enumerate(faces_all):
        if i in seen: continue
        lab=lab_of(f)
        if lab is None or lab[1] is None: continue
        for j,pt,seg in adj[i]:
            if j in seen:
                lj=lab_of(faces_all[j])
                if lj and lj[1]==lab[1]:
                    graph[i].add(j); graph[j].add(i); seen.add(i); seen.add(j)
                    added.append((pt[0],pt[1],0.8,'room')); changed=True
                    break
    # propagate
    stack=list(seen)
    while stack:
        x=stack.pop()
        for y in graph[x]:
            if y not in seen: seen.add(y); stack.append(y)
doors=door_pts+added
# report unreachable
unreach=[lab_of(faces_all[i]) for i in range(len(faces_all)) if i not in seen and lab_of(faces_all[i])]
print('unreachable rooms:',unreach)
print('total doors',len(doors),'added',len(added))
json.dump({'walls':walls,'labels':labels,'doors':doors,'rooms':R,'pub':PUB,'B':[B1,B2,B3,B4,B5]},open('/home/agent/work/layout_st.json','w'))
