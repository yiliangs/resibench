import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
p0 = np.array([13.05,55.47]); p1 = np.array([41.85,7.59])
d = (p1-p0)/np.linalg.norm(p1-p0); n = np.array([-d[1], d[0]])
org = np.array([0.41,48.13])
def rot(p):
    v = np.array(p)-org; return (float(v@d), float(v@n))
def inv(q):
    v = org + q[0]*d + q[1]*n; return (float(v[0]), float(v[1]))

FAC = 0.3
ro = Polygon([rot(p) for p in data['outline']])
cores_rot = []
for c in data['cores']:
    poly = c['polygon']
    ext = poly['exterior'] if isinstance(poly,dict) else poly
    cores_rot.append((c['type'], Polygon([rot(p) for p in ext])))
cores_union = unary_union([p for _,p in cores_rot])
inner = ro.buffer(-FAC)

# ---- parameters (rotated) ----
tA=8.89; tB=8.93; tcb=7.5
sA_w=13.90; sA_e=19.50; sB_w=36.58; sB_e=42.23
s_top=14.31; s_bot=-0.80; s_end=56.12
s_u1=14.0      # unit1 east (SW)
s_u2w=19.5     # unit2 west (= stair A east, no SW tail)
s_split=28.0
s_u4e=36.58    # unit4 east (= stair B west, no SW tail)
s_u5w=42.1     # unit5 west (SW)
s_cA_w=10.0; s_cB_e=46.1

walls=[]  # (pts, th)
doors=[]  # (at_rot, width, kind)
labels=[] # (at_rot, type, unit)
def W(pts,th): walls.append((pts,th))
def D(at,w,k): doors.append((at,w,k))
def L(at,t,u=None): labels.append((at,t,u))

# ===== boundary / demising / core walls =====
W([(sA_w,tA),(sA_w,s_top)],0.3); W([(sA_e,tA),(sA_e,s_top)],0.3)
W([(sB_w,tB),(sB_w,s_top)],0.3); W([(sB_e,tB),(sB_e,s_top)],0.3)
# corridor A main (south wall solid over unit1, open over bulgeA)
W([(s_cA_w,tcb),(s_u1,tcb)],0.15)
W([(s_u1,tcb),(sA_e,tcb)],0.0)
W([(s_cA_w,tcb),(s_cA_w,tA)],0.15)
W([(s_cA_w,tA),(sA_w,tA)],0.15)
W([(sA_e,tcb),(sA_e,tA)],0.15)
# corridor B main (south wall solid over unit5, open over bulgeB)
W([(sB_w,tcb),(s_u5w,tcb)],0.0)
W([(s_u5w,tcb),(s_cB_e,tcb)],0.15)
W([(s_cB_e,tcb),(s_cB_e,tB)],0.15)
W([(sB_e,tB),(s_cB_e,tB)],0.15)
W([(sB_w,tcb),(sB_w,tB)],0.15)
# demising
W([(0,tA),(s_cA_w,tA)],0.2)            # unit0 / unit1 strip
W([(s_u1,s_bot),(s_u1,tcb)],0.2)       # unit1 / bulgeA
W([(s_u2w,s_bot),(s_u2w,tcb)],0.2)     # bulgeA / unit2
W([(s_split,s_bot),(s_split,s_top)],0.3)# unit2 / unit4
W([(s_u4e,s_bot),(s_u4e,tcb)],0.2)     # unit4 / bulgeB
W([(s_u5w,s_bot),(s_u5w,tcb)],0.2)     # bulgeB / unit5
W([(s_cB_e,tB),(s_end,tB)],0.2)        # unit3 / unit5 strip
# bulge openings to main corridor (zero thickness = open)
W([(s_u1,tcb),(s_u2w,tcb)],0.0)        # bulgeA open to corridorA
W([(s_u4e,tcb),(s_u5w,tcb)],0.0)       # bulgeB open to corridorB
# unit1 strip / unit1 SW internal boundary handled below
# unit5 strip / unit5 SW internal boundary handled below

# ===== internal subdivision helper =====
rooms=[]  # (rect(s0,t0,s1,t1), type, unit)
def subdivide(s0,t0,s1,t1,unit,spec):
    # spec: list of (frac, type, open?) sequential splits along s then t handled manually
    pass

