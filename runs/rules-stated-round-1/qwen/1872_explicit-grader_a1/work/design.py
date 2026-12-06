import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

txt=open('/home/agent/work/prompt.md').read()
D=json.loads(txt[txt.index('{"floor_id"'):].split('\n')[0])
O=np.array([0.0,31.64]); dvec=np.array([28.11,0.0])-O
eu=dvec/np.linalg.norm(dvec); ev=np.array([-eu[1],eu[0]])
ROT=np.array([eu,ev])  # rows
def xy(u,v):
    p=O+np.asarray(u)*eu+np.asarray(v)*ev
    return [round(float(p[0]),2),round(float(p[1]),2)]
def uv(P):
    P=np.asarray(P,float)-O
    return np.array([P@eu,P@ev])
OUT=np.array(D['outline']); OUTPOLY=Polygon(OUT)
FAC=0.3
# uv frame geometry
OUT_uv=Polygon([uv(p) for p in OUT])
FAC_BAND_uv=OUT_uv.difference(OUT_uv.buffer(-FAC))
CORES_uv=[]; CORES_xy=[]
for c in D['cores']:
    p=c['polygon']
    if isinstance(p,dict): cp=Polygon(p['exterior'],p.get('holes',[]))
    else: cp=Polygon(p)
    CORES_xy.append((c['type'],cp))
    CORES_uv.append((c['type'],Polygon([uv(q) for q in cp.exterior.coords])))
CORE_UV=unary_union([c for _,c in CORES_uv])
STAIRS=[c for t,c in CORES_uv if t=='staircase']
SHAFTS=[c for t,c in CORES_uv if t=='shaft']

# room rectangles are CENTRELINE-boundary boxes (u0,v0,u1,v1,type,unit)
rooms=[]
def R(u0,v0,u1,v1,t,unit): rooms.append([u0,v0,u1,v1,t,unit])
# facade-extended outer edges
SW=0.10; NW=0.10; SE=42.25; NE_M=11.55; NE_E=12.85
# UNIT 0 NW rect 3.5  (right edge centreline 5.992)
R(3.5,SW,5.992,3.8,'kitchen',0)
R(NW,SW,3.5,3.8,'bedroom',0)
R(NW,3.8,5.992,8.262,'living',0)
R(NW,8.262,2.2,9.8,'bathroom',0)
R(2.2,8.262,5.992,9.8,'corridor',0)
R(NW,9.8,5.992,NE_E,'bedroom',0)
# UNIT 1 right of stair A 4.5 (left 5.992 below stair; NE block left 8.52; right 14.3)
R(5.992,SW,9.0,6.6,'living',1)
R(9.0,SW,11.6,4.65,'bedroom',1)
R(11.6,SW,14.3,4.65,'bedroom',1)
R(11.6,4.65,12.8,6.6,'bedroom',1)
R(12.8,4.65,14.3,6.6,'bathroom',1)
R(9.0,4.65,11.6,6.6,'kitchen',1)
R(12.6,6.6,14.3,8.262,'bathroom',1)
R(5.992,6.6,12.6,8.262,'corridor',1)
R(8.52,8.262,10.2,NE_M,'corridor',1)
R(10.2,8.262,14.3,NE_M,'bedroom',1)
# UNIT 2 left of stair B 3.5 (left 14.3; below-stair right 21.0; NE right 19.928)
R(14.3,6.981,18.2,NE_M,'bedroom',2)
R(18.2,6.981,19.928,NE_M,'corridor',2)
R(14.3,5.5,19.3,6.981,'corridor',2)
R(19.3,5.5,21.0,6.981,'bathroom',2)
R(14.3,SW,17.5,5.5,'living',2)
R(17.5,SW,21.0,3.5,'bedroom',2)
R(17.5,3.5,21.0,5.5,'kitchen',2)
# UNIT 3 right of stair B 3.5 (left 21.0; NE left 22.40; right 28.1)
R(24.13,6.981,28.1,NE_M,'bedroom',3)
R(22.40,6.981,24.13,NE_M,'corridor',3)
R(22.7,5.5,28.1,6.981,'corridor',3)
R(21.0,5.5,22.7,6.981,'bathroom',3)
R(24.9,SW,28.1,5.5,'living',3)
R(21.0,SW,24.9,3.5,'bedroom',3)
R(21.0,3.5,24.9,5.5,'kitchen',3)
# UNIT 4 left of stair C 3.5 (left 28.1; below right 34.6; NE right 33.797)
R(28.1,8.24,32.067,NE_M,'bedroom',4)
R(32.067,8.24,33.797,NE_M,'corridor',4)
R(28.1,6.76,32.9,8.24,'corridor',4)
R(32.9,6.76,34.6,8.24,'bathroom',4)
R(28.1,SW,31.3,6.76,'living',4)
R(31.3,SW,34.6,3.85,'bedroom',4)
R(31.3,3.85,34.6,6.76,'kitchen',4)
# UNIT 5 SE end 4.5 (left 34.6; NE left 36.372; right SE)
R(34.6,SW,37.2,6.6,'living',5)
R(37.2,SW,39.6,4.9,'bedroom',5)
R(39.6,SW,SE,4.65,'bedroom',5)
R(39.6,4.65,40.8,6.6,'bedroom',5)
R(40.8,4.65,SE,6.6,'bathroom',5)
R(37.2,4.9,39.6,6.6,'kitchen',5)
R(40.4,6.6,SE,8.24,'bathroom',5)
R(34.6,6.6,40.4,8.24,'corridor',5)
R(36.372,8.24,38.1,NE_E,'corridor',5)
R(38.1,8.24,SE,NE_E,'bedroom',5)

