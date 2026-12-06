import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity
from facade import to_uv, from_uv, facade_v, outline

FAC = 0.3
data = json.load(open('/home/agent/work/input.json'))
interior = outline.buffer(-FAC, join_style=2)
core_solids=[]
for c in data['cores']:
    poly=c['polygon']; ext=poly['exterior'] if isinstance(poly,dict) else poly
    core_solids.append(Polygon(ext))
cores_u = unary_union(core_solids)

# ---- design parameters (uv) ----
u5=10.25; u3=40.9; Tm=24.5; vb=-6.8
# stair faces (uv)
# stair1 east face u~15.6, west face u~11.17 ; stair2 west u~34.9, east u~39.4

walls=[]   # (path_uv, thickness)
labels=[]  # (u,v,type,unit)
doors=[]   # (u,v,width,kind)

def fv(u):
    vn,vs=facade_v(u); return vn,vs

def V(u, v0, v1, t):
    # vertical wall at u from v0 to v1; 'N'/'S' resolve to facade band centre
    vn,vs=fv(u)
    a = vn-0.15 if v0=='N' else v0
    b = vs+0.15 if v1=='S' else v1
    walls.append(([(u,a),(u,b)], t))
def H(v, u0, u1, t):
    walls.append(([(u0,v),(u1,v)], t))
def P(path, t):
    walls.append((path,t))
def L(u,v,typ,unit=None):
    labels.append((u,v,typ,unit))
def D(u,v,w,kind):
    doors.append((u,v,w,kind))

# ================= DEMISING / CORE WALLS =================
# unit5 east wall: straight at u5 (small sliver to stair1 west face left unused)
V(u5,'N','S',0.2)
# stair1 east / MidA west / L1 east / S1 east : u=15.60 full
V(15.60,'N','S',0.2)
# MidA | MidB / unit4 : Tm full
V(Tm,'N','S',0.2)
# stair2 west / MidB east / L2 west : u=34.90 down to landing line (unit4 continues south)
V(34.90,'N',vb,0.2)
# unit3 west wall (jog): north against stair2 east u=39.45, south u3
vn3,_=fv(39.45)
P([(39.45,vn3-0.15),(39.45,-4.77),(u3,-4.77),(u3,fv(u3)[1]+0.15)],0.2)
# landing south walls
H(vb, u5, 15.60, 0.2)        # L1 south (unit0 north)
H(vb, 34.90, u3, 0.2)        # L2 south (unit4 north)
H(vb, Tm, 34.90, 0.2)        # unit2 (north) | unit4 (south) demising
# west tab balcony wall (u=0.15) separating tab from unit5
V(0.15,-3.45,-8.85,0.2)
# east tab is unit3 room: no wall at 49.7 (open to unit3) -> but tab connects via north/south? tab u49.7..52.94 v-3.5..-8.95 ; unit3 east edge ~49.6. Wall between? tab is part of unit3 bedroom, open. no wall.

# ================= UNIT 0 (28, 1.5) S1: u 10.4..15.60, v -6.8..S =================
# bathroom NW, kitchen NE open, living south
H(-8.7, u5, 15.60, 0.0)      # open line living | kitchen/bath
V(12.7, -8.7, vb, 0.12)      # bath | kitchen
H(-8.7, u5, 12.7, 0.12)      # bath | living (wall)
H(-8.7, 12.7, 15.60, 0.0)    # kitchen | living (open)
L(11.5,-7.7,'bathroom',0)
L(14.2,-7.7,'kitchen',0)
L(13.0,-11.0,'living',0)
D(14.0,vb,0.9,'entrance')    # entrance from L1 into kitchen
D(12.7,-7.8,0.75,'room')     # bath door from kitchen
# bath door should be from kitchen side: at u=12.7 v=-8.0 (kitchen east) ok