def room(s0,t0,s1,t1,typ,unit):
    rooms.append(((s0,t0,s1,t1),typ,unit))
    L(((s0+s1)/2,(t0+t1)/2),typ,unit)

def iwall_v(s,t0,t1,th=0.1,door=None,dw=0.8):
    W([(s,t0),(s,t1)],th)
    if door is not None: D((s,door),dw,'room')
def iwall_h(t,s0,s1,th=0.1,door=None,dw=0.8):
    W([(s0,t),(s1,t)],th)
    if door is not None: D((door,t),dw,'room')

# ---------- UNIT 0 (2.5, 68): NE bar s0-13.9, t8.89-14.31 ----------
# entrance from corridorA at south wall t=8.89, s~12
u=0
iwall_v(5.6, tA, 11.7, th=0.15)              # living | bath (solid below kitchen)
iwall_v(8.3, tA, s_top, th=0.15, door=9.6)   # bedroom zone
iwall_h(11.7, 5.6, 8.3, th=0.15, door=7.0)   # bath/kitchen split
iwall_h(10.6, 8.3, sA_w, th=0.15, door=12.0) # hall / bedroom-east
room(0.0,tA,5.6,s_top,'living',u)            # living west (open kitchen below)
room(5.6,11.7,8.3,s_top,'kitchen',u)
room(5.6,tA,8.3,11.7,'bathroom',u)
room(8.3,10.6,sA_w,s_top,'bedroom',u)
room(8.3,tA,sA_w,10.6,'corridor',u)
# open plan living-kitchen: make wall s=5.6 above 11.7 zero
# (override) handled by drawing 0 wall segment
W([(5.6,11.7),(5.6,s_top)],0.0)
D((12.0,tA),1.0,'entrance')

# ---------- UNIT 3 (2.5, 68): NE bar s42.23-56.12, t8.93-14.31 ----------
u=3
iwall_v(50.5, tB, 11.7)
iwall_v(47.8, tB, s_top, door=9.7)
iwall_h(11.7, 47.8, 50.5, door=49.0)
iwall_h(10.6, sB_e, 47.8, door=44.0)
room(50.5,tB,s_end,s_top,'living',u)
room(47.8,11.7,50.5,s_top,'kitchen',u)
room(47.8,tB,50.5,11.7,'bathroom',u)
room(sB_e,10.6,47.8,s_top,'bedroom',u)
room(sB_e,tB,47.8,10.6,'corridor',u)
W([(50.5,11.7),(50.5,s_top)],0.0)
D((44.0,tB),1.0,'entrance')

# ---------- UNIT 1 (4.5,111): SW s0-14 t<7.5 + strip s0-10 t7.5-8.89 ----------
u=1
# strip is entrance hall; connect to SW via opening at t=7.5 s0-10
W([(0,tcb),(s_cA_w,tcb)],0.1)
D((5.0,tcb),0.9,'room')
# SW bar s0-14, t bot-7.5 : rooms along s
iwall_v(5.2, s_bot, tcb, door=4.0)       # living | bed1
iwall_v(8.6, s_bot, tcb, door=2.0)       # bed1 | bed2
iwall_v(11.4, s_bot, tcb, door=2.0)      # bed2 | service
iwall_h(3.4, 11.4, s_u1, door=12.6)      # bath / kitchen+store
iwall_h(5.4, 11.4, s_u1, door=12.6)
room(0.0,s_bot,5.2,tcb,'living',u)
room(5.2,s_bot,8.6,tcb,'bedroom',u)
room(8.6,s_bot,11.4,tcb,'bedroom',u)
room(11.4,5.4,s_u1,tcb,'kitchen',u)
room(11.4,3.4,s_u1,5.4,'bathroom',u)
room(11.4,s_bot,s_u1,3.4,'bedroom',u)
room(0.0,tcb,s_cA_w,tA,'corridor',u)     # entrance strip
D((s_cA_w,8.2),1.0,'entrance')           # entrance from corridorA west end into strip

