from data import *
from shapely.geometry import box, Polygon, Point, LineString, MultiLineString
from shapely.ops import unary_union, split
import json, math

FACADE = 0.35
WALL_INT = 0.12
WALL_DEM = 0.2
WALL_CORE = 0.15

# bands (U)
W0,W1 = 1.0,5.7
C0,C1 = 5.7,7.35
E0,E1 = 7.35,13.3

# unit V ranges
CUTS = [2.2,13.3,24.54,35.26,46.4]

# rooms: list of (unit, type, U0,V0,U1,V1)
rooms = []
doors = []  # (U,V,width,kind, orientation 'H'(wall along U, door varies U) or 'V'(wall along V))
# We'll specify doors as (U,V,width,kind) and let verifier find wall.

def R(u,t,a,b,c,d):
    rooms.append((u,t,a,b,c,d))

# open (zero-thickness) kitchen->living edges: (V, U0, U1)
open_edges = [(0,6.6,E0,E1),(1,18.59,E0,E1),(2,28.64,E0,E1),(3,40.54,E0,E1),
              (0,12.08,C0,C1),(1,14.59,C0,C1),(2,33.93,C0,C1),(3,36.44,C0,C1)]

# ---------------- UNIT 0 (V2.2-13.8), stair1 lower east V12.08-13.8 ----------------
R(0,'bathroom',W0,2.6,W1,4.8)
R(0,'bedroom', W0,4.8,W1,7.6)
R(0,'bedroom', W0,7.6,W1,10.6)
R(0,'bathroom',W0,10.6,W1,13.2)
R(0,'living',  E0,2.6,E1,6.6)
R(0,'kitchen', E0,6.6,E1,8.8)
R(0,'bedroom', E0,8.8,E1,11.98)
R(0,'corridor',C0,4.6,C1,12.08)
R(0,'storeroom',C0,2.85,C1,4.6)
R(0,'corridor',C0,12.08,9.35,13.2)
R(0,'balcony',-0.65,6.1,1.0,9.6)

# ---------------- UNIT 1 (V13.8-24.54), stair1 upper east V13.8-14.59 ----------------
R(1,'bathroom',W0,13.4,W1,15.9)
R(1,'bedroom', W0,15.9,W1,18.9)
R(1,'bedroom', W0,18.9,W1,21.9)
R(1,'bathroom',W0,21.9,W1,24.44)
R(1,'living',  E0,13.4,E1,18.59)
R(1,'kitchen', E0,18.59,E1,20.79)
R(1,'bedroom', E0,20.79,E1,24.44)
R(1,'corridor',C0,14.59,C1,22.2)
R(1,'storeroom',C0,22.2,C1,23.85)
R(1,'balcony',-0.65,18.1,1.0,20.9)

# ---------------- UNIT 2 (V24.54-35.26), stair2 lower east V33.93-35.26 ----------------
R(2,'bathroom',W0,24.64,W1,26.64)
R(2,'bedroom', W0,26.64,W1,29.64)
R(2,'bedroom', W0,29.64,W1,32.64)
R(2,'bathroom',W0,32.64,W1,35.16)
R(2,'living',  E0,24.64,E1,28.64)
R(2,'kitchen', E0,28.64,E1,30.64)
R(2,'bedroom', E0,30.64,E1,33.83)
R(2,'corridor',C0,26.44,C1,33.93)
R(2,'storeroom',C0,24.64,C1,26.44)
R(2,'corridor',C0,33.93,9.36,35.16)
R(2,'balcony',-0.65,28.1,1.0,30.9)

# ---------------- UNIT 3 (V35.26-46.4), stair2 upper east V35.26-36.44 ----------------
R(3,'bathroom',W0,35.36,W1,37.36)
R(3,'bedroom', W0,37.36,W1,40.36)
R(3,'bedroom', W0,40.36,W1,43.36)
R(3,'bathroom',W0,43.36,W1,46.0)
R(3,'living',  E0,35.36,E1,40.54)
R(3,'kitchen', E0,40.54,E1,42.74)
R(3,'bedroom', E0,42.74,E1,46.0)
R(3,'corridor',C0,36.44,C1,44.0)
R(3,'storeroom',C0,44.0,C1,45.70)
R(3,'balcony',-0.65,39.1,1.0,42.4)

# doors (U,V,width,kind)
def D(u,v,w,k): doors.append((u,v,w,k))
# unit0
D(9.35,12.6,0.95,'entrance')
D(7.35,4.5,0.9,'room'); D(7.35,10.3,0.85,'room')
D(5.7,4.7,0.85,'room'); D(5.7,6.1,0.85,'room'); D(5.7,9.1,0.85,'room'); D(5.7,11.0,0.85,'room')
D(6.5,4.6,0.85,'room'); D(1.0,7.8,1.0,'room')
# unit1
D(9.35,14.0,0.95,'entrance')
D(7.35,16.5,0.9,'room'); D(7.35,22.0,0.85,'room')
D(5.7,14.9,0.85,'room'); D(5.7,17.4,0.85,'room'); D(5.7,20.4,0.85,'room'); D(5.7,22.0,0.85,'room')
D(6.5,22.2,0.85,'room'); D(1.0,19.5,1.0,'room')
# unit2
D(9.36,34.6,0.95,'entrance')
D(7.35,26.5,0.9,'room'); D(7.35,32.3,0.85,'room')
D(5.7,26.5,0.85,'room'); D(5.7,28.1,0.85,'room'); D(5.7,31.1,0.85,'room'); D(5.7,33.0,0.85,'room')
D(6.5,26.44,0.85,'room'); D(1.0,29.5,1.0,'room')
# unit3
D(9.36,35.9,0.95,'entrance')
D(7.35,38.5,0.9,'room'); D(7.35,43.9,0.85,'room')
D(5.7,36.8,0.85,'room'); D(5.7,38.8,0.85,'room'); D(5.7,41.8,0.85,'room'); D(5.7,43.9,0.85,'room')
D(6.5,44.0,0.85,'room'); D(1.0,40.7,1.0,'room')