# ================= UNIT 2 (65, 2.5) MidB north: u 24.5..34.90, v N..-6.8 =================
# north rooms: bedroom west, living east ; south: bath, kitchen, hall
H(-3.6, Tm, 34.90, 0.12)     # north rooms | south service
V(28.7, 'N', -3.6, 0.12)     # bedroom | living
V(26.7, -3.6, vb, 0.12)      # bath | kitchen
V(30.0, -3.6, vb, 0.12)      # kitchen | hall
L(26.5,-1.8,'bedroom',2)
L(31.8,-1.8,'living',2)
L(25.5,-5.2,'bathroom',2)
L(28.3,-5.2,'kitchen',2)
L(32.5,-5.2,'corridor',2)
D(34.90,-4.2,0.9,'entrance') # entrance from stair2 west face into hall
D(30.0,-5.0,0.8,'room')      # hall|kitchen
D(28.7,-2.0,0.8,'room')      # living|bedroom
D(26.7,-5.0,0.75,'room')     # kitchen|bath
D(31.0,-3.6,0.8,'room')      # living|hall

# ================= UNIT 1 (99, 4.5) MidA: u 15.60..24.5 full =================
# hall west strip (entrance from stair1); living NE on facade; beds N & S; bath/storage middle
V(17.2, 'N', -8.6, 0.12)     # hall | rest
V(20.8, 'N', -8.6, 0.12)     # bed1/living boundary (living east runs full depth to -8.6)
H(-4.4, 17.2, 20.8, 0.12)    # bed1 | middle (bath/storage)
H(-8.6, 15.60, Tm, 0.12)     # middle/hall | south rooms
V(19.3, -4.4, -8.6, 0.12)    # bath | storage
V(19.0, -8.6, 'S', 0.12)     # bed2 | bed3
V(22.0, -8.6, 'S', 0.12)     # bed3 | kitchen
L(16.4,-4.0,'corridor',1)
L(19.0,-2.2,'bedroom',1)
L(22.6,-4.0,'living',1)
L(18.2,-6.5,'bathroom',1)
L(20.0,-6.5,'storeroom',1)
L(17.3,-10.8,'bedroom',1)
L(20.5,-10.8,'bedroom',1)
L(23.2,-10.8,'kitchen',1)
D(15.60,-3.0,0.9,'entrance') # stair1 east face -> hall
D(17.2,-2.2,0.8,'room')      # hall | bed1
D(20.8,-2.2,0.8,'room')      # bed1 | living
D(17.2,-6.5,0.75,'room')     # hall | bath
D(16.5,-8.6,0.8,'room')      # hall | bed2
D(20.5,-8.6,0.8,'room')      # living | bed3
D(23.2,-8.6,0.8,'room')      # living | kitchen

# ================= UNIT 4 (82, 3.5) S2: u 24.5..40.9, v -6.8..S =================
# north corridor strip; full-depth south rooms; kitchen open to living
H(-8.1, Tm, u3, 0.12)        # corridor | south rooms
V(30.0, -8.1, 'S', 0.0)      # living | kitchen (open)
V(33.0, -8.1, 'S', 0.12)     # kitchen | bath
V(35.0, -8.1, 'S', 0.12)     # bath | bedroom
V(37.9, -8.1, 'S', 0.12)     # bedroom | bedroom2
L(32.0,-7.45,'corridor',4)
L(27.2,-10.3,'living',4)
L(31.5,-10.3,'kitchen',4)
L(34.0,-10.3,'bathroom',4)
L(36.4,-10.3,'bedroom',4)
L(39.4,-10.3,'bedroom',4)
D(37.0,vb,0.9,'entrance')    # from L2 into corridor
D(27.0,-8.1,0.8,'room')      # living | corridor
D(31.5,-8.1,0.8,'room')      # kitchen | corridor
D(34.0,-8.1,0.75,'room')     # bath | corridor
D(36.4,-8.1,0.8,'room')      # bedroom | corridor
D(39.4,-8.1,0.8,'room')      # bedroom2 | corridor

