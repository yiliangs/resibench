import json, math, itertools
import numpy as np
from shapely.geometry import Polygon, Point, box, LineString, MultiPoint
from shapely.ops import unary_union, split
from shapely import affinity

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
B = np.array([0.0, 6.64])
u = np.array([22.96, 33.26]); u /= np.linalg.norm(u)
v = np.array([10.12, -6.64]); v /= np.linalg.norm(v)
M = np.column_stack([u, v]); det = abs(np.linalg.det(M))
def G(s,t):
    p = B + M@np.array([s,t]); return [round(float(p[0]),2), round(float(p[1]),2)]
def L(p): return np.linalg.solve(M, np.array(p)-B)
outline_l = Polygon([L(p) for p in data['outline']])
cores_l=[]
for c in data['cores']:
    p=c['polygon']
    if isinstance(p,dict): p=p['exterior']
    cores_l.append((c['type'], Polygon([L(q) for q in p])))
core_union=unary_union([p for _,p in cores_l])
FAC=0.3

# rooms: (s0,s1,t0,t1,type,unit)  unit None => public
R=[]
def room(s0,s1,t0,t1,ty,un): R.append((s0,s1,t0,t1,ty,un))
# ---- public halls ----
room(5.98,8.45,5.77,7.30,'corridor',None)   # H1
room(28.40,30.88,6.06,8.30,'corridor',None) # H2
# ---- unit 0 ----
room(0.00,4.20,0.00,3.85,'bedroom',0)
room(4.20,5.98,0.00,3.85,'storeroom',0)
room(0.00,2.90,3.85,5.75,'bathroom',0)
room(2.90,5.98,3.85,7.30,'corridor',0)
room(0.00,5.98,7.30,12.10,'living',0)
room(5.98,8.45,7.30,10.30,'kitchen',0)
room(5.98,8.45,10.30,12.10,'balcony',0)
# ---- unit 1 ----  s8.45..17.5
room(8.45,12.60,0.00,4.60,'bedroom',1)
room(12.60,17.50,0.00,4.60,'bedroom',1)
room(8.45,13.40,4.60,7.60,'corridor',1)
room(13.40,15.60,4.60,6.00,'bathroom',1)
room(15.60,17.50,4.60,6.00,'storeroom',1)
room(13.40,15.60,6.00,7.60,'bathroom',1)
room(8.45,13.40,7.60,12.30,'living',1)
room(13.40,15.60,7.60,12.30,'kitchen',1)
room(15.60,17.50,6.00,12.30,'balcony',1)
# ---- unit 2 ---- s17.5..28.4
room(17.50,21.00,0.00,5.20,'bedroom',2)
room(21.00,24.60,0.00,5.20,'bedroom',2)
room(24.60,28.40,0.00,5.20,'bedroom',2)
room(17.50,28.40,5.20,7.00,'corridor',2)
room(17.50,20.50,7.00,8.60,'bathroom',2)
room(20.50,23.00,7.00,8.60,'bathroom',2)
room(23.00,28.40,7.00,8.60,'corridor',2)
room(17.50,22.00,8.60,13.06,'living',2)
room(22.00,25.80,8.60,10.00,'kitchen',2)
room(25.80,28.40,8.60,13.06,'bedroom',2)
room(22.00,25.80,10.00,13.06,'balcony',2)
# ---- unit 3 ---- s30.88..40.7 + wrap s28.4..30.88 t8.3..13.06
room(30.88,34.80,0.00,5.60,'bedroom',3)
room(34.80,40.70,0.00,5.60,'bedroom',3)
room(30.88,35.60,5.60,8.80,'corridor',3)
room(35.60,37.60,5.60,8.80,'bathroom',3)
room(37.60,40.70,5.60,8.80,'bedroom',3)
room(30.88,35.60,8.80,13.50,'living',3)
room(35.60,38.60,8.80,11.00,'kitchen',3)
room(38.60,40.70,8.80,13.50,'storeroom',3)
room(35.60,38.60,11.00,13.50,'balcony',3)
room(28.40,30.88,8.30,10.60,'dining',3)
room(28.40,30.88,10.60,13.06,'dining',3)

# open-plan pairs (zero thickness) identified by room index pairs
def idx(s,t,un):
    for i,(s0,s1,t0,t1,ty,u) in enumerate(R):
        if u==un and s0-1e-6<=s<=s1+1e-6 and t0-1e-6<=t<=t1+1e-6: return i
    return None
OPEN=set()
def openc(ra,rb):
    ia=R.index(ra); ib=R.index(rb)
    OPEN.add(frozenset((ia,ib)))
def find(s0,s1,t0,t1,ty,un):
    return (s0,s1,t0,t1,ty,un)
