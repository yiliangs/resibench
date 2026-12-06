import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

txt=open('/home/agent/work/prompt.md').read()
D=json.loads(txt[txt.index('{"floor_id"'):].split('\n')[0])
O=np.array([0.0,31.64]); d=np.array([28.11,0.0])-O
eu=d/np.linalg.norm(d); ev=np.array([-eu[1],eu[0]])
def xy(u,v):
    p=O+u*eu+v*ev
    return [round(float(p[0]),2),round(float(p[1]),2)]
OUT=np.array(D['outline'])
OUTPOLY=Polygon(OUT)
FAC=0.3
FACADE_BAND=OUTPOLY.difference(OUTPOLY.buffer(-FAC))
CORES=[]
for c in D['cores']:
    p=c['polygon']
    if isinstance(p,dict):
        cp=Polygon(p['exterior'],p.get('holes',[]))
    else: cp=Polygon(p)
    CORES.append((c['type'],cp))
CORE_UNION=unary_union([c for _,c in CORES])

# rooms: (u0,v0,u1,v1,type,unit)
rooms=[]
def R(u0,v0,u1,v1,t,unit): rooms.append((u0,v0,u1,v1,t,unit))

# ---- UNIT 0 : NW rectangle 3.5 ----
R(3.5,0.35,5.912,3.8,'kitchen',0)
R(0.3,0.35,3.5,3.8,'bedroom',0)
R(0.3,3.8,5.912,8.34,'living',0)
R(0.3,8.34,2.2,9.8,'bathroom',0)
R(2.2,8.34,5.912,9.8,'corridor',0)
R(0.3,9.8,5.912,12.63,'bedroom',0)
# ---- UNIT 1 : right of stair A 4.5 ----
R(6.072,0.35,9.0,6.6,'living',1)
R(9.0,0.35,11.6,4.65,'bedroom',1)
R(11.6,0.35,14.2,4.65,'bedroom',1)   # bed2 part a
R(11.6,4.65,12.8,6.6,'bedroom',1)   # bed2 part b
R(12.8,4.65,14.2,6.6,'bathroom',1)  # WC
R(9.0,4.65,11.6,6.6,'kitchen',1)
R(12.6,6.6,14.2,8.34,'bathroom',1)  # bath public
R(6.072,6.6,12.6,8.34,'corridor',1) # hall spine
R(8.60,8.34,10.2,11.35,'corridor',1)# hall NE
R(10.2,8.34,14.2,11.35,'bedroom',1) # bed NE
# ---- UNIT 2 : left of stair B 3.5 ----
R(14.4,7.06,18.2,11.35,'bedroom',2)
R(18.2,7.06,19.848,11.35,'corridor',2)
R(14.4,5.5,19.3,7.06,'corridor',2)
R(19.3,5.5,20.92,7.06,'bathroom',2)
R(14.4,0.35,17.5,5.5,'living',2)
R(17.5,0.35,20.92,3.85,'bedroom',2)
R(17.5,3.85,20.92,5.5,'kitchen',2)
# ---- UNIT 3 : right of stair B 3.5 ----
R(24.13,7.06,28.0,11.35,'bedroom',3)
R(22.48,7.06,24.13,11.35,'corridor',3)
R(22.7,5.5,28.0,7.06,'corridor',3)
R(21.08,5.5,22.7,7.06,'bathroom',3)
R(24.9,0.35,28.0,5.5,'living',3)
R(21.08,0.35,24.9,3.85,'bedroom',3)
R(21.08,3.85,24.9,5.5,'kitchen',3)
# ---- UNIT 4 : left of stair C 3.5 ----
R(28.2,8.32,32.067,11.35,'bedroom',4)
R(32.067,8.32,33.717,11.35,'corridor',4)
R(28.2,6.76,32.9,8.32,'corridor',4)
R(32.9,6.76,34.52,8.32,'bathroom',4)
R(28.2,0.35,31.3,6.76,'living',4)
R(31.3,0.35,34.52,3.85,'bedroom',4)
R(31.3,3.85,34.52,6.76,'kitchen',4)
# ---- UNIT 5 : SE end 4.5 ----
R(34.68,0.35,37.3,6.6,'living',5)
R(37.3,0.35,39.6,4.85,'bedroom',5)
R(39.6,0.35,42.02,4.65,'bedroom',5)  # bed2 a
R(39.6,4.65,40.8,6.6,'bedroom',5)    # bed2 b
R(40.8,4.65,42.02,6.6,'bathroom',5)  # WC
R(37.3,4.85,39.6,6.6,'kitchen',5)
R(40.4,6.6,42.02,8.32,'bathroom',5)  # bath public
R(34.68,6.6,40.4,8.32,'corridor',5)  # hall spine
R(36.452,8.32,38.1,12.63,'corridor',5)# hall NE
R(38.1,8.32,42.02,12.63,'bedroom',5) # bed NE

# open-plan pairs (same unit, thickness 0): kitchen-living, bed2 parts
OPEN=set()
def openpair(i,j): OPEN.add((min(i,j),max(i,j)))
# find indices by matching
def idx(u0,v0,u1,v1,unit):
    for k,r in enumerate(rooms):
        if abs(r[0]-u0)<1e-6 and abs(r[1]-v0)<1e-6 and abs(r[2]-u1)<1e-6 and abs(r[3]-v1)<1e-6 and r[5]==unit:
            return k
    raise ValueError((u0,v0,u1,v1,unit))