def idx(u0,v0,u1,v1,unit):
    for k,r in enumerate(rooms):
        if abs(r[0]-u0)<1e-6 and abs(r[1]-v0)<1e-6 and abs(r[2]-u1)<1e-6 and abs(r[3]-v1)<1e-6 and r[5]==unit:
            return k
    raise ValueError((u0,v0,u1,v1,unit))
OPEN=set()
def op(a,b): OPEN.add((min(a,b),max(a,b)))
MERGE=set()
def mg(a,b): MERGE.add((min(a,b),max(a,b)))
mg(idx(11.6,SW,14.3,4.65,1),idx(11.6,4.65,12.8,6.6,1))
mg(idx(39.6,SW,SE,4.65,5),idx(39.6,4.65,40.8,6.6,5))

room_polys=[Polygon([(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]) for r in rooms]

# ---- wall generation ----
segs={}
def add_seg(a,b,th):
    key=tuple(sorted([tuple(np.round(a,4)),tuple(np.round(b,4))]))
    if key[0]==key[1]: return
    if th==0.0:
        segs[key]=0.0
    else:
        segs[key]=max(segs.get(key,0),th)
EPS=0.03
for i,r in enumerate(rooms):
    u0,v0,u1,v1,t,unit=r
    edges=[('h',v0,u0,u1,-1),('h',v1,u0,u1,1),('v',u0,v0,v1,-1),('v',u1,v0,v1,1)]
    for orient,c,a0,a1,side in edges:
        pts=[a0,a1]
        for j,r2 in enumerate(rooms):
            if j==i: continue
            w0,x0,w1,x1,_,_=r2
            if orient=='h':
                if abs(x0-c)<1e-6 or abs(x1-c)<1e-6:
                    for w in (w0,w1):
                        if a0-1e-6<w<a1+1e-6: pts.append(w)
            else:
                if abs(w0-c)<1e-6 or abs(w1-c)<1e-6:
                    for x in (x0,x1):
                        if a0-1e-6<x<a1+1e-6: pts.append(x)
        pts=sorted(set(round(p,4) for p in pts))
        for k in range(len(pts)-1):
            m=(pts[k]+pts[k+1])/2
            if orient=='h':
                p1=np.array([pts[k],c]);p2=np.array([pts[k+1],c]);sample=np.array([m,c+side*EPS])
            else:
                p1=np.array([c,pts[k]]);p2=np.array([c,pts[k+1]]);sample=np.array([c+side*EPS,m])
            sp=Point(sample)
            nb=None
            for j,rp in enumerate(room_polys):
                if j!=i and rp.covers(sp): nb=j;break
            if nb is not None:
                un2=rooms[nb][5]
                if un2!=unit:
                    # demising: shared centreline edge, thickness by pair
                    th=0.16 if unit in (0,2,4) and un2 in (0,2,4) or (unit==1 and un2==0) or (unit==0 and un2==1) or (unit==2 and un2==3) or (unit==3 and un2==2) or (unit==4 and un2==5) or (unit==5 and un2==4) else 0.2
                    add_seg(p1,p2,th)
                elif (min(i,nb),max(i,nb)) in MERGE:
                    pass
                elif (min(i,nb),max(i,nb)) in OPEN:
                    add_seg(p1,p2,0.0)
                else:
                    add_seg(p1,p2,0.1)
            else:
                if orient=='h': spc=Point(np.array([m,c+side*0.12]))
                else: spc=Point(np.array([c+side*0.12,m]))
                if CORE_UV.covers(spc):
                    add_seg(p1,p2,0.16)
                elif FAC_BAND_uv.covers(sp):
                    pass
                elif OUT_uv.covers(sp):
                    add_seg(p1,p2,0.1)
                else:
                    pass
# shaft rings in uv (flush)
for sh in SHAFTS:
    b=sh.bounds; pad=0.06
    ring=box(b[0]-pad,b[1]-pad,b[2]+pad,b[3]+pad)
    coords=list(ring.exterior.coords)[:-1]
    for a,b2 in zip(coords,coords[1:]+coords[:1]):
        add_seg(np.array(a),np.array(b2),0.12)

# ---- doors ----
doors=[]  # (u,v,width,kind)
def door_between(i,j,width=0.9,kind='room'):
    ri=rooms[i];rj=rooms[j]
    # find shared edge
    # vertical shared
    if abs(ri[2]-rj[0])<1e-6:
        u=ri[2];v0=max(ri[1],rj[1]);v1=min(ri[3],rj[3]);doors.append((u,(v0+v1)/2,width,kind));return
    if abs(rj[2]-ri[0])<1e-6:
        u=ri[0];v0=max(ri[1],rj[1]);v1=min(ri[3],rj[3]);doors.append((u,(v0+v1)/2,width,kind));return
    if abs(ri[3]-rj[1])<1e-6:
        v=ri[3];u0=max(ri[0],rj[0]);u1=min(ri[2],rj[2]);doors.append(((u0+u1)/2,v,width,kind));return
    if abs(rj[3]-ri[1])<1e-6:
        v=ri[1];u0=max(ri[0],rj[0]);u1=min(ri[2],rj[2]);doors.append(((u0+u1)/2,v,width,kind));return
    raise ValueError(("no shared edge",i,j))
def D_(i,j,w=0.9): door_between(i,j,w)
# unit0
D_(idx(2.2,8.262,5.992,9.8,0),idx(NW,3.8,5.992,8.262,0))
D_(idx(2.2,8.262,5.992,9.8,0),idx(NW,8.262,2.2,9.8,0))
D_(idx(2.2,8.262,5.992,9.8,0),idx(NW,9.8,5.992,NE_E,0))
D_(idx(NW,3.8,5.992,8.262,0),idx(NW,SW,3.5,3.8,0))
D_(idx(3.5,SW,5.992,3.8,0),idx(NW,3.8,5.992,8.262,0))
doors.append((5.992,9.0,1.0,'entrance'))  # unit0 entrance stair A left
# unit1
D_(idx(8.52,8.262,10.2,NE_M,1),idx(5.992,6.6,12.6,8.262,1))
D_(idx(8.52,8.262,10.2,NE_M,1),idx(10.2,8.262,14.3,NE_M,1))
D_(idx(5.992,6.6,12.6,8.262,1),idx(5.992,SW,9.0,6.6,1))
D_(idx(5.992,6.6,12.6,8.262,1),idx(9.0,4.65,11.6,6.6,1))
D_(idx(5.992,6.6,12.6,8.262,1),idx(11.6,4.65,12.8,6.6,1))
D_(idx(5.992,6.6,12.6,8.262,1),idx(12.6,6.6,14.3,8.262,1))
D_(idx(5.992,6.6,12.6,8.262,1),idx(10.2,8.262,14.3,NE_M,1))
D_(idx(5.992,SW,9.0,6.6,1),idx(9.0,SW,11.6,4.65,1))
D_(idx(11.6,4.65,12.8,6.6,1),idx(12.8,4.65,14.3,6.6,1))
doors.append((8.52,9.8,1.0,'entrance'))  # unit1 entrance stair A right
# unit2
D_(idx(18.2,6.981,19.928,NE_M,2),idx(14.3,5.5,19.3,6.981,2))
D_(idx(18.2,6.981,19.928,NE_M,2),idx(14.3,6.981,18.2,NE_M,2))
D_(idx(14.3,5.5,19.3,6.981,2),idx(14.3,SW,17.5,5.5,2))
D_(idx(14.3,5.5,19.3,6.981,2),idx(17.5,3.5,21.0,5.5,2))
D_(idx(14.3,5.5,19.3,6.981,2),idx(19.3,5.5,21.0,6.981,2))
D_(idx(14.3,5.5,19.3,6.981,2),idx(14.3,6.981,18.2,NE_M,2))
D_(idx(14.3,SW,17.5,5.5,2),idx(17.5,SW,21.0,3.5,2))
doors.append((19.928,9.2,1.0,'entrance'))
# unit3
D_(idx(22.40,6.981,24.13,NE_M,3),idx(22.7,5.5,28.1,6.981,3))
D_(idx(22.40,6.981,24.13,NE_M,3),idx(24.13,6.981,28.1,NE_M,3))
D_(idx(22.7,5.5,28.1,6.981,3),idx(24.9,SW,28.1,5.5,3))
D_(idx(22.7,5.5,28.1,6.981,3),idx(21.0,3.5,24.9,5.5,3))
D_(idx(22.7,5.5,28.1,6.981,3),idx(21.0,5.5,22.7,6.981,3))
D_(idx(22.7,5.5,28.1,6.981,3),idx(24.13,6.981,28.1,NE_M,3))
D_(idx(24.9,SW,28.1,5.5,3),idx(21.0,SW,24.9,3.5,3))
doors.append((22.40,9.2,1.0,'entrance'))
# unit4
D_(idx(32.067,8.24,33.797,NE_M,4),idx(28.1,6.76,32.9,8.24,4),0.7)
D_(idx(32.067,8.24,33.797,NE_M,4),idx(28.1,8.24,32.067,NE_M,4))
D_(idx(28.1,6.76,32.9,8.24,4),idx(28.1,SW,31.3,6.76,4))
D_(idx(28.1,6.76,32.9,8.24,4),idx(31.3,3.85,34.6,6.76,4))
D_(idx(28.1,6.76,32.9,8.24,4),idx(32.9,6.76,34.6,8.24,4))
D_(idx(28.1,6.76,32.9,8.24,4),idx(28.1,8.24,32.067,NE_M,4))
D_(idx(28.1,SW,31.3,6.76,4),idx(31.3,SW,34.6,3.85,4))
doors.append((33.797,9.8,1.0,'entrance'))
# unit5
D_(idx(36.372,8.24,38.1,NE_E,5),idx(34.6,6.6,40.4,8.24,5))
D_(idx(36.372,8.24,38.1,NE_E,5),idx(38.1,8.24,SE,NE_E,5))
D_(idx(34.6,6.6,40.4,8.24,5),idx(34.6,SW,37.2,6.6,5))
D_(idx(34.6,6.6,40.4,8.24,5),idx(37.2,4.9,39.6,6.6,5))
D_(idx(34.6,6.6,40.4,8.24,5),idx(39.6,4.65,40.8,6.6,5),0.7)
D_(idx(34.6,6.6,40.4,8.24,5),idx(40.4,6.6,SE,8.24,5))
D_(idx(34.6,6.6,40.4,8.24,5),idx(38.1,8.24,SE,NE_E,5))
D_(idx(34.6,SW,37.2,6.6,5),idx(37.2,SW,39.6,4.9,5))
D_(idx(39.6,4.65,40.8,6.6,5),idx(40.8,4.65,SE,6.6,5))
doors.append((36.372,10.5,1.0,'entrance'))

# ---- emit walls/doors/labels in xy ----
walls=[]
for (a,b),th in segs.items():
    walls.append({"path":[xy(*a),xy(*b)],"thickness":round(th,2)})
labels=[]
skip_labels={idx(11.6,4.65,12.8,6.6,1),idx(39.6,4.65,40.8,6.6,5)}
for ri,r in enumerate(rooms):
    if ri in skip_labels: continue
    cu=(r[0]+r[2])/2; cv=(r[1]+r[3])/2
    # for facade-extended rooms, pull label inward
    cu=min(max(cu,0.6),41.9); cv=min(max(cv,0.6),12.3)
    labels.append({"at":xy(cu,cv),"type":r[4],"unit":r[5]})
# merge bed2 parts labels: keep both? converter faces merge open parts -> one face, two labels same face.
doors_xy=[{"at":xy(u,v),"width":w,"kind":k} for (u,v,w,k) in doors]
layout={"facade":FAC,"walls":walls,"labels":labels,"doors":doors_xy}
json.dump(layout,open('/home/agent/work/layout.json','w'))
json.dump({"rooms":rooms,"doors":doors},open('/home/agent/work/_design.json','w'))
print("walls",len(walls),"labels",len(labels),"doors",len(doors_xy))