# ================= UNIT 3 (104, 4.5) east: u 39.45(N)/40.9(S)..49.6 + tab bedroom =================
H(-4.6, 39.45, 46.3, 0.12)   # north beds | middle (living east runs full depth)
V(43.0, 'N', -4.6, 0.12)     # bed1 | bed2
V(46.3, 'N', -8.8, 0.12)     # bed2/living boundary
H(-8.8, 40.9, 49.6, 0.12)    # middle | south
V(44.5, -4.6, -8.8, 0.12)    # hall | bath
V(45.5, -8.8, 'S', 0.12)     # bedroom3 | kitchen
V(49.65, -3.5, -8.95, 0.2)   # tab bedroom wall
L(41.2,-2.3,'bedroom',3)
L(44.6,-2.3,'bedroom',3)
L(48.0,-5.0,'living',3)
L(42.6,-6.7,'corridor',3)
L(45.4,-6.7,'bathroom',3)
L(43.0,-11.0,'bedroom',3)
L(47.5,-11.0,'kitchen',3)
L(51.3,-6.2,'balcony',3)     # east tab balcony
D(40.9,-5.5,0.9,'entrance')  # L2 east wall -> hall
D(44.5,-6.5,0.75,'room')     # hall | bath
D(42.0,-4.6,0.8,'room')      # bed1 | hall
D(43.7,-4.6,0.8,'room')      # bed2 | hall
D(46.3,-6.0,0.8,'room')      # living | bath
D(42.5,-8.8,0.8,'room')      # hall | dining
D(48.0,-8.8,0.8,'room')      # living | kitchen
D(49.65,-6.0,0.8,'room')     # bath/living | tab bedroom

# ================= UNIT 5 (116, 5.5) west: u 0.15..10.4 + tab balcony =================
H(-5.0, 0.15, u5, 0.12)      # north rooms | corridor
H(-6.2, 0.15, u5, 0.12)      # corridor | south rooms
V(3.6, 'N', -5.0, 0.12)
V(7.0, 'N', -5.0, 0.12)
V(5.8, -6.2, -10.0, 0.0)     # living | kitchen (open)
V(5.8, -10.0, 'S', 0.12)     # living | bed4
V(8.0, -6.2, -10.0, 0.12)    # kitchen | bath
H(-10.0, 5.8, u5, 0.12)      # kitchen/bath | bed4
L(1.9,-2.5,'bedroom',5)
L(5.3,-2.5,'bedroom',5)
L(8.7,-2.5,'bedroom',5)
L(5.0,-5.6,'corridor',5)
L(2.9,-9.0,'living',5)
L(6.9,-8.0,'kitchen',5)
L(9.2,-8.0,'bathroom',5)
L(8.1,-11.7,'bedroom',5)
D(u5,-5.6,0.9,'entrance')    # from L1 west wall into corridor
D(2.0,-5.0,0.8,'room')       # bed1 | corridor
D(5.3,-5.0,0.8,'room')       # bed2 | corridor
D(8.7,-5.0,0.8,'room')       # bed3 | corridor
D(3.0,-6.2,0.8,'room')       # living | corridor
D(6.9,-6.2,0.8,'room')       # kitchen | corridor
D(9.2,-6.2,0.75,'room')      # bath | corridor
D(7.0,-10.0,0.8,'room')      # bed4 | kitchen
# balcony (west tab)
L(-1.5,-6.0,'balcony',5)
D(0.15,-5.6,0.9,'room')      # balcony | corridor

# ================= PUBLIC LANDINGS =================
L(13.0,-6.0,'corridor')      # L1 south of stair1
L(37.5,-5.8,'corridor')      # L2 south of stair2

# ---- transform & emit ----
def r2(x): return round(x,2)
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for path,t in walls:
    out['walls'].append({'path':[[r2(from_uv(u,v)[0]),r2(from_uv(u,v)[1])] for u,v in path],'thickness':t})
for u,v,typ,unit in labels:
    x,y=from_uv(u,v); d={'at':[r2(x),r2(y)],'type':typ}
    if unit is not None: d['unit']=unit
    out['labels'].append(d)
for u,v,w,kind in doors:
    x,y=from_uv(u,v); out['doors'].append({'at':[r2(x),r2(y)],'width':w,'kind':kind})
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
