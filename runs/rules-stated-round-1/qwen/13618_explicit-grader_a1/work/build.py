import json, math
from shapely.geometry import Polygon, box, LineString, MultiLineString, Point
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

inp = json.load(open('input.json'))
fr = json.load(open('frame.json'))
theta = fr['theta']; minx=fr['minx']; miny=fr['miny']
t = math.radians(-theta)
def to_frame(p):
    x,y=p
    return (x*math.cos(t)-y*math.sin(t)-minx, x*math.sin(t)+y*math.cos(t)-miny)
def from_frame(p):
    u,v=p; u+=minx; v+=miny
    s=math.radians(theta)
    return (round(u*math.cos(s)-v*math.sin(s),2), round(u*math.sin(s)+v*math.cos(s),2))

outline_f = Polygon([to_frame(p) for p in inp['outline']])
cores_f = [Polygon([to_frame(p) for p in c['polygon']]) for c in inp['cores']]
FACADE=0.3
inner = outline_f.buffer(-FACADE, join_style=2)

# ---- layout definition in frame coords ----
walls=[]   # (path, thickness)
labels=[]  # (at, type, unit)
doors=[]   # (at, width, kind)
def W(path, th): walls.append((path,th))
def L(at,ty,u=None): labels.append((at,ty,u))
def D(at,w,k): doors.append((at,w,k))

# key coordinates
RU=12.55          # right inner face (approx; facade handles actual)
CL=6.7            # corridor left wall centerline
CR=8.05           # corridor right wall centerline
# stair edges (frame): S2 u2.745..5.24 v8.165..10.57 ; S3 u2.736..5.27 v24.72..27.13 ; S1 L v41.275..43.69
# vertical boundaries
v_bot=6.5         # unit4 top / corridor bottom
v_u1top=24.72     # mid-left top (=S3 bottom)
v_u2top=23.0      # right-lower unit2 top
v_corr_top=27.13  # corridor top (=S3 top)
# unit3 / unit0 split
v3L=36.0          # upper-left: unit3 below, unit0 above
v3R=35.0          # right: unit3 below, unit0 above
v0R=41.275        # right unit0 bottom region start handled by v3R

# ============ PUBLIC CORRIDOR ============
# main vertical corridor u CL..CR, v v_bot..v_corr_top
# left wall (CL) with openings at S2 and S3 via stubs; right wall (CR)
# We'll draw corridor as polygon region; walls:
# right wall CR from v_bot to v_corr_top
W([(CR,v_bot),(CR,v_corr_top)],0.15)
# left wall CL: segments avoiding stair stubs
# stub to S2: u5.24..CL at v8.7..10.0 ; stub to S3: u5.27..CL at v25.3..26.6
W([(CL,v_bot),(CL,8.7)],0.15)
W([(CL,10.0),(CL,25.3)],0.15)
W([(CL,26.6),(CL,v_corr_top)],0.15)
# stub walls (top/bottom of each stub)
W([(5.24,8.7),(CL,8.7)],0.15)
W([(5.24,10.0),(CL,10.0)],0.15)
W([(5.27,25.3),(CL,25.3)],0.15)
W([(5.27,26.6),(CL,26.6)],0.15)
# corridor bottom wall (v_bot) from CL to CR  (unit4 below)
W([(CL,v_bot),(CR,v_bot)],0.15)
# corridor top: open to above (unit3 wraps). top end at v_corr_top; draw cap? leave open to unit3 region? 
# corridor top must connect to S3 (left) - it does via stub. Above v_corr_top is unit space; wall between corridor and unit3:
W([(CL,v_corr_top),(CR,v_corr_top)],0.15)
L((7.4,16.0),'corridor')

