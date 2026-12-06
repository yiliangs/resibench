import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union, split
from shapely import affinity
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
DEG = 25.780542613754
def rot(g): return affinity.rotate(g, DEG, origin=(0,0))
def unrot(g): return affinity.rotate(g, -DEG, origin=(0,0))
O = rot(OUT)
CORES = [rot(Polygon(c['polygon'])) for c in data['cores']]
FAC = 0.3
CU = unary_union(CORES)

# parameters
LT = 27.15      # landing A north wall centreline
LTB = 28.3
LTC = 28.3
LV = 21.0       # loggia north wall centreline
U23 = 22.1      # unit2|unit3 boundary

cells = []  # (poly, type, unit, open_edges?) we derive walls from adjacency
def C(u0,u1,v0,v1,ty,un):
    p = box(u0,v0,u1,v1).intersection(O).difference(CU)
    if p.area>0.05: cells.append([p,ty,un])
def B(u0,u1,v0,v1): return box(u0,v0,u1,v1)
def CP(poly,ty,un):
    p = poly.intersection(O).difference(CU)
    if p.area>0.05: cells.append([p,ty,un])

# ---------------- UNIT 1 west (S1) ----------------
C(-10.5,-3.95,17,LV,'balcony',1)
C(-10.5,-6.4,LV,24.4,'bedroom',1)
C(-6.4,-3.95,LV,24.4,'kitchen',1)
C(-5.9,-3.95,24.4,26.4,'bathroom',1)
C(-6.4,-5.9,24.4,25.6,'corridor',1)
C(-10.5,-6.4,24.4,25.6,'corridor',1)
C(-10.5,-3.95,26.4,31.5,'living',1)
C(-10.5,-5.9,25.6,26.4,'living',1)
# ---------------- S2 stair A zone ----------------
C(-3.95,-3.5,17,27.15,'storeroom',1)
CP(B(-3.5,-2.2,22.05,23.85),'storeroom',1)  # pocket
C(-3.5,-1.0,23.85,LT,'corridor',None)     # landing A west
# unit1 strip above stair A
C(-3.95,-3.0,LT,31.5,'corridor',1)
C(-3.0,0.3,LT,31.5,'bedroom',1)
C(0.3,1.5,LT,29.6,'bathroom',1)
C(0.3,1.5,29.6,31.5,'storeroom',1)
# ---------------- S3 ----------------
C(-1.0,1.5,21.0,23.85,'storeroom',0)
C(-1.0,1.5,23.85,LT,'corridor',None)      # landing A east
# ---------------- UNIT 0 main (S4) ----------------
C(1.5,4.6,26.6,31.5,'bedroom',0)
C(4.6,7.6,26.6,31.5,'bedroom',0)
C(7.6,12.59,25.0,31.5,'living',0)
C(9.18,12.59,LV,25.0,'kitchen',0)
C(2.69,6.0,17,22.6,'bedroom',0)
C(6.0,9.18,17,22.6,'bedroom',0)
C(3.6,5.6,23.9,26.6,'bathroom',0)
C(5.6,6.8,23.9,26.6,'bathroom',0)
C(1.5,2.69,LV,22.6,'corridor',0)
CP(B(1.5,3.6,22.6,26.6).union(B(3.6,9.18,22.6,23.9)).union(B(6.8,7.6,23.9,26.6)).union(B(7.6,9.18,23.9,25.0)),'corridor',0)
C(-1.0,2.69,17,LV,'balcony',0)
C(9.18,12.58,17,LV,'balcony',0)
# ---------------- S5 stair B zone ----------------
C(12.59,13.06,17,23.62,'corridor',None)
C(15.47,15.86,17,23.62,'corridor',None)
C(12.59,15.86,23.62,LTB,'corridor',None)   # landing B
# ---------------- UNIT 2 (S6 + strip) ----------------
C(12.59,18.6,LTB,31.5,'living',2)
C(18.6,22.1,26.6,31.5,'bedroom',2)
C(18.6,20.6,24.4,26.6,'bathroom',2)
C(20.6,22.1,24.4,26.6,'storeroom',2)
C(15.86,19.28,17,22.0,'kitchen',2)
C(19.28,22.1,17,22.0,'bedroom',2)
CP(B(15.86,18.6,22.0,LTB),'corridor',2)
CP(B(18.6,22.1,22.0,24.4),'dining',2)
# ---------------- UNIT 3 (S7 + strip) ----------------
C(25.6,29.18,LTC,31.5,'living',3)
CP(B(27.5,29.18,24.4,LTC),'living',3)
C(29.18,32.44,LTC,31.5,'dining',4)
C(22.1,25.6,26.6,31.5,'bedroom',3)
C(23.9,25.6,24.4,26.6,'bathroom',3)
C(22.1,23.9,24.4,26.6,'storeroom',3)
C(22.1,25.78,17,22.0,'bedroom',3)
C(25.78,29.18,17,22.0,'kitchen',3)
CP(B(25.6,27.5,22.0,LTC).union(B(27.5,29.18,22.0,24.4)),'corridor',3)
CP(B(22.1,25.6,22.0,24.4),'dining',3)
# ---------------- S8 stair C zone ----------------
C(29.18,29.62,17,23.57,'corridor',None)
C(32.02,32.44,17,23.57,'corridor',None)
C(29.18,32.44,23.57,LTC,'corridor',None)   # landing C
# ---------------- UNIT 4 (S9) ----------------
C(32.44,36.8,24.6,31.5,'living',4)
C(36.8,41,24.6,31.5,'bedroom',4)
C(32.44,35.6,LV,22.6,'kitchen',4)
C(35.6,37.9,LV,22.6,'bathroom',4)
CP(B(32.44,37.9,22.6,24.6),'corridor',4)
C(32.44,37.9,17,LV,'balcony',4)
C(37.9,41,17,24.6,'storeroom',4)

