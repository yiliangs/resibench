import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

outline = [[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
cores_raw = [
 [[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],
 [[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]],
]
O = (3.64,8.42)
vec = (35.19-3.64, 0.14-8.42)
L = math.hypot(*vec)
d = (vec[0]/L, vec[1]/L)
n = (-d[1], d[0])
def to_local(p):
    dx,dy = p[0]-O[0], p[1]-O[1]
    return (dx*d[0]+dy*d[1], dx*n[0]+dy*n[1])
def to_real(u,v):
    return (round(O[0]+u*d[0]+v*n[0],2), round(O[1]+u*d[1]+v*n[1],2))

outline_poly = Polygon(outline)
FAC = 0.3
interior = outline_poly.buffer(-FAC, join_style=2)
cores = [Polygon(c) for c in cores_raw]
core_local = [[to_local(p) for p in c.exterior.coords] for c in cores]
print("core local bounds:")
for c in core_local:
    us=[p[0] for p in c]; vs=[p[1] for p in c]
    print("  u",round(min(us),3),round(max(us),3),"v",round(min(vs),3),round(max(vs),3))
print("interior local bounds:", [round(x,3) for x in unary_union([Point(to_local(p)) for p in interior.exterior.coords]).bounds])

walls = []   # (path_local, thickness)
labels = []  # (u,v,type,unit)
doors = []   # (u,v,width,kind)
def W(path,t):
    p=[list(q) for q in path]
    if len(p)>=2 and p[0]!=p[-1]:
        def ext(a,b):
            dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
            return [b[0]+dx/L*0.03, b[1]+dy/L*0.03]
        p[0]=ext(p[1],p[0]); p[-1]=ext(p[-2],p[-1])
    walls.append((p,t))
def Lb(u,v,t,unit=None): labels.append((u,v,t,unit))
def D(u,v,w,kind): doors.append((u,v,w,kind))

# ---- partition walls (local) ----
E0=1.6   # U0 east boundary (Cw corridor west wall)
a=15.0   # U3|U5 boundary
b=26.9   # U5|U4 north boundary
c=26.95  # U4 west boundary / C2 east
# vertical
W([(3.67,0),(3.67,5.91)],0.15)      # Cw | U1 / C1-west-open
W([(3.67,7.29),(3.67,13.94)],0.15)  # core1 west / Cw|U3
W([(E0,0),(E0,13.94)],0.15)         # U0 | Cw
W([(10.75,5.91),(10.75,9.39)],0.15)  # core1 east
W([(15.5,0),(15.5,5.91)],0.15)       # U1|U2 south
W([(a,7.29),(a,13.94)],0.15)        # U3|U5
W([(17.3,7.29),(17.3,9.39)],0.15)    # U5|U2 gap
W([(18.30,5.91),(18.30,9.39)],0.15)  # core2 west
W([(19.76,5.91),(19.76,7.29)],0.15)  # core2 flight east
W([(25.37,7.29),(25.37,9.39)],0.15)  # core2 bar east
W([(c,0),(c,9.39)],0.15)             # U4 west / U2 east
W([(b,9.39),(b,13.94)],0.15)         # U5|U4 north
W([(8.0,5.91),(8.0,7.29)],0.15)      # C1 east
W([(9.29,5.91),(9.29,7.29)],0.15)    # core1 flight west
# horizontal
W([(3.67,5.91),(8.0,5.91)],0.15)     # U1|C1
W([(9.29,5.91),(15.5,5.91)],0.15)    # flight1 bottom + U1|U2 band
W([(18.30,5.91),(c,5.91)],0.15)      # flight2 bottom + U2|C2
W([(3.67,7.29),(9.29,7.29)],0.15)    # core1 bar bottom
W([(10.75,7.29),(17.3,7.29)],0.15)   # U2 band | U3/U5 gap
W([(19.76,7.29),(c,7.29)],0.15)      # core2 bar bottom + U5 sliver|C2
W([(3.67,9.39),(10.75,9.39)],0.15)   # core1 bar top | U3
W([(17.3,9.39),(25.37,9.39)],0.15)   # U2 gap|U5 + core2 bar top
W([(b,9.39),(c,9.39)],0.15)          # U4|U5

# ---- public corridors ----
Lb(23.0,6.6,'corridor')         # C2
Lb(2.6,11.0,'corridor')         # Cw + C1 (connected)
# stair doors to corridors
D(6.0,7.29,1.0,'room')          # stair1 -> C1
D(22.5,7.29,1.0,'room')         # stair2 -> C2
# entrances
D(E0,5.1,0.95,'entrance')       # U0 from Cw
D(7.0,5.91,0.95,'entrance')     # U1 from C1
D(21.0,5.91,0.95,'entrance')    # U2 from C2
D(c,6.6,0.95,'entrance')        # U4 from C2
D(9.6,9.39,0.95,'entrance')     # U3 from stair1
D(21.2,9.39,0.95,'entrance')    # U5 from stair2

# ================= UNIT 0 =================
# west facade .. E0, v .3..13.64 ; hall band v[4.6,5.9]
W([(-4.0,4.6),(E0,4.6)],0.1)        # bedrooms | hall
W([(-4.0,5.9),(E0,5.9)],0.1)        # hall | north rooms
W([(-0.9,0.0),(-0.9,4.6)],0.1)      # bedA | bedB
W([(-0.9,5.9),(-0.9,8.1)],0.1)      # bath | store
W([(0.6,5.9),(0.6,10.2)],0.1)       # store/dining | kitchen
W([(-4.0,8.1),(0.6,8.1)],0.1)       # bath/store | dining
W([(-4.0,10.2),(E0,10.2)],0.0)      # dining+kitchen open living
Lb(-1.9,2.4,'bedroom',0)
Lb(0.3,2.4,'bedroom',0)
Lb(0.0,5.2,'corridor',0)
Lb(-1.9,7.0,'bathroom',0)
Lb(0.0,7.0,'storeroom',0)
Lb(1.1,8.0,'kitchen',0)
Lb(-1.5,9.1,'dining',0)
Lb(0.0,12.0,'living',0)
D(-1.5,4.6,0.8,'room')   # bedA from hall
D(0.5,4.6,0.8,'room')    # bedB from hall
D(-1.5,5.9,0.8,'room')   # bath from hall
D(0.0,5.9,0.8,'room')    # store from hall
D(1.1,5.9,0.8,'room')    # kitchen from hall

# ================= UNIT 1 =================
W([(3.67,4.2),(10.6,4.2)],0.1)      # bedrooms north
W([(7.2,0.0),(7.2,4.2)],0.1)        # bedA|bedB
W([(10.6,0.0),(10.6,5.91)],0.1)     # bedB/hall | living
W([(6.0,4.2),(6.0,5.91)],0.1)       # bath | hall
W([(13.6,0.0),(13.6,5.91)],0.0)     # living | kitchen open
Lb(5.4,2.2,'bedroom',1)
Lb(8.9,2.2,'bedroom',1)
Lb(4.8,5.0,'bathroom',1)
Lb(8.3,5.2,'corridor',1)
Lb(12.0,2.5,'living',1)
Lb(14.4,2.5,'kitchen',1)
D(6.6,4.2,0.8,'room')   # bedA from hall
D(8.9,4.2,0.8,'room')   # bedB from hall
D(6.0,5.0,0.8,'room')   # bath from hall
D(10.6,5.0,0.8,'room')  # living from hall

# ================= UNIT 2 =================
W([(15.5,4.2),(22.0,4.2)],0.1)      # bedrooms north
W([(18.6,0.0),(18.6,4.2)],0.1)      # bedA|bedB
W([(22.0,0.0),(22.0,5.91)],0.1)     # hall | living
W([(17.4,4.2),(17.4,5.91)],0.1)     # bath | hall
W([(15.5,5.91),(17.4,5.91)],0.1)    # bath north
W([(17.4,5.91),(18.30,5.91)],0.0)   # hall open dining
W([(24.8,0.0),(24.8,5.91)],0.0)     # living|kitchen open
Lb(16.9,2.2,'bedroom',2)
Lb(20.3,2.2,'bedroom',2)
Lb(16.3,5.0,'bathroom',2)
Lb(19.7,5.2,'corridor',2)
Lb(23.4,2.5,'living',2)
Lb(25.7,2.5,'kitchen',2)
Lb(14.5,6.6,'dining',2)
D(18.0,4.2,0.8,'room')
D(20.3,4.2,0.8,'room')
D(17.4,5.0,0.8,'room')
D(22.0,5.0,0.8,'room')

# ================= UNIT 3 =================
W([(5.4,9.39),(5.4,13.94)],0.0)     # kitchen|living open
W([(8.6,9.39),(8.6,13.94)],0.1)     # living | hall/dining
W([(8.6,11.3),(12.0,11.3)],0.0)     # hall|dining open
W([(12.0,9.39),(12.0,13.94)],0.1)   # hall/dining | bedroom
W([(10.75,9.39),(13.0,9.39)],0.1)   # bath north
W([(13.0,7.29),(13.0,9.39)],0.1)    # bath|store
W([(13.0,9.39),(a,9.39)],0.1)      # store north
Lb(4.5,11.5,'kitchen',3)
Lb(7.0,11.5,'living',3)
Lb(10.3,10.3,'corridor',3)
Lb(10.3,12.5,'dining',3)
Lb(11.8,8.3,'bathroom',3)
Lb(14.2,8.3,'storeroom',3)
Lb(13.7,11.5,'bedroom',3)
D(8.6,10.3,0.8,'room')   # living from hall
D(12.0,10.3,0.8,'room')  # bedroom from hall
D(11.4,9.39,0.8,'room')  # bath from hall
D(14.0,9.39,0.8,'room')  # store from bedroom

# ================= UNIT 5 =================
W([(18.6,9.39),(18.6,13.94)],0.1)   # bedroom | hall
W([(18.6,11.3),(22.5,11.3)],0.1)    # hall | bath/dining
W([(20.6,11.3),(20.6,13.94)],0.1)   # bath|dining
W([(22.5,9.39),(22.5,13.94)],0.1)   # hall/dining | living
W([(25.6,9.39),(25.6,13.94)],0.0)   # living|kitchen open
W([(a,9.39),(17.3,9.39)],0.1)      # gap store north
W([(25.37,9.39),(c,9.39)],0.1)     # sliver store north
Lb(17.0,11.5,'bedroom',5)
Lb(20.5,10.3,'corridor',5)
Lb(19.6,12.5,'bathroom',5)
Lb(21.5,12.5,'dining',5)
Lb(24.0,11.5,'living',5)
Lb(26.5,11.5,'kitchen',5)
Lb(16.3,8.3,'storeroom',5)
Lb(26.0,8.3,'storeroom',5)
D(18.6,10.3,0.8,'room')  # bedroom from hall
D(19.6,11.3,0.8,'room')  # bath from hall
D(21.5,11.3,0.8,'room')  # dining from hall
D(22.5,10.3,0.8,'room')  # living from hall
D(16.3,9.39,0.8,'room')  # gap store from bedroom
D(26.0,9.39,0.8,'room')  # sliver store from kitchen

# ================= UNIT 4 =================
W([(c,4.0),(32.9,4.0)],0.1)         # bedrooms north
W([(29.7,0.0),(29.7,4.0)],0.1)      # bedA|bedB
W([(28.0,5.2),(32.9,5.2)],0.1)      # bath/kitchen | hall strip
W([(28.0,5.2),(28.0,7.4)],0.1)      # hall ext | bath
W([(30.0,5.2),(30.0,7.4)],0.1)      # bath | kitchen
W([(c,7.4),(28.0,7.4)],0.1)         # hall ext | living
W([(28.0,7.4),(30.0,7.4)],0.1)      # bath | living
W([(30.0,7.4),(32.9,7.4)],0.0)      # kitchen open living
W([(30.4,9.39),(30.4,13.94)],0.0)   # living|dining open
W([(30.4,9.39),(32.9,9.39)],0.0)    # living south | dining open
Lb(28.3,2.2,'bedroom',4)
Lb(31.3,2.2,'bedroom',4)
Lb(29.5,4.6,'corridor',4)
Lb(29.0,6.3,'bathroom',4)
Lb(31.4,6.3,'kitchen',4)
Lb(28.8,10.5,'living',4)
Lb(31.5,11.5,'dining',4)
D(28.0,4.0,0.8,'room')   # bedA from hall
D(31.0,4.0,0.8,'room')   # bedB from hall
D(28.0,6.3,0.8,'room')   # bath from hall ext
D(31.4,5.2,0.8,'room')   # kitchen from hall strip
D(27.5,7.4,0.8,'room')   # living from hall ext

# ---------- analysis ----------
def build(cut_doors=False):
    buffers=[]
    for path,t in walls:
        if t<=0: continue
        ls=LineString([to_real(u,v) for u,v in path])
        buffers.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    wu=unary_union(buffers)
    if cut_doors:
        cuts=[]
        for (u,v,w,kind) in doors:
            # find wall direction at door
            p=to_real(u,v)
            best=None
            for path,t in walls:
                if t<=0: continue
                ls=LineString([to_real(a,b) for a,b in path])
                if ls.distance(Point(p))<t/2+0.02:
                    # direction
                    pr=ls.interpolate(ls.project(Point(p)))
                    eps=0.01
                    p1=ls.interpolate(max(0,ls.project(Point(p))-eps))
                    p2=ls.interpolate(min(ls.length,ls.project(Point(p))+eps))
                    dx,dy=p2.x-p1.x,p2.y-p1.y
                    ln=math.hypot(dx,dy)
                    if ln<1e-9: continue
                    dx,dy=dx/ln,dy/ln
                    ang=math.degrees(math.atan2(dy,dx))
                    r=box(-w/2,-(t/2+0.15),w/2,(t/2+0.15))
                    r=affinity.rotate(r,ang,origin=(0,0))
                    r=affinity.translate(r,p[0],p[1])
                    cuts.append(r)
                    break
        if cuts:
            wu=wu.difference(unary_union(cuts))
    free=interior.difference(unary_union(cores)).difference(wu)
    return free

def components(free):
    if free.geom_type=='Polygon': return [free]
    return [g for g in free.geoms if g.geom_type=='Polygon']

def faces():
    lines=[interior.exterior]+[c.exterior for c in cores]
    for path,t in walls:
        lines.append(LineString([to_real(u,v) for u,v in path]))
    noded=unary_union(lines)
    fs=list(polygonize(noded))
    wu=unary_union([LineString([to_real(u,v) for u,v in p]).buffer(t/2,cap_style=2,join_style=2) for p,t in walls if t>0])
    out=[]
    for f in fs:
        if not interior.contains(f.representative_point()): continue
        if any(c.contains(f.representative_point()) for c in cores): continue
        net=f.difference(wu).area
        out.append((f,net))
    return out

fs=faces()
print("num faces",len(fs))
unit_tot={}
unlabeled=[]
for f,net in fs:
    labs=[(t,unit) for (u,v,t,unit) in labels if f.contains(Point(to_real(u,v)))]
    if not labs:
        unlabeled.append((round(net,3),[round(x,2) for x in f.bounds]))
        continue
    if len(labs)>1:
        print("  MULTI-LABEL face",labs,round(net,2))
    t,unit=labs[0]
    if unit is not None:
        unit_tot[unit]=unit_tot.get(unit,0)+net
    bl=[to_local((f.bounds[0],f.bounds[1])),to_local((f.bounds[2],f.bounds[3]))]
    print(f"  {t:10s} u={unit} area={net:6.2f} ub=[{bl[0][0]:.2f},{bl[1][0]:.2f}] vb=[{bl[0][1]:.2f},{bl[1][1]:.2f}]")
print("unlabeled faces:",unlabeled)
targets={0:63,1:63,2:70,3:52,4:70,5:53}
for u in sorted(unit_tot):
    print(f"UNIT {u}: net={unit_tot[u]:.2f} target={targets[u]} diff={unit_tot[u]-targets[u]:+.2f}")

# ---- connectivity check (doors cut) ----
free_conn=build(True)
comps=components(free_conn)
def comp_of(pt):
    p=Point(to_real(*pt))
    for i,c in enumerate(comps):
        if c.contains(p): return i
    return None
lab_comp={}
for (u,v,t,unit) in labels:
    lab_comp[(u,v,t,unit)]=comp_of((u,v))
print("connectivity:")
ok=True
for unit in range(6):
    cs={lab_comp[l] for l in labels if l[3]==unit}
    cs.discard(None)
    print(f"  unit {unit}: {len(cs)} component(s)")
    if len(cs)!=1: ok=False
# entrance doors bridge unit <-> corridor/core
cor_comps={lab_comp[l] for l in labels if l[2]=='corridor' and l[3] is None}
for (u,v,w,kind) in doors:
    if kind!='entrance': continue
    # unit whose label nearest on one side
    print(f"  entrance at ({u},{v}) comp={comp_of((u,v))}")
print("all units connected:",ok)

# ---- export JSON ----
def r2(p): return [round(p[0],2),round(p[1],2)]
out={"facade":FAC,
     "walls":[{"path":[r2(to_real(u,v)) for u,v in path],"thickness":t} for path,t in walls],
     "labels":[{"at":r2(to_real(u,v)),"type":t,**({"unit":unit} if unit is not None else {})} for (u,v,t,unit) in labels],
     "doors":[{"at":r2(to_real(u,v)),"width":w,"kind":kind} for (u,v,w,kind) in doors]}
with open("layout.json","w") as f:
    json.dump(out,f)
print("wrote layout.json:",len(out['walls']),"walls",len(out['labels']),"labels",len(out['doors']),"doors")