# ============ UNIT 4 (2.5rm, 64) bottom band v0..v_bot full width ============
# also below-S2 left part u1.53..CL v v_bot..8.165 and left-of-S2 sliver
# demising top wall at v_bot from left facade to CL (unit4 vs corridor handled above CL..CR)
# unit4 top boundary: v_bot for u<CL ; then up around S2 left
# We'll define unit4 rooms:
# living (right part), bedroom, kitchen, bathroom, hall
# bottom band interior: u ~1.53..12.55, v ~0.3..6.5 (sloped bottom)
# split: bedroom left, living right, kitchen+bath middle-top
u4a=5.0   # vertical split bedroom|living area
# bedroom: u1.53..u4a, v0.3..6.5
# living: u4a..12.55, v0.3..4.3
# kitchen: u8.5..12.55 v4.3..6.5 ; bath u5.0..8.5 v4.3..6.5 ; hall u4a..5.0...
# Let's do: living u5.0..12.55 v0.3..4.5 ; kitchen u9.0..12.55 v4.5..6.5 ; bath u6.5..9.0 v4.5..6.5 ; hall u5.0..6.5 v4.5..6.5 ; bedroom u1.53..5.0 v0.3..6.5
W([(u4a,0.0),(u4a,v_bot)],0.12)            # bedroom | rest
W([(u4a,4.5),(RU,4.5)],0.12)              # living | upper strip
W([(6.5,4.5),(6.5,v_bot)],0.12)           # hall | bath
W([(9.0,4.5),(9.0,v_bot)],0.12)           # bath | kitchen
# unit4 top wall v_bot from left facade to CL (already corridor bottom CL..CR). left part:
W([(1.5,v_bot),(CL,v_bot)],0.15)
# below-S2 left part belongs to unit4: boundary up at u? S2 left u2.745; region u1.53..2.745 v6.5..10.57 (left of S2) unit4
# wall between unit4-belowS2 and corridor stub: at v8.165? S2 bottom. Draw unit4 boundary:
W([(2.745,v_bot),(2.745,10.57)],0.15)     # unit4 left-of-S2 | S2 (core wall)
W([(2.745,10.57),(5.24,10.57)],0.15)      # unit4? no this is S2 top -> unit1. 
# Actually left-of-S2 sliver u1.53..2.745 v6.5..10.57: top wall at 10.57 to unit1
W([(1.5,10.57),(2.745,10.57)],0.15)
# below-S2 region u2.745..CL v6.5..8.165 is corridor? we made corridor start CL. This region unit4:
# its top v8.165 = S2 bottom (core). right uCL = corridor left wall (drawed v_bot..8.7). 
# unit4 labels
L((3.2,3.0),'bedroom',4)
L((8.5,2.3),'living',4)
L((10.8,5.5),'kitchen',4)
L((7.7,5.5),'bathroom',4)
L((5.7,5.5),'corridor',4)
L((2.0,8.5),'storeroom',4)   # left-of-S2 sliver as storeroom
# doors unit4
D((7.4,v_bot),1.0,'entrance')      # onto corridor bottom (hall? hall at u5..6.5; entrance at 7.4 lands in bath!) fix later
D((u4a,3.0),0.85,'room')           # bedroom from living
D((6.0,4.5),0.8,'room')            # hall from living? hall u5..6.5 v4.5..6.5, living below
D((7.7,4.5),0.8,'room')            # bath from hall? bath u6.5..9 -> door at 7.7 on v4.5 faces living. 
D((10.8,4.5),0.8,'room')           # kitchen from living

