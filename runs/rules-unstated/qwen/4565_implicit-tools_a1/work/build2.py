import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

th = math.atan(0.264); C, S = math.cos(th), math.sin(th)
def L2XY(p):
    a,b=p; a-=2.4; b+=9.0
    return (round(C*a+S*b,2), round(-S*a+C*b,2))
OUT=[[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
CORES=[[[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],[[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]]]
PROG={0:63,1:63,2:70,3:52,4:70,5:53}
outline=Polygon(OUT); cores=[Polygon(c) for c in CORES]
FACADE=0.30; DEM=0.18; PART=0.10
facade_band=outline.difference(outline.buffer(-FACADE))

def rect(s0,t0,s1,t1): return [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]
# rooms: (polygon, type, unit, open_edges set of ((p),(q)) frozenset)
ROOMS=[]
def R(poly,t,u,open_edges=None,labpt=None): ROOMS.append((poly,t,u,open_edges or set(),labpt))
def oe(a,b): return frozenset((tuple(a),tuple(b)))

# UNIT 0 [0,7.42]x[0,9.47]
R(rect(0,0,3.6,1.6),'storeroom',0)
R(rect(0,1.6,3.6,5.6),'bedroom',0)
R(rect(0,5.6,3.6,9.47),'bedroom',0)
R([(3.6,0),(7.42,0),(7.42,5.6),(5.6,5.6),(3.6,5.6)],'living',0,{oe((3.6,5.6),(5.6,5.6))})
R(rect(3.6,5.6,5.6,7.6),'kitchen',0,{oe((3.6,5.6),(5.6,5.6))})
R(rect(5.6,5.6,7.42,7.6),'bathroom',0)
R(rect(3.6,7.6,7.42,9.47),'corridor',0)
# UNIT 3 [0,13.05]x[9.47,14]
R(rect(0,9.47,3.4,14),'bedroom',3)
R(rect(3.4,9.47,5.6,11.6),'bathroom',3)
R([(3.4,14),(13.05,14),(13.05,11.6),(9.6,11.6),(9.6,9.47),(5.6,9.47),(5.6,11.6),(3.4,11.6)],'living',3)
R(rect(9.6,9.47,13.05,11.6),'kitchen',3,{oe((9.6,9.47),(9.6,11.6))})
# UNIT 5 [23.52,36.6]x[9.5,14]
R(rect(33.2,9.5,36.6,14),'bedroom',5)
R([(23.52,14),(33.2,14),(33.2,11.6),(31.0,11.6),(31.0,9.5),(27.0,9.5),(27.0,11.6),(23.52,11.6)],'living',5)
R(rect(31.0,9.5,33.2,11.6),'bathroom',5)
R(rect(23.52,9.5,27.0,11.6),'kitchen',5,{oe((27.0,9.5),(27.0,11.6))})
# PUBLIC CORRIDOR (north s13.05-23.52 t9.5-14 + mid s14.51-22.05 t7.37-9.5); all edges open (walls come from DEM)
_corr=[(13.05,14),(23.52,14),(23.52,9.5),(22.05,9.5),(22.05,7.37),(14.51,7.37),(14.51,9.5),(13.05,9.5)]
R(_corr,'corridor',None,{oe(_corr[i],_corr[(i+1)%len(_corr)]) for i in range(len(_corr))})
# UNIT 4 [28,36.6]x[0,9.5]
R(rect(28,0,31.4,4.8),'bedroom',4)
R(rect(31.4,0,34.6,4.8),'bedroom',4)
R(rect(34.6,2.4,36.6,4.8),'bathroom',4)
R(rect(34.6,0,36.6,2.4),'storeroom',4)
R(rect(28,4.8,30.8,6.8),'kitchen',4,{oe((28,6.8),(30.8,6.8))})
R([(30.8,4.8),(36.6,4.8),(36.6,9.5),(28,9.5),(28,6.8),(30.8,6.8)],'living',4,{oe((28,6.8),(30.8,6.8))})
# UNIT 1
R([(7.42,0),(10.8,0),(10.8,5.0),(9.0,5.0),(9.0,7.37),(7.42,7.37)],'living',1)
R(rect(10.8,0,14.0,3.8),'bedroom',1)
R(rect(14.0,0,17.45,3.8),'bedroom',1)
R([(9.0,5.0),(10.8,5.0),(10.8,3.8),(17.45,3.8),(17.45,5.0),(12.0,5.0),(12.0,7.37),(9.0,7.37)],'corridor',1,None,(14.0,4.4))
R([(12.0,5.0),(14.51,5.0),(14.51,6.0),(13.05,6.0),(13.05,7.37),(12.0,7.37)],'kitchen',1,None,(12.5,6.2))
R(rect(14.51,5.0,16.0,7.37),'bathroom',1)
R(rect(16.0,5.0,17.45,7.37),'storeroom',1)
# UNIT 2
R([(17.45,0),(21.0,0),(21.0,5.4),(19.2,5.4),(19.2,7.39),(17.45,7.39)],'living',2)
R(rect(21.0,0,24.4,4.2),'bedroom',2)
R(rect(24.4,0,28.0,4.2),'bedroom',2)
R([(19.2,5.4),(21.0,5.4),(21.0,4.2),(28.0,4.2),(28.0,5.4),(22.05,5.4),(22.05,7.37),(19.2,7.37)],'corridor',2,None,(24.5,4.8))
R([(22.05,5.4),(24.6,5.4),(24.6,7.39),(23.52,7.39),(23.52,6.01),(22.05,6.01)],'kitchen',2,None,(24.0,6.4))
R(rect(24.6,5.4,26.2,7.39),'bathroom',2)
R(rect(26.2,5.4,28.0,7.39),'storeroom',2)

# demising / core / corridor boundary walls (local paths)
DEM_WALLS=[
 [(0,9.47),(7.42,9.47)],[(7.42,0),(7.42,9.47)],
 [(7.42,9.47),(13.05,9.47)],[(13.05,9.47),(13.05,14.0)],
 [(7.42,7.37),(13.05,7.37)],[(13.05,7.37),(13.05,6.0)],[(13.05,6.0),(14.51,6.0)],[(14.51,6.0),(14.51,7.37)],
 [(14.51,7.37),(17.45,7.37)],[(17.45,0),(17.45,7.37)],
 [(17.45,7.37),(22.05,7.37)],[(22.05,7.37),(22.05,6.01)],[(22.05,6.01),(23.52,6.01)],[(23.52,6.01),(23.52,7.39)],
 [(23.52,7.39),(28.0,7.39)],[(28.0,0),(28.0,7.39)],
 [(28.0,7.39),(28.0,9.5)],[(28.0,9.5),(36.6,9.5)],
 [(23.52,9.5),(29.13,9.5)],[(23.52,9.5),(23.52,14.0)],
]
# corridor boundary walls (corridor north s12.05-24.65 t9.5-14 ; mid s14.51-22.05 t7.37-9.5)
CORR_WALLS=[
 [(12.05,9.5),(13.05,9.5)],  # above arm1? this is corridor south edge over arm1 -> OPEN (no wall). skip
]
# Actually corridor south edge: s12.05-13.05 over arm1 (open), s13.05-14.51 over flight1 (open),
# s14.51-22.05 over corridor mid (open), s22.05-23.52 over flight2 (open), s23.65-24.65 over arm2 (open).
# corridor mid west s14.51 (flight1, open), east s22.05 (flight2 open). north t14 facade.
# So corridor needs NO extra walls except where it meets units (already demising above).

# build wall geometry
wall_polys=[]; zero_lines=[]
def add_edge(a,b,t):
    A=L2XY(a); B=L2XY(b)
    if t<=0:
        zero_lines.append(LineString([A,B])); return
    wall_polys.append(LineString([A,B]).buffer(t/2,cap_style=2,join_style=2))
# room rings
for poly,t,u,opens,labpt in ROOMS:
    n=len(poly)
    for i in range(n):
        a=poly[i]; b=poly[(i+1)%n]
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if facade_band.contains(Point(L2XY(mid))): continue
        et=0 if oe(a,b) in opens else PART
        add_edge(a,b,et)
for p in DEM_WALLS:
    for i in range(len(p)-1): add_edge(p[i],p[i+1],DEM)
walls_u=unary_union(wall_polys)
# epsilon buffers for zero lines to split faces
eps=unary_union([l.buffer(0.004,cap_style=2) for l in zero_lines]) if zero_lines else Polygon()
cores_u=unary_union(cores)
blocked=unary_union([facade_band,walls_u,cores_u,eps])
free=outline.difference(blocked)
faces=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
def face_at(pt):
    p=Point(L2XY(pt))
    for f in faces:
        if f.contains(p): return f
    return None
# label point = room centroid-ish (use representative point)
net={u:0.0 for u in PROG}; labels=[]; seen={}
for poly,t,u,opens,labpt in ROOMS:
    rp=Point(L2XY(labpt)) if labpt else Polygon([L2XY(p) for p in poly]).representative_point()
    # convert back to local for label? we store xy directly
    f=None
    for fc in faces:
        if fc.contains(rp): f=fc; break
    if f is None:
        print('NO FACE for room',t,u,poly); continue
    key=id(f)
    if key in seen:
        print('DUP face',t,u,'shared with',seen[key]);
    seen[key]=(t,u)
    if u is not None: net[u]+=f.area
    labels.append((rp,t,u,f.area))
print('=== net ===')
for u in PROG: print(f'u{u}: {net[u]:.1f} / {PROG[u]}  ({100*(net[u]-PROG[u])/PROG[u]:+.1f}%)')
cor=sum(a for rp,t,u,a in labels if t=='corridor' and u is None)
print('corridor',round(cor,1))
lab_faces=set()
for rp,t,u,a in labels:
    for fc in faces:
        if fc.contains(rp): lab_faces.add(id(fc)); break
unused=[f for f in faces if id(f) not in lab_faces]
def XY2L(p):
    x,y=p; return (round(C*x-S*y+2.4,2), round(S*x+C*y-9.0,2))
print('unused faces',[(round(f.area,2), XY2L(f.centroid.coords[0])) for f in unused])
print('--- unit4 faces ---')
for f in faces:
    cl=XY2L(f.centroid.coords[0])
    if 27.5<cl[0]<37 and -0.5<cl[1]<10:
        print(round(f.area,2), cl)
covered=outline.area-sum(f.area for f in unused)
print('coverage',round(100*covered/outline.area,2))
print('faces',len(faces),'rooms',len(ROOMS))

# ================= EXPORT =================
def key(a,b):
    A=tuple(round(v,2) for v in a); B=tuple(round(v,2) for v in b)
    return frozenset((A,B))
edge_t={}
def set_edge(a,b,t,force_max=False):
    k=key(a,b)
    if k not in edge_t: edge_t[k]=t
    else: edge_t[k]=max(edge_t[k],t) if force_max else min(edge_t[k],t)
for poly,t,u,opens,labpt in ROOMS:
    n=len(poly)
    for i in range(n):
        a=poly[i]; b=poly[(i+1)%n]
        mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
        if facade_band.contains(Point(L2XY(mid))): continue
        et=0 if oe(a,b) in opens else PART
        set_edge(a,b,et)
for p in DEM_WALLS:
    for i in range(len(p)-1): set_edge(p[i],p[i+1],DEM,force_max=True)
walls=[]
for k,t in edge_t.items():
    a,b=tuple(k)
    walls.append({"path":[list(L2XY(a)),list(L2XY(b))],"thickness":round(t,2)})
labels=[]
for poly,t,u,opens,labpt in ROOMS:
    rp=Point(L2XY(labpt)) if labpt else Polygon([L2XY(p) for p in poly]).representative_point()
    d={"at":[round(rp.x,2),round(rp.y,2)],"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)
DOORS=[
 ((7.42,8.4),0.95,'entrance'),((10.0,7.37),0.95,'entrance'),((20.1,7.37),0.95,'entrance'),
 ((8.5,9.47),0.95,'entrance'),((28.0,8.5),0.95,'entrance'),((28.0,9.5),0.95,'entrance'),
 # u0
 ((3.6,8.5),0.8,'room'),((3.6,3.6),0.8,'room'),((3.6,0.8),0.7,'room'),((6.5,7.6),0.7,'room'),((4.6,7.6),0.8,'room'),
 # u3
 ((3.4,12.5),0.8,'room'),((5.6,10.5),0.7,'room'),((9.6,10.5),0.8,'room'),
 # u5
 ((33.2,12.5),0.8,'room'),((31.0,10.5),0.7,'room'),((27.0,10.5),0.8,'room'),
 # u1
 ((12.4,3.8),0.8,'room'),((15.7,3.8),0.8,'room'),((9.9,5.0),0.9,'room'),((12.5,5.0),0.8,'room'),((15.2,5.0),0.7,'room'),((16.7,5.0),0.7,'room'),
 # u2
 ((22.7,4.2),0.8,'room'),((26.2,4.2),0.8,'room'),((20.1,5.4),0.9,'room'),((24.0,5.4),0.8,'room'),((25.4,5.4),0.7,'room'),((27.1,5.4),0.7,'room'),
 # u4
 ((29.7,4.8),0.8,'room'),((33.0,4.8),0.8,'room'),((35.6,4.8),0.7,'room'),((35.6,2.4),0.7,'room'),
]
doors=[{"at":list(L2XY(p)),"width":w,"kind":k} for p,w,k in DOORS]
out={"facade":FACADE,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('WROTE layout.json: walls',len(walls),'labels',len(labels),'doors',len(doors))
