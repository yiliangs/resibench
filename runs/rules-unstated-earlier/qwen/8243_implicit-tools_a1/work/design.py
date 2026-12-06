import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiLineString
from shapely.ops import polygonize, unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
p1 = np.array([8.18, 27.42]); p2 = np.array([25.17, 6.7])
d = (p1 - p2); d = d / np.linalg.norm(d)
w = np.array([d[1], -d[0]])
O = np.array([16.99, 0.0])
ANG = math.degrees(math.atan2(d[1], d[0]))  # local y axis direction in global

def to_global(x, y):
    g = O + x * w + y * d
    return (float(g[0]), float(g[1]))

# ---- parameters (local frame) ----
F = 0.30          # facade
T = 0.15          # internal partition
D = 0.20          # demising / core wall
a = 4.10          # NW split (unit0 | unit1)
c = 4.10          # SE split (unit2 | unit3)
bN = 15.735       # NW boundary wall centreline (band 15.66..15.81)
bS = 11.085       # SE boundary wall centreline (band 11.01..11.16)
xE = 5.285        # corridor east wall (band 5.21..5.36)

# helper: west/east facade end x for a horizontal wall at height y
def west_end(y):
    if 19.25 <= y <= 23.28 or 3.85 <= y <= 7.57: return -1.27
    if 10.5 <= y <= 16.32 or y <= 0.72 or y >= 26.1: return 0.02
    return -1.06
def east_end(y):
    if 9.78 <= y <= 11.81 or 15.02 <= y <= 17.04: return 11.55
    if 11.81 < y < 15.02: return 10.69
    return 10.57

walls = []   # (path_local, thickness)
def W(pts, t): walls.append((pts, t))

# corridor east wall + core walls (0.15 flush with core faces, no encroachment)
W([(xE, 11.16), (xE, 15.66)], T)
W([(3.615, 12.75), (3.615, 14.10)], T)          # elevator west
W([(3.69, 14.175), (5.21, 14.175)], T)          # elevator north
W([(3.69, 12.675), (5.21, 12.675)], T)          # elevator south
# NW / SE boundary walls
W([(0.02, bN), (7.295, bN)], T)
W([(0.02, bS), (7.295, bS)], T)
# unit1 bedroom2 core walls (extension over stair main)
W([(7.22, 14.645), (east_end(14.645), 14.645)], T)
W([(7.295, 14.645), (7.295, bN)], T)
# unit3 bedroom2 core walls
W([(7.22, 12.195), (east_end(12.195), 12.195)], T)
W([(7.295, bS), (7.295, 12.195)], T)
# splits
W([(a, bN), (a, 26.79)], D)
W([(c, 0.0), (c, bS)], D)

# ---------- UNIT 0 (NW-SW) ----------
u0_hallW = 2.8     # hall west wall
u0_bathW = 1.4     # kitchen|bath divider
u0_bedN = 19.3     # bedroom north
u0_mid = 22.3      # living south
W([(west_end(u0_bedN), u0_bedN), (u0_hallW, u0_bedN)], T)          # bedroom north
W([(west_end(u0_mid), u0_mid), (u0_bathW, u0_mid)], 0.0)           # kitchen open to living
W([(u0_bathW, u0_mid), (a, u0_mid)], T)                            # bath+hall north
W([(u0_hallW, bN), (u0_hallW, u0_mid)], T)                         # hall west
W([(u0_bathW, u0_bedN), (u0_bathW, u0_mid)], T)                    # kitchen|bath
# ---------- UNIT 1 (NW-NE) ----------
u1_hallE = 5.4
u1_hallN = 17.9
u1_bed2N = 19.2
u1_north = 22.0
u1_kitW = 7.4
W([(a, u1_hallN), (7.295, u1_hallN)], T)
W([(u1_hallE, bN), (u1_hallE, u1_hallN)], T)
W([(7.295, bN), (7.295, u1_bed2N)], T)
W([(7.295, u1_bed2N), (east_end(u1_bed2N), u1_bed2N)], T)
W([(a, u1_north), (u1_kitW, u1_north)], T)
W([(u1_kitW, u1_north), (east_end(u1_north), u1_north)], 0.0)  # kitchen open to living
W([(u1_kitW, u1_north), (u1_kitW, 26.79)], T)
# ---------- UNIT 2 (SE-SW) mirror of unit0 ----------
u2_hallW = 2.8
u2_bathW = 1.4
u2_bedS = 7.5      # bedroom south
u2_mid = 4.49      # living north
W([(west_end(u2_bedS), u2_bedS), (u2_hallW, u2_bedS)], T)
W([(west_end(u2_mid), u2_mid), (u2_bathW, u2_mid)], 0.0)
W([(u2_bathW, u2_mid), (c, u2_mid)], T)
W([(u2_hallW, u2_mid), (u2_hallW, bS)], T)
W([(u2_bathW, u2_mid), (u2_bathW, u2_bedS)], T)
# ---------- UNIT 3 (SE-NE) mirror of unit1 ----------
u3_hallE = 5.4
u3_hallS = 8.9
u3_bed2S = 7.0
u3_south = 4.4
u3_kitW = 7.4
W([(c, u3_hallS), (7.295, u3_hallS)], T)
W([(u3_hallE, u3_hallS), (u3_hallE, bS)], T)
W([(7.295, u3_bed2S), (7.295, bS)], T)
W([(7.295, u3_bed2S), (east_end(u3_bed2S), u3_bed2S)], T)
W([(c, u3_south), (u3_kitW, u3_south)], T)
W([(u3_kitW, u3_south), (east_end(u3_south), u3_south)], 0.0)
W([(u3_kitW, 0.0), (u3_kitW, u3_south)], T)