# ---- merge same-unit same-type adjacent cells? keep separate labels but open edges
# Determine adjacency walls from cell boundaries
bounds = unary_union([c[0].boundary for c in cells])
# internal edges = bounds not on O boundary and not on core boundary
ob = O.boundary
internal = bounds.difference(ob.buffer(0.02)).difference(CU.boundary.buffer(0.02))
segs = []
if internal.geom_type=='LineString': segs=[internal]
elif internal.geom_type=='MultiLineString': segs=list(internal.geoms)
else:
    for g in internal.geoms:
        if g.geom_type=='LineString': segs.append(g)

def cell_at(pt):
    for p,ty,un in cells:
        if p.contains(pt): return (ty,un)
    return None

walls=[]
for s in segs:
    if s.length<0.05: continue
    cs=list(s.coords)
    # split segment at points where adjacency changes? sample midpoints of subsegments
    # use whole segment; determine sides at midpoint
    a,b=cs[0],cs[-1]
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    dx,dy=b[0]-a[0],b[1]-a[1]; ln=math.hypot(dx,dy)
    nx,ny=-dy/ln*0.05,dx/ln*0.05
    c1=cell_at(Point(mx+nx,my+ny)); c2=cell_at(Point(mx-nx,my-ny))
    if c1 is None or c2 is None: continue
    (t1,u1),(t2,u2)=c1,c2
    if u1!=u2: t=0.2
    elif t1=='balcony' or t2=='balcony': t=0.15
    else: t=0.1
    walls.append([[list(a),list(b)],t,(u1,u2,t1,t2)])

# open-plan edges: living2 across 15.86 ; living3 across 29.18 ; corridor merges
def set_open(pred):
    for w in walls:
        (u1,u2,t1,t2)=w[2]
        if pred(u1,u2,t1,t2,w[0]): w[1]=0.0
set_open(lambda u1,u2,t1,t2,p: u1==u2 and t1==t2=='living')
set_open(lambda u1,u2,t1,t2,p: u1==u2 and {t1,t2}=={'living','dining'})
set_open(lambda u1,u2,t1,t2,p: u1==u2==2 and t1==t2=='living')
set_open(lambda u1,u2,t1,t2,p: u1==u2==3 and t1==t2=='living')
set_open(lambda u1,u2,t1,t2,p: u1==u2 and t1==t2=='corridor')
set_open(lambda u1,u2,t1,t2,p: u1==u2==0 and t1==t2=='storeroom')
set_open(lambda u1,u2,t1,t2,p: u1==u2==1 and t1==t2=='corridor')