# ============ UNIT 1 (3.5rm,72) mid-left v10.57..24.72 u facade..CL ============
# rooms: 2 bedrooms + living + kitchen + bath + hall
# width ~ facade(0.3..1.5)..6.7 ; length 14.15
# layout along v: bedroom1 v10.57..14.5 (left), living v14.5..20.9 (protrusion, wide), bedroom2 v20.9..24.72, kitchen/bath right column
u1r=5.0  # right column split (kitchen/bath) u5.0..6.7
W([(1.5,14.5),(u1r,14.5)],0.12)
W([(1.5,20.9),(u1r,20.9)],0.12)
W([(u1r,10.57),(u1r,24.72)],0.12)
W([(u1r,17.5),(CL,17.5)],0.12)
# top wall v24.72 (S3 bottom is core u2.736..5.27; left of S3 u facade..2.736 and right u5.27..CL)
W([(1.5,24.72),(2.736,24.72)],0.15)
W([(5.27,24.72),(CL,24.72)],0.15)
# bottom wall v10.57 left of S2 (u facade..2.745) done above; right of S2 u5.24..CL:
W([(5.24,10.57),(CL,10.57)],0.15)
# S2 top core wall u2.745..5.24 at 10.57 (unit1 touches S2) 
W([(2.745,10.57),(5.24,10.57)],0.15)
# S3 bottom core wall
W([(2.736,24.72),(5.27,24.72)],0.15)
L((3.0,12.5),'bedroom',1)
L((2.8,17.7),'living',1)
L((3.0,22.8),'bedroom',1)
L((5.8,14.0),'kitchen',1)
L((5.8,21.0),'bathroom',1)
L((5.8,17.0),'corridor',1)
D((3.5,10.57),1.0,'entrance')   # onto S2 top (direct stair)
D((3.0,14.5),0.85,'room')
D((3.0,20.9),0.85,'room')
D((5.8,17.5),0.8,'room')

# ============ UNIT 2 (3.5rm,72) right-lower u CR..12.55 v v_bot..v_u2top ============
# width 4.5, length 16.5 -> 2 bedrooms + living + kitchen + bath
W([(CR,12.0),(RU,12.0)],0.12)
W([(CR,17.5),(RU,17.5)],0.12)
W([(10.3,v_bot),(10.3,12.0)],0.12)
W([(10.3,17.5),(10.3,v_u2top)],0.12)
# top wall v_u2top
W([(CR,v_u2top),(RU,v_u2top)],0.15)
L((9.0,9.0),'living',2)
L((11.4,9.0),'kitchen',2)
L((9.0,14.7),'bedroom',2)
L((11.4,14.7),'bathroom',2)
L((9.0,20.0),'bedroom',2)
L((11.4,20.0),'corridor',2)
D((CR,9.0),1.0,'entrance')
D((10.3,9.0),0.8,'room')
D((9.0,12.0),0.85,'room')
D((11.4,17.5),0.8,'room')

# ============ UNIT 3 (3.5rm,72) upper-left v27.13..v3L + right v27.13..v3R ============
# wraps above corridor top
# upper-left part u facade..CL v27.13..v3L ; right part u CR..12.55 v27.13..v3R ; connector u CL..CR v27.13..min
# living in connector+right, bedrooms upper-left, kitchen/bath
W([(1.5,31.5),(CL,31.5)],0.12)
W([(CL,v3L),(CR,v3L)],0.15)   # unit3|unit0 upper-left
W([(CR,v3R),(RU,v3R)],0.15)   # unit3|unit0 right
W([(10.3,27.13),(10.3,v3R)],0.12)
W([(CR,31.0),(10.3,31.0)],0.12)
# S3 top core wall u2.736..5.27 at 27.13
W([(2.736,27.13),(5.27,27.13)],0.15)
W([(1.5,27.13),(2.736,27.13)],0.15)
W([(5.27,27.13),(CL,27.13)],0.15)
L((3.0,29.3),'bedroom',3)
L((3.0,33.8),'bedroom',3)
L((9.0,29.0),'living',3)
L((11.4,29.0),'kitchen',3)
L((9.0,33.0),'bathroom',3)
L((7.4,29.0),'corridor',3)
D((3.5,27.13),1.0,'entrance')  # onto S3 top
D((3.0,31.5),0.85,'room')
D((10.3,29.0),0.8,'room')
D((9.0,31.0),0.8,'room')

