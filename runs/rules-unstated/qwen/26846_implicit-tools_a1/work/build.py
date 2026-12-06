import math, json, sys
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import polygonize, unary_union, split
from shapely import affinity

OUT = [[1.73,13.11],[2.0,13.32],[2.63,13.8],[0.13,17.07],[0.0,17.24],[2.11,18.86],[2.28,18.63],[2.58,18.86],[4.94,20.67],[4.93,20.68],[5.04,20.77],[5.05,20.75],[8.6,23.47],[8.6,23.48],[8.9,23.71],[12.08,19.56],[12.09,19.57],[12.17,19.47],[12.3,19.57],[14.21,17.07],[14.57,17.34],[14.74,17.48],[14.73,17.5],[15.03,17.73],[15.05,17.71],[15.29,17.41],[15.28,17.4],[17.09,15.04],[16.79,14.81],[16.4,14.51],[16.26,14.41],[18.17,11.91],[18.03,11.8],[18.12,11.7],[22.2,6.36],[22.14,6.32],[22.15,6.31],[21.38,5.73],[13.94,0.03],[13.94,0.04],[13.89,0.0],[10.52,4.39],[9.19,3.37],[6.33,7.11],[6.51,7.24],[4.77,9.52],[4.61,9.4],[4.59,9.38]]
CORE = [[14.98,17.17],[16.55,15.11],[15.14,14.04],[14.16,13.28],[12.58,15.33],[13.65,16.15]]
TH = math.atan2(6.31, 8.26)
C, S = math.cos(TH), math.sin(TH)
def rot(p): x,y=p; return (x*C+y*S, -x*S+y*C)
def unrot(p): u,v=p; return (u*C-v*S, u*S+v*C)

FAC = 0.3
outline = Polygon(OUT)
inner = outline.buffer(-FAC, join_style=2)
core = Polygon(CORE)
# work in rotated frame
inner_r = Polygon([rot(p) for p in OUT]).buffer(-FAC, join_style=2)
core_r = Polygon([rot(p) for p in CORE])

WALLS = []   # (path_uv, thickness)
LABELS = []  # (point_uv, type, unit)
DOORS = []   # (point_uv, width, kind)

def W(path, t): WALLS.append((path, t))
def L(p, t, u=None): LABELS.append((p, t, u))
def D(p, w, k): DOORS.append((p, w, k))

# ---------------- design (rotated coords) ----------------
VD = 0.9          # demising unit0/unit1 left of corridor
CU0, CU1 = 17.9, 19.2   # corridor u range
CV0, CV1 = 1.0, 5.6     # corridor v range

# core ring (inner face = core boundary)
cr = core_r.buffer(0.1, join_style=2)
W(list(cr.exterior.coords), 0.2)

# corridor walls
W([(CU0,VD),(CU0,CV1)], 0.2)
W([(CU1,CV0),(CU1,CV1)], 0.2)
W([(CU0,CV0),(CU1,CV0)], 0.2)
W([(CU0,CV1),(CU1,CV1)], 0.2)
L((18.55,3.3),'corridor',None)
D((CU1,3.2),0.9,'room')   # corridor -> stair

# demising unit0 / unit1 (left of corridor)
W([(8.9,VD),(CU0,VD)], 0.2)

# ---- unit 0 ----
W([(14.0,-8.6),(14.0,VD)], 0.12)          # bedrooms | living
W([(8.9,-2.9),(14.0,-2.9)], 0.12)         # bed split
W([(14.0,-1.9),(16.6,-1.9)], 0.0)         # open kitchen
W([(16.6,-1.9),(19.2,-1.9)], 0.12)
W([(16.6,-1.9),(16.6,VD)], 0.12)          # kitchen | hall
W([(19.2,-5.4),(19.2,CV0)], 0.12)         # living | right rooms
W([(19.2,-1.9),(21.6,-1.9)], 0.12)
W([(16.5,-5.55),(21.6,-5.55)], 0.3)       # living | loggia
W([(16.5,-8.6),(16.5,-5.55)], 0.3)        # loggia side

L((11.8,-0.6),'bedroom',0)
L((12.3,-6.3),'bedroom',0)
L((15.2,-0.5),'kitchen',0)
L((17.9,-0.5),'corridor',0)
L((20.2,0.0),'bathroom',0)
L((20.2,-3.5),'storeroom',0)
L((16.0,-3.6),'living',0)
L((18.9,-6.8),'balcony',0)