# ---------- labels (local) ----------
labels = [
 (1.5, 24.4, 'living', 0),
 (0.5, 20.6, 'kitchen', 0),
 (0.8, 17.5, 'bedroom', 0),
 (3.45, 18.5, 'corridor', 0),
 (2.2, 20.6, 'bathroom', 0),
 ((a+u1_kitW)/2, 24.4, 'bedroom', 1),
 (9.0, 24.4, 'kitchen', 1),
 (5.5, 19.8, 'living', 1),
 (4.6, 16.8, 'corridor', 1),
 (6.3, 16.8, 'bathroom', 1),
 (9.0, 17.0, 'bedroom', 1),
 (1.5, 2.2, 'living', 2),
 (0.5, 6.1, 'kitchen', 2),
 (0.8, 9.3, 'bedroom', 2),
 (3.45, 8.0, 'corridor', 2),
 (2.2, 6.1, 'bathroom', 2),
 ((c+u3_kitW)/2, 2.2, 'bedroom', 3),
 (9.0, 2.2, 'kitchen', 3),
 (5.5, 6.6, 'living', 3),
 (4.6, 10.0, 'corridor', 3),
 (6.3, 10.0, 'bathroom', 3),
 (9.0, 9.5, 'bedroom', 3),
 (2.0, 13.4, 'corridor', None),
]
# ---------- doors (local) ----------
doors = [
 (3.45, bN, 0.95, 'entrance'),  # unit0
 (4.70, bN, 0.95, 'entrance'),  # unit1
 (3.45, bS, 0.95, 'entrance'),  # unit2
 (4.70, bS, 0.95, 'entrance'),  # unit3
 (xE, 15.1, 1.0, 'room'),       # stair
 (u0_hallW, 17.5, 0.8, 'room'), # u0 bedroom
 (u0_hallW, 20.6, 0.8, 'room'), # u0 bath
 (3.45, u0_mid, 0.8, 'room'),   # u0 hall->living
 (u1_hallE, 16.8, 0.8, 'room'), # u1 bath
 (4.6, u1_hallN, 0.8, 'room'),  # u1 hall->living
 (9.0, u1_bed2N, 0.8, 'room'),  # u1 bed2
 (5.5, u1_north, 0.8, 'room'),  # u1 bed1
 (u2_hallW, 9.3, 0.8, 'room'),  # u2 bedroom
 (u2_hallW, 6.1, 0.8, 'room'),  # u2 bath
 (3.45, u2_mid, 0.8, 'room'),   # u2 hall->living
 (u3_hallE, 10.0, 0.8, 'room'), # u3 bath
 (4.6, u3_hallS, 0.8, 'room'),  # u3 hall->living
 (9.0, u3_bed2S, 0.8, 'room'),  # u3 bed2
 (5.5, u3_south, 0.8, 'room'),  # u3 bed1
]

# ================= local arrangement, split walls at nodes =================
facade = F
inner_local = None
# inner outline in local coords
out_local = Polygon([loc for loc in [ (float((np.array(p)-O)@w), float((np.array(p)-O)@d)) for p in data['outline'] ]])
inner = out_local.buffer(-facade, join_style=2)
cores_local = [Polygon([(float((np.array(p)-O)@w), float((np.array(p)-O)@d)) for p in c['polygon']]) for c in data['cores']]

wall_lines = [LineString(pts) for pts, t in walls]
all_lines = [inner.boundary] + wall_lines + [cp.boundary for cp in cores_local]
U = unary_union(all_lines)
# node set
nodes = []
for g in getattr(U, 'geoms', [U]):
    nodes.extend(list(g.coords))
def on_seg(p, a, b, tol=1e-7):
    px,py=p; ax,ay=a; bx,by=b
    cross=(bx-ax)*(py-ay)-(by-ay)*(px-ax)
    if abs(cross)>tol: return False
    dot=(px-ax)*(bx-ax)+(py-ay)*(by-ay)
    L2=(bx-ax)**2+(by-ay)**2
    return -tol<=dot<=L2+tol