# ============ UNIT 0 (5.5rm,122) top + upper-left v3L..41.275 + right v3R..41.275 + top band ============
# 4 bedrooms + living + kitchen + 2 baths (>=3 bedrooms ->2 baths)
# top band v43.69..49.77 full width; around S1; right v3R..43.69; upper-left v3L..43.69
# S1 core walls
W([(2.735,41.275),(5.49,41.275)],0.15)
W([(5.49,41.275),(5.49,42.39)],0.15)
W([(3.67,42.39),(5.49,42.39)],0.15)
W([(3.67,42.39),(3.67,43.69)],0.15)
W([(2.735,43.69),(3.67,43.69)],0.15)
W([(2.735,41.275),(2.735,43.69)],0.15)
# unit0 internal: right column bedrooms, top living etc. (rough)
W([(8.0,v3R),(8.0,43.69)],0.12)
W([(8.0,38.5),(RU,38.5)],0.12)
W([(1.5,46.0),(12.55,46.0)],0.12)
W([(5.0,43.69),(5.0,46.0)],0.12)
W([(9.0,46.0),(9.0,49.7)],0.12)
W([(5.0,46.0),(5.0,49.7)],0.12)
L((9.5,36.7),'bedroom',0)
L((9.5,41.0),'bedroom',0)
L((6.5,44.8),'living',0)
L((3.0,44.8),'bedroom',0)
L((3.0,47.8),'bedroom',0)
L((7.0,47.8),'kitchen',0)
L((10.8,47.8),'bathroom',0)
L((6.5,40.0),'corridor',0)
L((3.0,38.5),'bathroom',0)
D((4.5,42.39),1.0,'entrance')  # onto S1 upper edge (L-notch)
D((8.0,36.7),0.85,'room')
D((8.0,41.0),0.85,'room')
D((5.0,44.8),0.85,'room')
D((3.0,46.0),0.85,'room')
D((7.0,46.0),0.8,'room')
D((10.8,46.0),0.8,'room')

# ---- emit JSON ----
out={'facade':FACADE,
 'walls':[{'path':[from_frame(p) for p in path],'thickness':th} for path,th in walls],
 'labels':[{'at':from_frame(at),'type':ty,**({'unit':u} if u is not None else {})} for at,ty,u in labels],
 'doors':[{'at':from_frame(at),'width':w,'kind':k} for at,w,k in doors]}
json.dump(out,open('layout.json','w'),indent=1)

# ---- self check: reconstruct spaces ----
wall_bands=[]
for path,th in walls:
    if th>0:
        ln=LineString(path)
        wall_bands.append(ln.buffer(th/2, cap_style=2, join_style=2))
facade_band = outline_f.difference(inner)
free = outline_f.difference(unary_union(wall_bands+[facade_band]+cores_f))
# split by zero-thickness walls
zero=[LineString(p) for p,th in walls if th==0]
polys=[free]
for ln in zero:
    new=[]
    for p in polys:
        if p.intersects(ln):
            new.extend(split(p,ln).geoms)
        else: new.append(p)
    polys=new
# connected components
comps=[]
for p in polys:
    if p.area<0.05: continue
    comps.append(p)
print('num components',len(comps),'total free area',round(sum(c.area for c in comps),2))
unit_area={}
for at,ty,u in labels:
    pt=Point(at)
    found=[c for c in comps if c.contains(pt)]
    if not found:
        print('LABEL NOT IN SPACE',at,ty,u); continue
    c=found[0]
    if u is not None and ty!='balcony':
        unit_area[u]=unit_area.get(u,0)+c.area
    print(f'{ty:10s} u={u} area={c.area:6.2f} at={at}')
print('UNIT NET AREAS:')
for u in sorted(unit_area):
    tgt=inp['programme'][u]['net_area']
    print(f'unit {u}: {unit_area[u]:.2f}  target {tgt}  dev {100*(unit_area[u]-tgt)/tgt:+.1f}%')
covered = sum(c.area for c in comps)+unary_union(wall_bands+[facade_band]+cores_f).area
print('coverage approx', round(covered/outline_f.area*100,1))