D((18.55,CV0),1.0,'entrance')
D((14.0,-2.4),0.85,'room')     # bed a -> living
D((14.0,-4.6),0.85,'room')     # bed b -> living
D((16.6,-0.9),0.85,'room')     # kitchen -> hall
D((17.9,-1.9),0.9,'room')      # hall -> living
D((19.2,-0.5),0.85,'room')     # hall -> bath
D((19.2,-3.5),0.85,'room')     # living -> storage
D((18.5,-5.55),1.2,'room')     # living -> loggia

# ---- unit 1 ----
W([(13.3,VD),(13.3,13.6)], 0.12)          # bedrooms | rest
W([(8.9,5.0),(13.3,5.0)], 0.12)
W([(8.9,9.2),(13.3,9.2)], 0.12)
W([(13.3,3.6),(17.9,3.6)], 0.12)          # hall south
W([(15.6,VD),(15.6,3.6)], 0.12)           # bath1 | bath2
W([(13.3,6.6),(21.6,6.6)], 0.12)          # living south
W([(19.2,4.65),(19.2,6.6)], 0.12)         # storage west (above corridor)
W([(13.3,10.4),(16.3,10.4)], 0.0)         # open kitchen
W([(16.3,10.4),(16.3,13.6)], 0.12)
W([(17.3,10.1),(21.6,10.1)], 0.3)         # loggia south
W([(17.3,10.1),(17.3,13.6)], 0.3)         # loggia west

L((11.4,2.9),'bedroom',1)
L((11.4,7.1),'bedroom',1)
L((11.6,11.3),'bedroom',1)
L((14.4,2.2),'bathroom',1)
L((16.7,2.2),'bathroom',1)
L((15.5,5.1),'corridor',1)
L((20.2,5.6),'storeroom',1)
L((17.0,8.5),'living',1)
L((14.7,11.8),'kitchen',1)
L((19.2,11.8),'balcony',1)

D((CU0,4.9),1.0,'entrance')
D((13.3,4.3),0.85,'room')   # bed1 -> hall
D((13.3,6.0),0.85,'room')   # bed2 -> hall
D((13.3,9.8),0.85,'room')   # bed3 -> living
D((14.4,3.6),0.8,'room')    # bath1 -> hall
D((16.7,3.6),0.8,'room')    # bath2 -> hall
D((15.5,6.6),0.9,'room')    # hall -> living
D((19.2,6.1),0.8,'room')    # hall -> storage
D((18.8,10.1),1.2,'room')   # living -> loggia

# ---------------- compute ----------------
def band(path, t):
    if t <= 0: return None
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

bands = [band(p,t) for p,t in WALLS if t>0]
solid = unary_union([core_r]+[b for b in bands if b])
free = inner_r.difference(solid)
# split by zero-thickness walls
zero = [LineString(p) for p,t in WALLS if t==0]
pieces = []
for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]):
    cur = [g]
    for ln in zero:
        nxt=[]
        for pc in cur:
            if pc.intersects(ln):
                try:
                    r = split(pc, ln)
                    nxt.extend(r.geoms if r.geom_type=='GeometryCollection' else [r])
                except Exception:
                    nxt.append(pc)
            else: nxt.append(pc)
        cur=nxt
    pieces.extend([p for p in cur if p.geom_type=='Polygon' and p.area>0.05])

print("num faces", len(pieces))
tot=0
unit_area={0:0.0,1:0.0}
used=[]
for p in pieces:
    lab=None
    for pt,t,u in LABELS:
        if p.contains(Point(pt)):
            lab=(t,u); break
    a=p.area
    if lab:
        used.append(p)
        if lab[1] is not None and lab[0]!='balcony':
            unit_area[lab[1]]+=a
        print("%-10s u=%s  area=%6.2f  centroid=(%.2f,%.2f)"%(lab[0],lab[1],a,p.centroid.x,p.centroid.y))
    else:
        print("UNLABELED area=%6.2f centroid=(%.2f,%.2f)"%(a,p.centroid.x,p.centroid.y))
    tot+=a
print("unit net:", {k:round(v,2) for k,v in unit_area.items()})
covered = unary_union(used+[core_r]+[b for b in bands if b]+[inner_r.difference(inner_r)] )
cov = unary_union(used+[core_r]+[b for b in bands if b]).intersection(outline.buffer(0))
# coverage incl facade band = outline minus unlabeled
unl = [p for p in pieces if not any(p.contains(Point(pt)) for pt,_,_ in LABELS)]
unl_area = sum(p.area for p in unl)
print("unlabeled free area", round(unl_area,2), "coverage approx", round(100*(outline.area-unl_area)/outline.area,2),"%")
# check labels clear of walls
for pt,t,u in LABELS:
    q=Point(pt)
    if solid.contains(q) or not inner_r.contains(q):
        print("BAD LABEL", pt, t, u)