# core walls (offset outside)
def core_walls(core,t=0.15):
    cs=list(core.exterior.coords); cx,cy=core.centroid.x,core.centroid.y
    for i in range(len(cs)-1):
        a,b=cs[i],cs[i+1]
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        dx,dy=b[0]-a[0],b[1]-a[1]; ln=math.hypot(dx,dy)
        nx,ny=-dy/ln,dx/ln
        if (mx+nx-cx)**2+(my+ny-cy)**2<(mx-nx-cx)**2+(my-ny-cy)**2: nx,ny=-nx,-ny
        if abs(a[1]-20.94)<0.06 and abs(b[1]-20.94)<0.06: continue
        if abs(a[1]-20.93)<0.06 and abs(b[1]-20.93)<0.06: continue
        if abs(a[1]-21.87)<0.03 and abs(b[1]-21.88)<0.03: continue
        walls.append([[ [a[0]+nx*t/2,a[1]+ny*t/2],[b[0]+nx*t/2,b[1]+ny*t/2] ],t,None])
for c in CORES: core_walls(c)

# patch walls to close corner gaps around stair A
for pp,tt in [([[-1.2,23.85],[1.5,23.85]],0.2),
              ([[-3.6,23.85],[-2.2,23.85]],0.2),
              ([[-0.95,23.6],[-0.95,23.95]],0.2),
              ([[-3.5,21.96],[-2.2,21.96]],0.15),
              ([[1.5,20.9],[1.5,23.85]],0.2),
              ([[-1.0,21.0],[1.5,21.0]],0.15),
              ([[-3.0,27.15],[-3.0,31.1]],0.15),
              ([[0.3,27.15],[0.3,31.1]],0.15),
              ([[0.3,29.6],[1.5,29.6]],0.1),
              ([[-3.5,27.15],[1.5,27.15]],0.2)]:
    walls.append([pp,tt,None])
# ---------------- verify ----------------
facade_band = O.difference(O.buffer(-FAC))
wb = unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(p) for p,t,_ in walls])
free = O.difference(facade_band).difference(wb).difference(CU)
polys=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
assigned=[]; unused=[]
for p in polys:
    best=None; ba=0.0
    for cp,ty,un in cells:
        a=p.intersection(cp).area
        if a>ba: ba=a; best=(ty,un)
    if best and ba>0.3*p.area: assigned.append((p,best))
    else: unused.append(p)
print('spaces',len(polys),'unused',round(sum(p.area for p in unused),2))
for p in unused:
    if p.area>0.2: print('  UNUSED',round(p.area,2),[round(x,2) for x in p.bounds])
net=defaultdict(float); rooms=defaultdict(list)
for p,(ty,un) in assigned:
    if un is not None and ty!='balcony':
        net[un]+=p.area; rooms[un].append((ty,round(p.area,1)))
    if un is None: print('PUBLIC',ty,round(p.area,1),[round(x,2) for x in p.bounds])
for un in sorted(net):
    tgt=data['programme'][un]['net_area']
    print(f'unit{un}: net {net[un]:.1f} tgt {tgt} diff {net[un]-tgt:+.1f}  {sorted(rooms[un])}')
print('coverage', round(100*(1-sum(p.area for p in unused)/O.area),2))

fig,ax=plt.subplots(figsize=(22,7))
def plot(g,**kw):
    gs=g.geoms if g.geom_type.startswith('Multi') or g.geom_type=='GeometryCollection' else [g]
    for gg in gs:
        if gg.geom_type=='Polygon':
            x,y=gg.exterior.xy; ax.plot(x,y,**kw)
plot(O,color='k',lw=2); plot(wb,color='brown',lw=0.8)
for c in CORES: plot(c,color='blue',lw=1)
for p,(ty,un) in assigned:
    col='green' if un is None else ('orange' if ty=='balcony' else 'lightgreen')
    ax.fill(*p.exterior.xy,alpha=0.3,color=col)
    rp=p.representative_point()
    ax.text(rp.x,rp.y,f'{ty[:4]}{un if un is not None else ""}\n{p.area:.1f}',fontsize=6,ha='center')
for p in unused: ax.fill(*p.exterior.xy,alpha=0.6,color='red')
ax.set_aspect('equal'); ax.grid(True,lw=0.2)
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=130)
print('saved')