# ---------- UNIT 5 (4.5,114): SW s42.1-56.12 + strip s46.1-56.12 ----------
u=5
W([(s_cB_e,tcb),(s_end,tcb)],0.1)
D((51.0,tcb),0.9,'room')
iwall_v(50.9, s_bot, tcb, door=4.0)
iwall_v(47.5, s_bot, tcb, door=2.0)
iwall_v(44.7, s_bot, tcb, door=2.0)
iwall_h(3.4, s_u5w, 44.7, door=43.4)
iwall_h(5.4, s_u5w, 44.7, door=43.4)
room(50.9,s_bot,s_end,tcb,'living',u)
room(47.5,s_bot,50.9,tcb,'bedroom',u)
room(44.7,s_bot,47.5,tcb,'bedroom',u)
room(s_u5w,5.4,44.7,tcb,'kitchen',u)
room(s_u5w,3.4,44.7,5.4,'bathroom',u)
room(s_u5w,s_bot,44.7,3.4,'bedroom',u)
room(s_cB_e,tcb,s_end,tB,'corridor',u)
D((s_cB_e,8.2),1.0,'entrance')

# ---------- UNIT 2 (4.5,111): block s19.5-28 full + SW tail s18.9-19.5 ----------
u=2
iwall_h(7.0, sA_e, s_split, th=0.2)         # north bedrooms/hall | south living
iwall_v(22.0, 7.0, s_top, th=0.15)          # hall/bed1 | bed2
iwall_v(25.0, 7.0, s_top, th=0.15)          # bed2 | bed3
iwall_h(9.5, sA_e, 22.0, th=0.15, door=20.7)# hall | bed1
iwall_h(2.0, 25.0, s_split, th=0.15)        # bath | storeroom (solid)
iwall_v(25.0, s_bot, 7.0, th=0.15)          # living | kitchen/bath/store
iwall_h(4.0, 25.0, s_split, door=26.5)      # kitchen | bath
# doors
D((20.7,7.0),0.8,'room')                    # hall -> living
D((23.5,7.0),0.8,'room')                    # living -> bed2
D((26.5,7.0),0.8,'room')                    # kitchen -> bed3
D((25.0,3.0),0.8,'room')                    # living -> bath
D((26.5,2.0),0.8,'room')                    # corridor -> store
W([(sA_e,2.0),(25.0,2.0)],0.0)              # corridor open to living
room(sA_e,7.0,22.0,9.5,'corridor',u)        # entrance hall
room(sA_e,9.5,22.0,s_top,'bedroom',u)
room(22.0,7.0,25.0,s_top,'bedroom',u)
room(25.0,7.0,s_split,s_top,'bedroom',u)
room(sA_e,2.0,25.0,7.0,'living',u)
room(25.0,4.0,s_split,7.0,'kitchen',u)
room(25.0,2.0,s_split,4.0,'bathroom',u)
room(25.0,s_bot,s_split,2.0,'storeroom',u)
room(sA_e,s_bot,25.0,2.0,'corridor',u)
D((sA_e,8.2),1.0,'entrance')

# ---------- UNIT 4 (4.5,114): block s28-36.6 full + SW tail s36.6-37.3 ----------
u=4
iwall_h(7.0, s_split, sB_w)
iwall_v(34.1, 7.0, s_top)
iwall_v(31.1, 7.0, s_top)
iwall_h(9.5, 34.1, sB_w, door=35.3)
iwall_h(2.0, s_split, 31.1)
iwall_v(31.1, s_bot, 7.0)
iwall_h(4.0, s_split, 31.1, door=29.6)
D((35.3,7.0),0.8,'room')
D((32.6,7.0),0.8,'room')
D((29.6,7.0),0.8,'room')
D((31.1,3.0),0.8,'room')
D((29.6,2.0),0.8,'room')
W([(31.1,2.0),(sB_w,2.0)],0.0)
room(34.1,7.0,sB_w,9.5,'corridor',u)
room(34.1,9.5,sB_w,s_top,'bedroom',u)
room(31.1,7.0,34.1,s_top,'bedroom',u)
room(s_split,7.0,31.1,s_top,'bedroom',u)
room(31.1,2.0,sB_w,7.0,'living',u)
room(s_split,4.0,31.1,7.0,'kitchen',u)
room(s_split,2.0,31.1,4.0,'bathroom',u)
room(s_split,s_bot,31.1,2.0,'storeroom',u)
room(31.1,s_bot,sB_w,2.0,'corridor',u)
D((sB_w,8.2),1.0,'entrance')

