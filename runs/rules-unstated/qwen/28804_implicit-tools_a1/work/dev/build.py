import numpy as np, math, json
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
import shapely

outline=[[0.17,5.82],[0.0,5.88],[3.11,14.27],[3.94,16.52],[4.04,16.48],[4.05,16.51],[11.03,13.92],[12.54,13.36],[12.66,13.7],[12.73,13.88],[13.02,14.65],[13.17,15.08],[13.18,15.08],[13.26,15.3],[22.28,11.96],[22.61,11.84],[18.76,1.46],[18.75,1.46],[18.66,1.21],[18.65,1.19],[16.83,1.86],[16.34,2.04],[15.58,0.0],[14.63,0.35],[13.13,0.91],[13.42,1.71],[9.3,3.24],[8.69,1.6],[8.58,1.28],[7.26,1.77],[4.42,2.82],[4.15,2.92],[3.86,2.13],[1.4,3.04],[1.92,4.44],[2.16,5.08]]
core=[[9.49,11.79],[11.79,10.93],[10.22,6.68],[7.91,7.54]]
d=np.array(core[1])-np.array(core[0]); d=d/np.linalg.norm(d)
th=math.atan2(d[1],d[0])
R=np.array([[math.cos(th),math.sin(th)],[-math.sin(th),math.cos(th)]])
def loc(p):
    q=R@np.array(p); return [q[0],q[1]]
def glob(p):
    q=R.T@np.array(p); return [round(float(q[0]),2),round(float(q[1]),2)]

OUT=Polygon(outline)
CORE=Polygon(core)
FAC=0.30

# ---- design in local coords ----
# walls: (path_local, thickness)
W=[]
def wall(pts,t): W.append((pts,t))
# labels local: (x,y,type,unit)
L=[]
def lab(x,y,t,u=None): L.append((x,y,t,u))
# doors local: (x,y,width,kind)
D=[]
def door(x,y,w,k): D.append((x,y,w,k))

# ===== Scheme C-modified =====
# core local a[4.76,7.23] b[9.83,14.37]
# public corridor south of core: a[4.76,9.0] b[8.3,9.83]
# unit1 west+south-central ; unit0 east
# demising a=9.0 for b<9.83 ; core east face a=7.23 for b>=9.83

# --- core surrounding walls (th .2, inner face on core) ---
wall([[4.66,9.83],[4.66,14.37]],0.2)   # core west / unit1
wall([[7.33,9.83],[7.33,14.37]],0.2)   # core east / unit0
wall([[4.76,14.47],[7.23,14.47]],0.2)  # core north / unit0 bath (north strip)
# core south open to corridor

# --- public corridor enclosure ---
wall([[4.76,8.3],[9.0,8.3]],0.2)       # corridor south
wall([[4.76,8.3],[4.76,9.83]],0.2)     # corridor west (unit1 entrance wall)
wall([[9.0,8.3],[9.0,9.83]],0.2)       # corridor east (unit0 entrance wall)
wall([[7.23,9.83],[9.0,9.83]],0.2)     # corridor north east of core (unit0)

# --- demising unit0/unit1 south ---
wall([[9.0,6.3],[9.0,8.3]],0.2)
# demising north of core: unit1 BR2 vs unit0 north-strip bath at a=4.66
wall([[4.66,14.37],[4.66,16.9]],0.2)
# unit0 strip vs east block partition a=9.0 (internal) b 9.83..19
wall([[9.0,9.83],[9.0,19.0]],0.12)

# ===== UNIT 1 (west) =====
# BR1 a[-2.07,1.2] b[12.6,16.88]; BR2 a[1.2,4.56] b[12.6,16.88]
wall([[1.2,12.6],[1.2,16.88]],0.12)
wall([[-2.07,12.6],[4.66,12.6]],0.12)   # bedrooms south wall (hall north)
# hall horizontal a[0.0,4.56] b[11.4,12.6]; storage a[-2.07,0] b[11.4,12.6]
wall([[0.0,11.4],[0.0,12.6]],0.12)
wall([[-2.07,11.4],[4.56,11.4]],0.12)   # hall south / living north (west part)
# entrance hall vertical a[3.3,4.56] b[8.4,11.4]
wall([[3.3,8.3],[3.3,11.4]],0.12)
# bathroom a[1.5,3.3] b[8.3,11.4]
wall([[1.5,8.3],[1.5,11.4]],0.12)
wall([[1.5,8.3],[3.3,8.3]],0.12)
# living east boundary a=4.56 for b<8.3 ; kitchen open at a=4.76 b<8.3
wall([[4.56,4.2],[4.56,8.3]],0.12)
# kitchen / living open separator
wall([[4.76,4.2],[4.76,8.3]],0.0)
# south-central north wall b=8.3 already corridor south wall spans 4.76..9.0
# unit1 south-central east demising a=9.0 b6.3..8.3 done