# ---------- build walls ----------
# collect room edges; classify thickness
segs = {}  # key rounded segment -> thickness
def add_seg(p,q,th):
    key = (round(p[0],3),round(p[1],3),round(q[0],3),round(q[1],3))
    rkey = (key[2],key[3],key[0],key[1])
    k = min(key,rkey)
    segs[k] = max(segs.get(k,0), th)

# unit index per room for demising detection
for (u,t,a,b,c,d) in rooms:
    if t=='balcony':
        th=WALL_INT
    else:
        th=WALL_INT
    corners=[(a,b),(c,b),(c,d),(a,d)]
    for i in range(4):
        add_seg(corners[i],corners[(i+1)%4],th)

# demising walls between units at cuts (U0.6..9.36 west of stair)
for cv in CUTS[1:-1]:
    add_seg((0.6,cv),(9.36,cv),WALL_DEM)
# also full width demising where no stair: cuts already at stair V? cuts 13.8,24.54,35.26
# stair1 V12.08-14.59 spans cut13.8 ; stair2 V33.93-36.44 spans cut35.26 ; cut24.54 no stair -> full width
add_seg((9.36,24.54),(13.75,24.54),WALL_DEM)

# core walls: ring around each core
core_rings=[]
for t,p in cores:
    lp=[to_local(q) for q in p.exterior.coords]
    core_rings.append((t,lp))
    for i in range(len(lp)-1):
        add_seg(lp[i],lp[i+1],WALL_CORE)

# zero-thickness open connections (kitchen->living)
for (u,v,a,c) in open_edges:
    key=(round(a,3),round(v,3),round(c,3),round(v,3))
    rkey=(key[2],key[3],key[0],key[1])
    segs[min(key,rkey)]=0.0
# open hall->spine boundaries for units 0 and 2 (still have halls)
for (v,he) in [(12.08,9.35),(33.93,9.36)]:
    for c in (C1,he):
        key=(round(C0,3),round(v,3),round(c,3),round(v,3))
        rkey=(key[2],key[3],key[0],key[1])
        segs[min(key,rkey)]=0.0

# ---------- emit JSON ----------
walls=[]
for (a,b,c,d),th in segs.items():
    walls.append({"path":[[round(x,2) for x in to_global((a,b))],[round(x,2) for x in to_global((c,d))]],"thickness":th})

labels=[]
for (u,t,a,b,c,d) in rooms:
    cx,cy=(a+c)/2,(b+d)/2
    labels.append({"at":[round(x,2) for x in to_global((cx,cy))],"type":t,"unit":u})

doorj=[]
for (u,v,w,k) in doors:
    doorj.append({"at":[round(x,2) for x in to_global((u,v))],"width":w,"kind":k})

out={"facade":FACADE,"walls":walls,"labels":labels,"doors":doorj}
with open("/home/agent/work/layout.json","w") as f:
    json.dump(out,f)
print("rooms",len(rooms),"walls",len(walls),"doors",len(doorj))

# ---------- verify ----------
interior = loc_outline.buffer(-FACADE, join_style=2)
wall_polys=[]; sep_lines=[]
for (a,b,c,d),th in segs.items():
    if th>0:
        wall_polys.append(LineString([(a,b),(c,d)]).buffer(th/2, cap_style=2))
    else:
        sep_lines.append(LineString([(a,b),(c,d)]))
wall_union=unary_union(wall_polys)
core_union=unary_union([Polygon([to_local(q) for q in p.exterior.coords]) for t,p in cores])
free = interior.difference(wall_union).difference(core_union)
if sep_lines:
    from shapely.ops import polygonize
    lines = unary_union([free.boundary] + sep_lines)
    pieces = [g for g in polygonize(lines) if free.contains(g.representative_point())]
    free = MultiPolygon(pieces)
# spaces
spaces=[]
geoms = free.geoms if hasattr(free,'geoms') else [free]
for g in geoms:
    if g.area>0.3:
        spaces.append(g)
print("num spaces",len(spaces),"total free area",round(free.area,2))
# match labels to spaces
from shapely.geometry import Point as Pt
unit_net={0:0,1:0,2:0,3:0}
matched=0
space_label={}
for lab in labels:
    uv=to_local(lab["at"])
    pt=Pt(uv)
    hit=[s for s in spaces if s.contains(pt)]
    if hit:
        matched+=1
        s=max(hit,key=lambda s:s.area)
        space_label[id(s)]=lab
        if lab["type"]!="balcony":
            unit_net[lab["unit"]]+=s.area
        print(f"  u{lab['unit']} {lab['type']:9s} area {s.area:6.2f}  at UV ({uv[0]:.2f},{uv[1]:.2f})")
    else:
        print("LABEL NOT IN SPACE",lab["type"],lab["unit"],tuple(round(x,2) for x in uv))
print("labels matched",matched,"/",len(labels))
print("unit net areas:",{k:round(v,1) for k,v in unit_net.items()})
facband = loc_outline.difference(interior)
covered = unary_union(spaces+[wall_union,core_union,facband]).intersection(loc_outline).area
print("coverage %",round(100*covered/loc_outline.area,2))
print("UNLABELED spaces:")
for s in spaces:
    if id(s) not in space_label:
        c=s.representative_point()
        print(f"   area {s.area:6.2f} at ({c.x:.2f},{c.y:.2f})")