# ===== public corridor labels =====
L((15.0,8.2),'corridor')          # corridor A main
L((16.4,3.5),'corridor')          # bulge A
L((41.0,8.2),'corridor')          # corridor B main
L((39.7,3.5),'corridor')          # bulge B

# ===== build geometry & verify =====
def snap(p):
    s,t=p
    if abs(t-14.31)<0.02: t=14.7
    if abs(t-(-0.80))<0.02: t=-1.0
    if abs(s-56.12)<0.02: s=56.6
    if abs(s-0.0)<0.02: s=-0.5
    return (s,t)
def wall_polys():
    ps=[]
    for pts,th in walls:
        if th<=0: continue
        pts=[snap(p) for p in pts]
        ps.append(LineString(pts).buffer(th/2,cap_style=2,join_style=2))
    return unary_union(ps)
wp=wall_polys()
free=inner.difference(wp).difference(cores_union)

# assign each connected free piece to a label
from shapely.ops import polygonize
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
targets={0:68,1:111,2:111,3:68,4:114,5:114}
unit_area={u:0.0 for u in range(6)}
unlabeled=[]
label_pts=[(Point(a),t,u) for a,t,u in labels]
for pc in pieces:
    found=None
    for pt,t,u in label_pts:
        if pc.contains(pt):
            found=(t,u); break
    if found is None:
        unlabeled.append(round(pc.area,2)); continue
    t,u=found
    if u is not None:
        unit_area[u]+=pc.area
print('PIECES',len(pieces),'unlabeled areas',sorted(unlabeled,reverse=True)[:15])
for u in range(6):
    print('unit',u,'target',targets[u],'net',round(unit_area[u],2),'diff',round(unit_area[u]-targets[u],2))
print('total net',round(sum(unit_area.values()),2))

# ===== connectivity: cut door openings, check components =====
openings=[]
for at,w,k in doors:
    s,t=at
    openings.append(box(s-w/2,t-w/2,s+w/2,t+w/2))
wp2=wp.difference(unary_union(openings))
free2=inner.difference(wp2).difference(cores_union)
pieces2=list(free2.geoms) if free2.geom_type=='MultiPolygon' else [free2]
# map labels to components
comp_of={}
for i,pc in enumerate(pieces2):
    for j,(pt,t,u) in enumerate(label_pts):
        if pc.contains(pt):
            comp_of[j]=i
# group labels by component
from collections import defaultdict
comp_labels=defaultdict(list)
for j,i in comp_of.items():
    comp_labels[i].append(labels[j])
stair_polys=[p for ty,p in cores_rot if ty=='staircase']
print('--- components ---')
ok=True
for i,labs in comp_labels.items():
    pc=pieces2[i]
    units=set(u for _,t,u in labs if u is not None)
    has_pub=any(t=='corridor' and u is None for _,t,u in labs)
    touches_stair=any(pc.distance(sp)<0.05 for sp in stair_polys)
    print('comp',i,'area',round(pc.area,1),'units',sorted(units),'public',has_pub,'stair',touches_stair)
    if units and not has_pub: ok=False; print('  !! unit component without public corridor')
    if has_pub and not touches_stair: ok=False; print('  !! public corridor not touching stair')
# every room label must be in a component with its unit's entrance -> check no isolated single-room comp
for j,(pt,t,u) in enumerate(label_pts):
    if j not in comp_of:
        print('  !! label not placed',labels[j]); ok=False
print('CONNECTIVITY OK' if ok else 'CONNECTIVITY PROBLEMS')

# ===== door-on-wall check =====
for at,w,k in doors:
    if not wp.contains(Point(at)):
        print('  !! door not on wall',at,k)

# ===== emit JSON in original coords =====
def r2(p):
    q=inv(p); return [round(q[0],2),round(q[1],2)]
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for pts,th in walls:
    out['walls'].append({'path':[r2(snap(p)) for p in pts],'thickness':th})
for at,t,u in labels:
    ld={'at':r2(at),'type':t}
    if u is not None: ld['unit']=u
    out['labels'].append(ld)
for at,w,k in doors:
    out['doors'].append({'at':r2(at),'width':w,'kind':k})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('wrote layout.json: walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