openpair(idx(9.0,4.65,11.6,6.6,1),idx(6.072,0.35,9.0,6.6,1))
openpair(idx(11.6,0.35,14.2,4.65,1),idx(11.6,4.65,12.8,6.6,1))
openpair(idx(17.5,3.85,20.92,5.5,2),idx(14.4,0.35,17.5,5.5,2))
openpair(idx(21.08,3.85,24.9,5.5,3),idx(24.9,0.35,28.0,5.5,3))
openpair(idx(31.3,3.85,34.52,6.76,4),idx(28.2,0.35,31.3,6.76,4))
openpair(idx(37.3,4.85,39.6,6.6,5),idx(34.68,0.35,37.3,6.6,5))
openpair(idx(39.6,0.35,42.02,4.65,5),idx(39.6,4.65,40.8,6.6,5))
# unit0 kitchen open to living
openpair(idx(3.5,0.35,5.912,3.8,0),idx(0.3,3.8,5.912,8.34,0))

room_polys=[Polygon([(u0,v0),(u1,v0),(u1,v1),(u0,v1)]) for u0,v0,u1,v1,t,u in rooms]

# Build wall segments from room edges
segs={}  # (round coords)->thickness
def add_seg(a,b,th):
    key=tuple(sorted([tuple(np.round(a,4)),tuple(np.round(b,4))]))
    if key[0]==key[1]: return
    segs[key]=max(segs.get(key,0),th)

EPS=0.02
for i,(u0,v0,u1,v1,t,unit) in enumerate(rooms):
    edges=[((u0,v0),(u1,v0),'h',v0),((u0,v1),(u1,v1),'h',v1),
           ((u0,v0),(u0,v1),'v',u0),((u1,v0),(u1,v1),'v',u1)]
    for a,b,orient,c in edges:
        # split edge by other room boundaries
        pts=[a[0] if orient=='h' else a[1], b[0] if orient=='h' else b[1]]
        for j,(w0,x0,w1,x1,t2,un2) in enumerate(rooms):
            if j==i: continue
            if orient=='h':
                if abs(x0-c)<1e-6 or abs(x1-c)<1e-6:
                    for w in (w0,w1):
                        if min(a[0],b[0])-1e-6<w<max(a[0],b[0])+1e-6: pts.append(w)
            else:
                if abs(w0-c)<1e-6 or abs(w1-c)<1e-6:
                    for x in (x0,x1):
                        if min(a[1],b[1])-1e-6<x<max(a[1],b[1])+1e-6: pts.append(x)
        pts=sorted(set(round(p,4) for p in pts))
        for k in range(len(pts)-1):
            m=(pts[k]+pts[k+1])/2
            if orient=='h':
                p1=np.array([pts[k],c]); p2=np.array([pts[k+1],c]); out=np.array([0,EPS])
                # determine side: outward from room i
                if abs(c-v0)<1e-6: out=np.array([0,-EPS])
                else: out=np.array([0,EPS])
                sample=np.array([m,c])+out
            else:
                p1=np.array([c,pts[k]]); p2=np.array([c,pts[k+1]]); 
                if abs(c-u0)<1e-6: out=np.array([-EPS,0])
                else: out=np.array([EPS,0])
                sample=np.array([c,m])+out
            sp=Point(sample)
            # classify neighbor
            th=0.1
            neighbor=None
            for j,rp in enumerate(room_polys):
                if j!=i and rp.covers(sp):
                    neighbor=j;break
            if neighbor is not None:
                un2=rooms[neighbor][5]
                if un2!=unit: th=0.2
                elif (min(i,neighbor),max(i,neighbor)) in OPEN: th=0.0
                else: th=0.1
            else:
                if CORE_UNION.covers(sp): th=0.16
                elif FACADE_BAND.covers(sp): th=None  # facade
                elif OUTPOLY.covers(sp): th=0.1
                else: th=None
            if th is not None:
                add_seg(p1,p2,th)

# core walls: ring around stairs & shafts (flush)
def ring(poly,th=0.16,off=None):
    if off is None: off=th/2
    b=poly.bounds
    # use buffer
    r=poly.buffer(off,join_style=2)
    return r
# We'll add explicit core perimeter walls by buffering core and taking boundary segments
core_wall_polys=[]
for typ,cp in CORES:
    b=cp.bounds
    pad=0.08
    rect=Polygon([(b[0]-pad,b[1]-pad),(b[2]+pad,b[1]-pad),(b[2]+pad,b[3]+pad),(b[0]-pad,b[3]+pad)])
    core_wall_polys.append((rect,0.16))

# Convert segs to xy walls
walls=[]
for (a,b),th in segs.items():
    if th==0.0:
        walls.append({"path":[xy(*a),xy(*b)],"thickness":0.0})
    else:
        walls.append({"path":[xy(*a),xy(*b)],"thickness":round(th,2)})
# core ring walls as closed paths
for rect,th in core_wall_polys:
    coords=list(rect.exterior.coords)[:-1]
    # convert from uv? rect is in xy already (cores in xy)
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in coords],"thickness":th})

json.dump({"rooms":rooms,"walls":walls,"segs":len(segs)},open('/home/agent/work/_dbg.json','w'))
print("num wall segs",len(segs),"core rings",len(core_wall_polys))