openc(find(0.00,5.98,7.30,12.10,'living',0), find(5.98,8.45,7.30,10.30,'kitchen',0))
openc(find(8.45,13.40,7.60,12.30,'living',1), find(13.40,15.60,7.60,12.30,'kitchen',1))
openc(find(17.50,22.00,8.60,13.06,'living',2), find(22.00,25.80,8.60,10.00,'kitchen',2))
openc(find(17.50,28.40,5.20,7.00,'corridor',2), find(23.00,28.40,7.00,8.60,'corridor',2))
openc(find(30.88,35.60,8.80,13.50,'living',3), find(35.60,38.60,8.80,11.00,'kitchen',3))
openc(find(28.40,30.88,8.30,10.60,'dining',3), find(28.40,30.88,10.60,13.06,'dining',3))

# ---- derive walls from adjacency ----
# collect edges: for each room, its 4 sides; merge collinear adjacent same-thickness
segs={}  # (orientation, coord, a0,a1) -> thickness
def add_seg(orient,coord,a0,a1,th):
    if a1-a0<1e-6: return
    key=(orient,round(coord,4))
    segs.setdefault(key,[]).append([a0,a1,th])
EPS=1e-6
for i,(s0,s1,t0,t1,ty,un) in enumerate(R):
    sides=[('t',t0,s0,s1),('t',t1,s0,s1),('s',s0,t0,t1),('s',s1,t0,t1)]
    for orient,coord,a0,a1 in sides:
        # find neighbor across this side
        nb=None
        for j,(b0,b1,c0,c1,ty2,un2) in enumerate(R):
            if j==i: continue
            if orient=='t':
                if abs((c1 if coord==t0 else c0)-coord)<EPS and not(b1<a0+EPS or b0>a1-EPS):
                    nb=j; break
            else:
                if abs((b1 if coord==s0 else b0)-coord)<EPS and not(c1<a0+EPS or c0>a1-EPS):
                    nb=j; break
        if nb is None:
            # boundary: facade or core. If it faces a core, draw demising wall.
            if orient=='t':
                outward = coord-0.05 if coord==t0 else coord+0.05
                mp=Point((a0+a1)/2, outward)
            else:
                outward = coord-0.05 if coord==s0 else coord+0.05
                mp=Point(outward,(a0+a1)/2)
            if core_union.contains(mp):
                add_seg(orient,coord,a0,a1,0.2)
            continue
        b0,b1,c0,c1,ty2,un2=R[nb]
        if frozenset((i,nb)) in OPEN:
            th=0.0
        elif un!=un2:
            th=0.2
        else:
            th=0.12
        add_seg(orient,coord,a0,a1,th)
# merge intervals per key, keep max thickness per subinterval
walls_local=[]
for (orient,coord),ivs in segs.items():
    pts=sorted(set([x for a,b,t in ivs for x in (a,b)]))
    for k in range(len(pts)-1):
        a0,a1=pts[k],pts[k+1]
        cov=[t for a,b,t in ivs if a<=a0+EPS and b>=a1-EPS]
        if not cov: continue
        walls_local.append((orient,coord,a0,a1,max(cov)))
# core demising walls: ring around each core where it meets a unit (draw core outline offset)
for typ,poly in cores_l:
    if typ=='shaft':
        # ring just outside shaft
        ring=poly.buffer(0.06).exterior.coords[:]
        walls_local.append(('ring',ring,0.1,0,0))
    else:
        pass  # staircase demising handled by straight core-facing room walls

# stair bounding-box demising rings (seal slant wedges + facade gap)
for (s0,s1,t0,t1) in [(5.98,8.45,0.30,5.77),(28.40,30.88,1.26,6.06)]:
    add_seg('s',s0,t0,t1,0.2); add_seg('s',s1,t0,t1,0.2)
    add_seg('t',t0,s0,s1,0.2); add_seg('t',t1,s0,s1,0.2)
# re-merge after adding
walls_local=[]
for (orient,coord),ivs in segs.items():
    pts=sorted(set([x for a,b,t in ivs for x in (a,b)]))
    for k in range(len(pts)-1):
        a0,a1=pts[k],pts[k+1]
        cov=[t for a,b,t in ivs if a<=a0+EPS and b>=a1-EPS]
        if not cov: continue
        walls_local.append((orient,coord,a0,a1,max(cov)))
for typ,poly in cores_l:
    if typ=='shaft':
        walls_local.append(('ring',poly.buffer(0.06).exterior.coords[:],0.1,0,0))