# ---------------- doors ----------------
DOORS = [
 (1.5,25.0,1.0,'entrance'), (-3.4,27.15,1.0,'entrance'), (15.86,25.0,1.0,'entrance'),
 (29.18,23.2,1.0,'entrance'), (32.44,23.6,1.0,'entrance'),
 (-1.6,23.775,1.0,'room'), (14.2,23.545,1.0,'room'), (30.8,23.495,1.0,'room'),
 # unit0
 (3.0,26.6,0.9,'room'), (7.2,26.6,0.9,'room'), (4.3,22.6,0.9,'room'), (7.6,22.6,0.9,'room'),
 (9.18,24.4,0.9,'room'), (7.6,25.8,0.9,'room'), (4.6,23.9,0.8,'room'), (6.2,23.9,0.8,'room'),
 (1.5,23.2,0.8,'room'), (2.69,20.4,0.9,'room'), (10.9,21.0,0.9,'room'),
 # unit1
 (-3.95,28.5,0.9,'room'), (-7.5,25.6,0.9,'room'), (-7.5,24.4,0.9,'room'), (-5.2,24.4,0.9,'room'),
 (-5.9,25.0,0.8,'room'), (-3.0,28.5,0.9,'room'), (0.3,28.4,0.8,'room'), (0.3,30.4,0.8,'room'),
 (-3.95,21.4,0.8,'room'), (-3.95,22.9,0.8,'room'), (-3.95,26.8,0.8,'room'), (-3.5,22.9,0.7,'room'), (-2.8,23.85,0.8,'room'), (-8.0,21.0,0.9,'room'),
 # unit2
 (17.0,28.3,0.9,'room'), (18.6,23.2,0.9,'room'), (18.9,22.0,0.9,'room'), (20.7,22.0,0.9,'room'),
 (18.6,27.4,0.9,'room'), (18.6,25.5,0.8,'room'), (21.3,26.6,0.8,'room'), (17.2,22.0,0.9,'room'),
 # unit3
 (27.4,28.3,0.9,'room'), (25.6,23.2,0.9,'room'), (24.0,22.0,0.9,'room'), (28.3,22.0,0.9,'room'),
 (25.6,27.4,0.9,'room'), (25.6,25.5,0.8,'room'), (23.0,26.6,0.8,'room'),
 # unit4
 (34.5,24.6,0.9,'room'), (37.3,24.6,0.9,'room'), (34.0,22.6,0.9,'room'), (36.7,22.6,0.8,'room'),
 (37.9,23.6,0.8,'room'), (35.0,21.0,0.9,'room'),
]
# check doors on walls
from shapely.geometry import Point as Pt
for (u,v,w,k) in DOORS:
    if not wb.contains(Pt(u,v)):
        print('DOOR NOT ON WALL', u, v, k)
# export
def r2(x): return round(x+0.0, 2)
out_walls=[]
for p,t,_ in walls:
    if t<=0: 
        out_walls.append({"path":[[r2(x),r2(y)] for x,y in unrot(LineString(p)).coords],"thickness":0})
    else:
        out_walls.append({"path":[[r2(x),r2(y)] for x,y in unrot(LineString(p)).coords],"thickness":t})
# recompute spaces from the EXPORTED (rounded) walls so labels match final geometry
wb2 = unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) if w['thickness']>0 else LineString(w['path']) for w in out_walls])
free2 = OUT.difference(OUT.difference(OUT.buffer(-FAC))).difference(wb2).difference(unary_union([Polygon(c['polygon']) for c in data['cores']]))
spaces2 = [g for g in (free2.geoms if free2.geom_type=='MultiPolygon' else [free2]) if g.area>0.15]
cells_orig = [(unrot(cp),ct,cu) for cp,ct,cu in cells]
out_labels=[]
for p in spaces2:
    bc=None; ba=0.0; bt=None; bu=None
    for cp,ct,cu in cells_orig:
        a=p.intersection(cp).area
        if a>ba: ba=a; bc=cp; bt=ct; bu=cu
    if bt is None: continue
    rp=p.representative_point()
    d={"at":[r2(rp.x),r2(rp.y)],"type":bt}
    if bu is not None: d["unit"]=bu
    out_labels.append(d)
out_doors=[]
for (u,v,w,k) in DOORS:
    q=unrot(Pt(u,v)); out_doors.append({"at":[r2(q.x),r2(q.y)],"width":w,"kind":k})
json.dump({"facade":FAC,"walls":out_walls,"labels":out_labels,"doors":out_doors},
          open('/home/agent/work/layout.json','w'), indent=1)
print('exported layout.json', len(out_walls),'walls',len(out_labels),'labels',len(out_doors),'doors')