# ---------------- door checks + connectivity ----------------
def face_of(pt):
    q=Point(pt)
    for i,p in enumerate(pieces):
        if p.contains(q): return i
    return None

face_label={}
for i,p in enumerate(pieces):
    for pt,t,u in LABELS:
        if p.contains(Point(pt)):
            face_label[i]=(t,u); break

edges=[]
print("--- doors ---")
for pt,w,k in DOORS:
    q=Point(pt)
    hit=None
    for path,t in WALLS:
        ln=LineString(path)
        if ln.distance(q)<1e-6:
            # perpendicular direction
            coords=list(path)
            for a,b in zip(coords[:-1],coords[1:]):
                seg=LineString([a,b])
                if seg.distance(q)<1e-6:
                    dx,dy=b[0]-a[0],b[1]-a[1]
                    lnlen=math.hypot(dx,dy)
                    nx,ny=-dy/lnlen,dx/lnlen
                    off=t/2+0.03
                    f1=face_of((pt[0]+nx*off,pt[1]+ny*off))
                    f2=face_of((pt[0]-nx*off,pt[1]-ny*off))
                    # width fits?
                    pa=math.hypot(pt[0]-a[0],pt[1]-a[1]); pb=math.hypot(pt[0]-b[0],pt[1]-b[1])
                    fit = pa>=w/2-1e-6 and pb>=w/2-1e-6
                    hit=(t,f1,f2,fit)
                    break
        if hit: break
    if not hit:
        print("DOOR NOT ON WALL", pt, k); continue
    t,f1,f2,fit=hit
    l1=face_label.get(f1); l2=face_label.get(f2)
    print("door",pt,k,"w",w,"t",t,"fit",fit,"|",l1,"<->",l2)
    if f1 is not None and f2 is not None:
        edges.append((f1,f2))
    if not fit: print("  !! door width overruns wall segment")

# connectivity graph incl core
import collections
adj=collections.defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
# zero-thickness walls = open connections
for path,t in WALLS:
    if t==0:
        ln=LineString(path)
        dx,dy=path[-1][0]-path[0][0],path[-1][1]-path[0][1]
        n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        mid=((path[0][0]+path[-1][0])/2,(path[0][1]+path[-1][1])/2)
        f1=face_of((mid[0]+nx*0.03,mid[1]+ny*0.03)); f2=face_of((mid[0]-nx*0.03,mid[1]-ny*0.03))
        if f1 is not None and f2 is not None:
            adj[f1].add(f2); adj[f2].add(f1)
# core adjacency: doors touching core ring handled via face_of None; add manually stair door
# find public corridor face
pub=[i for i,l in face_label.items() if l==('corridor',None)]
def reachable(start):
    seen={start}; st=[start]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
print("--- connectivity ---")
for u in (0,1):
    faces=[i for i,l in face_label.items() if l[1]==u]
    # entrance face: unit side of entrance door
    ent=None
    for pt,w,k in DOORS:
        if k=='entrance':
            for path,t in WALLS:
                if LineString(path).distance(Point(pt))<1e-6:
                    pass
    # just check all unit faces in one component
    comps=[]
    rem=set(faces)
    while rem:
        s=rem.pop(); r=reachable(s)&set(faces)
        comps.append(r); rem-=r
    print("unit",u,"faces",len(faces),"components",len(comps))
if pub:
    r=reachable(pub[0])
    print("public corridor component size",len(r))

# ---------------- export JSON ----------------
def r2(p): return [round(p[0],2), round(p[1],2)]
clip = Polygon([rot(p) for p in OUT]).buffer(-0.05, join_style=2)
def clip_path(path):
    ln=LineString(path)
    inter=ln.intersection(clip)
    if inter.geom_type=='LineString': return list(inter.coords)
    if inter.geom_type=='MultiLineString':
        return list(max(inter.geoms,key=lambda g:g.length).coords)
    return path
out={"facade":FAC,
     "walls":[{"path":[r2(unrot(p)) for p in clip_path(path)],"thickness":t} for path,t in WALLS],
     "labels":[{"at":r2(unrot(pt)),"type":t,**({"unit":u} if u is not None else {})} for pt,t,u in LABELS],
     "doors":[{"at":r2(unrot(pt)),"width":w,"kind":k} for pt,w,k in DOORS]}
with open("layout.json","w") as f:
    json.dump(out,f)
print("wrote layout.json")