# ---- labels at room centers (trimmed to outline) ----
labels_local=[]
LOVR={(5.98,8.45,10.30,12.10,'balcony',0):(7.2,11.0),(15.60,17.50,6.00,12.30,'balcony',1):(16.5,9.5),(22.00,25.80,10.00,13.06,'balcony',2):(24.0,11.5),(35.60,38.60,11.00,13.50,'balcony',3):(37.0,12.0)}
for s0,s1,t0,t1,ty,un in R:
    cx,cy=LOVR.get((s0,s1,t0,t1,ty,un),((s0+s1)/2,(t0+t1)/2))
    labels_local.append((cx,cy,ty,un))

# ---- doors: (s,t,width,kind,orient) ----
DOORS=[
 (7.2,5.77,1.0,'room','s'),
 (7.2,7.30,0.95,'entrance','s'),
 (8.45,6.5,0.95,'entrance','t'),
 (29.6,6.06,1.0,'room','s'),
 (29.6,8.30,0.95,'entrance','s'),
 (28.40,6.0,0.95,'entrance','t'),
 # u0
 (3.0,3.85,0.8,'room','s'),
 (2.90,4.9,0.7,'room','t'),
 (4.4,7.30,1.2,'room','s'),
 (7.2,10.30,0.8,'room','s'),
 (5.0,3.85,0.7,'room','s'),
 # u1
 (10.5,4.60,0.8,'room','s'),
 (15.0,4.60,0.8,'room','s'),
 (13.40,5.30,0.7,'room','t'),
 (15.60,5.30,0.7,'room','t'),
 (13.40,6.80,0.7,'room','t'),
 (11.0,7.60,1.2,'room','s'),
 (15.60,9.50,0.8,'room','t'),
 # u2
 (19.2,5.20,0.8,'room','s'),
 (22.8,5.20,0.8,'room','s'),
 (26.5,5.20,0.8,'room','s'),
 (19.0,7.00,0.7,'room','s'),
 (21.7,7.00,0.7,'room','s'),
 (20.0,8.60,1.2,'room','s'),
 (24.0,8.60,0.9,'room','s'),
 (27.0,8.60,0.8,'room','s'),
 (24.0,10.00,0.8,'room','s'),
 # u3
 (32.8,5.60,0.8,'room','s'),
 (35.2,5.60,0.8,'room','s'),
 (34.5,5.60,0.7,'room','s'),
 (35.60,7.20,0.7,'room','t'),
 (37.60,7.20,0.7,'room','t'),
 (33.0,8.80,1.2,'room','s'),
 (36.6,8.80,0.9,'room','s'),
 (39.0,8.80,0.8,'room','s'),
 (37.0,11.00,0.8,'room','s'),
 (30.88,9.4,0.9,'room','t'),
]

# ---------- emit global JSON ----------
def seg_to_path(orient,coord,a0,a1):
    if orient=='t': return [G(a0,coord),G(a1,coord)]
    return [G(coord,a0),G(coord,a1)]
def local_path(item):
    orient,coord,a0,a1,th=item
    if orient=='ring': return [list(p) for p in coord]
    if orient=='s': return [[coord,a0],[coord,a1]]
    return [[a0,coord],[a1,coord]]
walls=[]
for item in walls_local:
    orient,coord,a0,a1,th=item
    walls.append({"path":[G(*p) for p in local_path(item)],"thickness":th})
LOVR={(5.98,8.45,10.30,12.10,'balcony',0):(7.2,11.0),(15.60,17.50,6.00,12.30,'balcony',1):(16.5,9.5),(22.00,25.80,10.00,13.06,'balcony',2):(24.0,11.5),(35.60,38.60,11.00,13.50,'balcony',3):(37.0,12.0)}
labels=[]
for s0,s1,t0,t1,ty,un in R:
    pt=LOVR.get((s0,s1,t0,t1,ty,un),((s0+s1)/2,(t0+t1)/2))
    labels.append({"at":G(*pt),"type":ty,**({"unit":un} if un is not None else {})})
doors=[{"at":G(s,t),"width":w,"kind":k} for s,t,w,k,o in DOORS]
json.dump({"facade":FAC,"walls":walls,"labels":labels,"doors":doors}, open('/home/agent/work/layout.json','w'))

# ---------- checker ----------
fac_band=outline_l.difference(outline_l.buffer(-FAC))
wp=[]
for item in walls_local:
    orient,coord,a0,a1,th=item
    if orient=='ring':
        wp.append(Polygon(coord).buffer(th/2,cap_style=2))
    elif th>0:
        wp.append(LineString(local_path(item)).buffer(th/2,cap_style=2))
    else:
        wp.append(LineString(local_path(item)).buffer(0.004,cap_style=2))
wall_union=unary_union(wp)
door_polys=[]
for s,t,w,k,o in DOORS:
    door_polys.append(box(s-w/2,t-0.35,s+w/2,t+0.35) if o=='s' else box(s-0.35,t-w/2,s+0.35,t+w/2))