# ===== UNIT 0 (east) =====
# entrance hall a[9.1,11.2] b[8.4,10.6]
wall([[11.2,8.3],[11.2,10.6]],0.12)
wall([[9.1,10.6],[11.2,10.6]],0.12)
# corridor a[9.1,10.3] b[10.6,14.6]
wall([[10.3,10.6],[10.3,14.6]],0.12)
# horizontal corridor branch a[10.3,13.4] b[13.4,14.6]
wall([[10.3,13.4],[13.4,13.4]],0.12)
wall([[10.3,14.6],[17.05,14.6]],0.12)  # bedrooms south wall
# BR1 a[13.4,17.05] b[14.6,19]; BR2 a[10.3,13.4] b[14.6,19]
wall([[13.4,14.6],[13.4,19.0]],0.12)
# BR3 a[13.4,17.05] b[10.6,13.4]
wall([[13.4,10.6],[13.4,13.4]],0.12)
wall([[13.4,10.6],[17.05,10.6]],0.12)
# strip service rooms a[7.43,8.9]
wall([[7.43,12.0],[8.9,12.0]],0.12)   # storage / WC
wall([[7.43,14.0],[8.9,14.0]],0.12)   # WC / bath
# living / kitchen open separator in south-east
wall([[11.98,5.45],[11.98,8.0]],0.0)
wall([[11.98,8.0],[13.5,8.0]],0.0)

# ---- labels ----
lab(-0.7,14.7,'bedroom',1)
lab(2.9,14.7,'bedroom',1)
lab(2.2,12.0,'corridor',1)     # hall horizontal
lab(-1.0,12.0,'storeroom',1)
lab(3.9,9.8,'corridor',1)      # entrance hall vertical
lab(2.4,9.8,'bathroom',1)
lab(0.0,6.0,'living',1)
lab(6.5,6.0,'kitchen',1)
# unit0
lab(10.1,9.5,'corridor',0)     # entrance hall
lab(9.7,12.5,'corridor',0)     # corridor
lab(8.1,11.0,'storeroom',0)
lab(8.1,13.0,'bathroom',0)     # WC labelled bathroom
lab(8.1,16.5,'bathroom',0)
lab(15.2,16.8,'bedroom',0)
lab(11.8,16.8,'bedroom',0)
lab(15.2,12.0,'bedroom',0)
lab(13.0,7.0,'living',0)
lab(11.0,6.5,'kitchen',0)
lab(6.0,15.6,'bathroom',0)     # north strip bath
# public corridor
lab(6.0,9.0,'corridor')

# ---- doors ----
door(4.76,9.0,1.0,'entrance')   # unit1
door(9.0,9.0,1.0,'entrance')    # unit0
# unit1 room doors
door(0.6,12.6,0.8,'room')  # BR1
door(2.8,12.6,0.8,'room')  # BR2
door(-0.0,12.0,0.7,'room') # storage from hall (wall a=0)
door(2.4,11.4,0.8,'room')  # bath from hall horizontal
door(3.9,8.3,0.8,'room')   # entrance hall -> ? south is living/kitchen
door(1.0,8.3,0.8,'room')   # living -> bath? bath south wall b8.3 a1.5..3.3
door(4.76,6.0,0.9,'room')  # living-kitchen open (door in zero wall)
# unit0 room doors
door(9.0,11.0,0.8,'room')  # storage
door(9.0,13.0,0.8,'room')  # WC
door(9.0,16.5,0.8,'room')  # bath
door(15.2,14.6,0.8,'room') # BR1
door(11.8,14.6,0.8,'room') # BR2
door(15.2,13.4,0.8,'room') # BR3 (north wall from corridor branch)
door(10.3,12.0,0.8,'room') # corridor -> living (wall a=10.3 b10.6..13.4)
door(7.33,15.6,0.8,'room') # north strip bath from strip? wall a=7.33 b14.37..16.9
door(11.98,6.5,0.9,'room') # kitchen-living open

# ---- transform & build ----
walls_g=[{"path":[glob(p) for p in pts],"thickness":t} for pts,t in W]
labels_g=[{"at":glob([x,y]),"type":t,**({"unit":u} if u is not None else {})} for x,y,t,u in L]
doors_g=[{"at":glob([x,y]),"width":w,"kind":k} for x,y,w,k in D]

# checker
facband=OUT.difference(OUT.buffer(-FAC))
wp=[]
for pts,t in W:
    if t<=0: continue
    ls=LineString([glob(p) for p in pts])
    wp.append(ls.buffer(t/2.0,cap_style=2))
wallsu=unary_union(wp)
free=OUT.buffer(-FAC).difference(wallsu).difference(CORE)
comps=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
# match labels
res=[]
unused=0.0
for c in comps:
    matched=None
    for lg in labels_g:
        if c.contains(Point(lg["at"])):
            matched=lg; break
    if matched is None:
        unused+=c.area
    else:
        res.append((matched.get("unit"),matched["type"],round(c.area,2)))
net={}
for u,t,a in res:
    if u is not None and t!='balcony':
        net[u]=net.get(u,0)+a
print("plate",round(OUT.area,2))
print("unused",round(unused,2),"coverage%",round(100*(1-unused/OUT.area),2))
for u in sorted(net): print("unit",u,"net",round(net[u],2))
print("public corridor",round(sum(a for u,t,a in res if u is None),2))
for r in sorted(res,key=lambda r:(str(r[0]),r[1])): print(r)
json.dump({"facade":FAC,"walls":walls_g,"labels":labels_g,"doors":doors_g},open("/home/agent/work/dev/layout_draft.json","w"))