# split each wall at nodes lying on it
seg_walls = []  # (local_pts, t)
for pts, t in walls:
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        cuts=[a,b]
        for nd in nodes:
            if on_seg(nd,a,b) and nd!=a and nd!=b:
                cuts.append(nd)
        # sort along segment
        dx,dy=b[0]-a[0],b[1]-a[1]
        cuts=sorted(set(cuts), key=lambda p:(p[0]-a[0])*dx+(p[1]-a[1])*dy)
        for j in range(len(cuts)-1):
            seg_walls.append(([cuts[j],cuts[j+1]], t))

# faces in local
faces = list(polygonize(U))
buffers = [LineString(pts).buffer(t/2.0, cap_style=2) for pts,t in seg_walls if t>0]
sub = unary_union(buffers + cores_local)
def face_net(f): return f.difference(sub).area

def assign_local(x,y):
    p=Point(x,y)
    for f in faces:
        if f.covers(p): return f
    return None

report={}; face_of={}
for (x,y,typ,unit) in labels:
    f=assign_local(x,y)
    if f is None:
        print('LABEL NOT IN FACE',x,y,typ,unit); continue
    face_of[id(f)]=(f,typ,unit)
    report.setdefault(unit,[]).append((typ,face_net(f)))
print('=== per-unit net areas (local exact) ===')
targets={0:47,1:67,2:47,3:66}
for unit in [0,1,2,3,None]:
    items=report.get(unit,[]); tot=sum(ar for _,ar in items); tgt=targets.get(unit)
    print(f'unit {unit}: total {tot:.2f}'+(f'  target {tgt}  diff {tot-tgt:+.2f}' if tgt else ''))
    for typ,ar in items: print(f'    {typ:10s} {ar:.2f}')
used=set(face_of.keys())
print('=== unused faces >0.3 ===')
for f in faces:
    if id(f) not in used and face_net(f)>0.3:
        c=f.representative_point(); print(f'  unused {face_net(f):.2f} at ({c.x:.2f},{c.y:.2f})')

# ================= emit global rounded & grader-style verify =================
def r2(p): return [round(float(p[0]),2), round(float(p[1]),2)]
emit_walls=[]
for pts,t in seg_walls:
    gp=[r2(to_global(x,y)) for x,y in pts]
    if gp[0]==gp[-1] and len(gp)==2: continue
    emit_walls.append({'path':gp,'thickness':round(t,2)})
emit_labels=[{'at':r2(to_global(x,y)),'type':typ,**({'unit':unit} if unit is not None else {})} for (x,y,typ,unit) in labels]
# doors: snap to nearest emitted segment centreline
emit_doors=[]
for (x,y,wd,kind) in doors:
    g=to_global(x,y)
    best=None;bd=1e9
    for wl in emit_walls:
        if wl['thickness']<=0: continue
        ls=LineString(wl['path']); pr=ls.interpolate(ls.project(Point(g)))
        dd=ls.distance(Point(g))
        if dd<bd: bd=dd;best=pr
    emit_doors.append({'at':r2((best.x,best.y)),'width':wd,'kind':kind})

# grader-style reconstruction from rounded global
gOUT=OUT
ginner=gOUT.buffer(-facade, join_style=2)
gcores=[Polygon(c['polygon']) for c in data['cores']]
glines=[ginner.boundary]+[LineString(w['path']) for w in emit_walls]+[cp.boundary for cp in gcores]
gU=unary_union(glines)
gfaces=list(polygonize(gU))
gbuf=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2) for w in emit_walls if w['thickness']>0]+gcores)
def gnet(f): return f.difference(gbuf).area
def gassign(pt):
    p=Point(pt)
    for f in gfaces:
        if f.covers(p): return f
    return None
print('=== grader-style verify (rounded global) ===')
grep={}
for lb in emit_labels:
    f=gassign(lb['at'])
    if f is None: print('  LABEL LOST',lb); continue
    grep.setdefault(lb.get('unit'),[]).append((lb['type'],gnet(f)))
for unit in [0,1,2,3,None]:
    items=grep.get(unit,[]); tot=sum(a for _,a in items); tgt=targets.get(unit)
    print(f'unit {unit}: {tot:.2f}'+(f' target {tgt} diff {tot-tgt:+.2f}' if tgt else ''))
# door connectivity
print('=== door connectivity ===')
def faces_at_door(d):
    p=Point(d['at']); res=[]
    # sample around
    import math
    for ang in range(0,360,15):
        q=Point(p.x+0.4*math.cos(math.radians(ang)), p.y+0.4*math.sin(math.radians(ang)))
        for f in gfaces:
            if f.covers(q) and id(f) not in [id(x) for x in res]:
                res.append(f)
    return res
for d in emit_doors:
    fs=faces_at_door(d)
    labs=[]
    for f in fs:
        for lb in emit_labels:
            if f.covers(Point(lb['at'])): labs.append((lb['type'],lb.get('unit')))
    print(f"  {d['kind']:8s} {d['at']} -> {labs}")

json.dump({'facade':facade,'walls':emit_walls,'labels':emit_labels,'doors':emit_doors}, open('/home/agent/work/layout.json','w'))
print('WROTE layout.json  walls',len(emit_walls),'labels',len(emit_labels),'doors',len(emit_doors))