door_union=unary_union(door_polys)
barrier=unary_union([fac_band, wall_union, core_union])
free=outline_l.difference(barrier)
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.02]
net={0:0,1:0,2:0,3:0}; assigned=[]; unmatched=[]
comp_of={}
for s,t,ty,un in labels_local:
    p=Point(s,t); found=None
    for ci,c in enumerate(comps):
        if c.contains(p): found=ci; break
    if found is None: unmatched.append((round(s,2),round(t,2),ty,un)); continue
    comp_of[(s,t,ty,un)]=found
    a=comps[found].area*det
    assigned.append((ty,un,round(a,1)))
    if un is not None and ty!='balcony': net[un]+=a
lab_comps=[comps[f] for f in set(comp_of.values())]
covered=unary_union([fac_band,wall_union,core_union,door_union]+lab_comps).area
print('NET',{k:round(v,1) for k,v in net.items()},'targets',[70,88,110,107])
print('coverage%',round(100*covered/outline_l.area,2),'comps',len(comps),'labels',len(labels_local))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
fig,ax=plt.subplots(figsize=(10,16))
ax.add_patch(MPoly(np.array(outline_l.exterior.coords),fill=False,ec='k',lw=2))
for c in comps:
    ax.add_patch(MPoly(np.array(c.exterior.coords),fc='#cfe8ff',ec='none',alpha=0.6))
for item in walls_local:
    orient,coord,a0,a1,th=item
    if orient=='ring':
        ax.add_patch(MPoly(np.array(coord),fc='gray',ec='k',lw=0.5))
    else:
        p=np.array(local_path(item)); ax.plot(p[:,0],p[:,1],'k-',lw=max(0.5,th*8))
for typ,poly in cores_l:
    ax.add_patch(MPoly(np.array(poly.exterior.coords),fc='orange',ec='r',lw=1))
for s,t,ty,un in labels_local:
    ax.plot(s,t,'r.',ms=3); ax.annotate(f'{un}:{ty[:3]}',(s,t),fontsize=5)
ax.set_xlim(-1,42); ax.set_ylim(-1,15); ax.set_aspect('equal'); ax.invert_yaxis()
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=130)
# ---- connectivity verification ----
def region_at(p):
    for ci,c in enumerate(comps):
        if c.contains(p): return ('room',ci)
    for ki,(typ,poly) in enumerate(cores_l):
        if poly.contains(p): return ('core',ki)
    return None
import collections
adj=collections.defaultdict(set)
def link(a,b):
    if a and b and a!=b: adj[a].add(b); adj[b].add(a)
for s,t,w,k,o in DOORS:
    if o=='s': p1=Point(s,t-0.25); p2=Point(s,t+0.25)
    else: p1=Point(s-0.25,t); p2=Point(s+0.25,t)
    link(region_at(p1),region_at(p2))
for item in walls_local:
    orient,coord,a0,a1,th=item
    if orient=='ring' or th!=0: continue
    m=(a0+a1)/2
    if orient=='s': p1=Point(coord-0.05,m); p2=Point(coord+0.05,m)
    else: p1=Point(m,coord-0.05); p2=Point(m,coord+0.05)
    link(region_at(p1),region_at(p2))
# label -> region
lab_region={}
for (s,t,ty,un),ci in comp_of.items(): lab_region[(ty,un)]=('room',ci)
def reach(start):
    seen={start}; st=[start]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    return seen
stair_idx=[i for i,(typ,_) in enumerate(cores_l) if typ=='staircase']
pub=set()
for i in stair_idx: pub|=reach(('core',i))
problems=[]
for un in range(4):
    regs=[('room',ci) for (s,t,ty,u),ci in comp_of.items() if u==un and ty!='balcony']
    ent=[r for r in regs if any(n in pub for n in adj[r])]
    if not ent: problems.append(f'u{un} no entrance to public'); continue
    seen=reach(ent[0])
    for r in regs:
        if r not in seen: problems.append(f'u{un} room disconnected {r}')
print('CONNECT problems:', problems if problems else 'none')
print('ROOM AREAS:')
for (s,t,ty,un),ci in sorted(comp_of.items(),key=lambda x:(str(x[0][3]),x[0][2])):
    print(f'  u{un} {ty:9s} {comps[ci].area*det:5.1f}')
print('unmatched',unmatched)
for ci,c in enumerate(comps):
    ls=[(ty,un) for (s,t,ty,un),f in comp_of.items() if f==ci]
    if len(ls)!=1:
        print('COMP',ci,'area',round(c.area*det,1),'bounds',tuple(round(x,1) for x in c.bounds),'labels',ls)
