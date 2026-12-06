import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity
from collections import defaultdict

DATA = json.loads(open('input.json').read())
OUT = Polygon(DATA['outline'])
PHI = math.radians(31.115); C,S = math.cos(PHI), math.sin(PHI)
def unrot(p):
    u,v=p; return (u*C+v*S, -u*S+v*C)
def R(g): return affinity.rotate(g, 31.115, origin=(0,0))
CORES=[]
for c in DATA['cores']:
    p=c['polygon']
    CORES.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
CORE_U=unary_union([R(c) for c in CORES]); OUT_U=R(OUT)
FAC=0.3; INNER_U=OUT_U.buffer(-FAC,join_style=2)

W=[]; Z=[]; L=[]; D=[]
def wall(pts,t): W.append((pts,t))
def zero(pts): Z.append(pts)
def lab(u,v,t,unit=None): L.append(((u,v),t,unit))
def door(u,v,w,k): D.append(((u,v),w,k))

# ---------- global / core walls ----------
wall([(0.17,17.82),(0.17,26.70)],0.2)
wall([(3.45,17.82),(3.45,26.70)],0.2)
wall([(-2.78,17.82),(1.54,17.82)],0.2)
wall([(1.54,14.18),(1.54,17.82)],0.2)
wall([(1.54,14.18),(2.86,14.18)],0.2)
wall([(2.90,14.18),(2.90,17.85)],0.12)      # stair right | unit0 (clear of core)
wall([(2.90,17.82),(7.0,17.82)],0.2)       # unit0 top | unit3
wall([(4.3,5.18),(4.3,14.18)],0.2)         # unit1 | unit0
wall([(1.0,14.18),(1.54,14.18)],0.2)
wall([(2.90,14.18),(4.3,14.18)],0.2)
wall([(2.90,17.84),(3.48,17.84),(3.48,18.12),(2.90,18.12),(2.90,17.84)],0.1)

# ---------- UNIT 2 (upper-left) ----------
wall([(-5.5,17.82),(-5.5,28.0)],0.12)
wall([(-1.7,17.82),(-1.7,24.0)],0.12)
zero([(-1.7,24.0),(-1.7,28.0)])
wall([(-9.34,22.0),(-5.5,22.0)],0.12)
wall([(-5.5,21.0),(0.17,21.0)],0.12)
wall([(-1.7,18.9),(0.17,18.9)],0.12)
wall([(-1.7,24.0),(0.17,24.0)],0.12)
lab(-7.4,24.3,'bedroom',2); lab(-7.4,19.9,'bedroom',2); lab(-3.6,19.4,'bedroom',2)
lab(-3.6,23.8,'living',2); lab(-0.7,25.3,'kitchen',2); lab(-0.7,22.5,'corridor',2)
lab(-0.7,19.9,'bathroom',2); lab(-0.7,18.3,'bathroom',2)
door(0.17,22.5,0.95,'entrance'); door(-1.7,22.5,0.85,'room'); door(-0.7,21.0,0.8,'room')
door(-5.5,24.3,0.85,'room'); door(-5.5,21.5,0.85,'room'); door(-3.6,21.0,0.85,'room')
door(-1.7,18.3,0.8,'room')
lab(1.8,24.0,'corridor')

# ---------- UNIT 3 (mirror u'=3.62-u) ----------
def mu(u): return round(3.62-u,2)
for pts,t in [([(-5.5,17.82),(-5.5,28.0)],0.12),([(-1.7,17.82),(-1.7,24.0)],0.12),
              ([(-9.34,22.0),(-5.5,22.0)],0.12),([(-5.5,21.0),(0.17,21.0)],0.12),
              ([(-1.7,18.9),(0.17,18.9)],0.12),([(-1.7,24.0),(0.17,24.0)],0.12)]:
    wall([(mu(a[0]),a[1]) for a in pts],t)
zero([(mu(-1.7),24.0),(mu(-1.7),28.0)])
for (u,v),t in [((-7.4,24.3),'bedroom'),((-7.4,19.9),'bedroom'),((-3.6,19.4),'bedroom'),
                ((-3.6,23.8),'living'),((-0.7,25.3),'kitchen'),((-0.7,22.5),'corridor'),
                ((-0.7,19.9),'bathroom'),((-0.7,18.3),'bathroom')]:
    lab(mu(u),v,t,3)
door(3.45,22.5,0.95,'entrance')
for (u,v),w in [((-1.7,22.5),0.85),((-0.7,21.0),0.8),((-5.5,24.3),0.85),
                ((-5.5,21.5),0.85),((-3.6,21.0),0.85),((-1.7,18.3),0.8)]:
    door(mu(u),v,w,'room')

# ---------- UNIT 1 (lower-left, 3.5) ----------
wall([(-3.55,10.3),(1.0,10.3)],0.12)
wall([(1.0,5.4),(1.0,10.3)],0.12)
zero([(1.0,10.3),(1.0,12.0)])
wall([(1.0,12.0),(1.0,14.18)],0.12)
wall([(-2.78,14.85),(1.54,14.85)],0.12)     # living|bed2
wall([(1.0,12.0),(4.3,12.0)],0.12)
wall([(1.0,8.6),(4.3,8.6)],0.12)
wall([(2.7,5.4),(2.7,12.0)],0.12)
lab(-1.5,12.5,'living',1); lab(-1.5,7.8,'bedroom',1); lab(-0.6,16.3,'bedroom',1)
lab(1.85,10.3,'kitchen',1); lab(3.5,10.3,'bathroom',1); lab(2.6,13.1,'corridor',1)
lab(1.85,7.0,'storeroom',1); lab(3.5,7.0,'storeroom',1)
door(2.2,14.18,0.95,'entrance'); door(1.0,13.1,0.85,'room'); door(3.5,12.0,0.8,'room')
door(-1.5,10.3,0.85,'room'); door(-1.0,14.85,0.85,'room')
door(1.85,8.6,0.8,'room'); door(3.5,8.6,0.8,'room')

# ---------- UNIT 0 (lower-right, 1.5) ----------
wall([(4.3,5.0),(4.3,17.82)],0.12)
wall([(2.90,15.8),(4.3,15.8)],0.12)         # hall|bath
wall([(4.3,11.6),(7.0,11.6)],0.12)          # dining|living
zero([(4.3,8.0),(7.0,8.0)])                 # kitchen open dining
wall([(7.0,4.83),(7.0,8.93)],0.12)
wall([(7.0,8.93),(8.16,8.93)],0.12)
lab(3.6,16.8,'corridor',0); lab(3.6,15.0,'bathroom',0); lab(5.6,14.5,'living',0)
lab(5.6,9.5,'dining',0); lab(5.6,6.5,'kitchen',0); lab(7.5,6.5,'balcony',0)
door(2.90,16.0,0.95,'entrance'); door(4.3,16.8,0.85,'room'); door(3.6,15.8,0.8,'room')
door(5.6,11.6,0.85,'room'); door(7.0,6.5,0.85,'room')

# ---------- normalize ----------
W=[([(round(a,2),round(b,2)) for a,b in p],t) for p,t in W]
Z=[[(round(a,2),round(b,2)) for a,b in p] for p in Z]
L=[((round(u,2),round(v,2)),t,un) for (u,v),t,un in L]
D=[((round(u,2),round(v,2)),w,k) for (u,v),w,k in D]

# ---------- output ----------
def op(pts): return [[round(x,2),round(y,2)] for x,y in (unrot(p) for p in pts)]
walls=[{"path":op(p),"thickness":t} for p,t in W]+[{"path":op(z),"thickness":0} for z in Z]
out={"facade":FAC,"walls":walls,
 "labels":[{"at":[round(x,2),round(y,2)],"type":t,**({"unit":un} if un is not None else {})} for (u,v),t,un in L for x,y in [unrot((u,v))]],
 "doors":[{"at":[round(x,2),round(y,2)],"width":w,"kind":k} for (u,v),w,k in D for x,y in [unrot((u,v))]]}
json.dump(out,open('layout.json','w'))

# ---------- local check ----------
lines=[INNER_U.boundary, CORE_U.boundary]+[LineString(p) for p,t in W]+[LineString(z) for z in Z]
faces=[f for f in polygonize(unary_union(lines)) if f.area>0.05 and OUT_U.contains(f.representative_point()) and not CORE_U.contains(f.representative_point())]
res=[]; used=set()
for (u,v),t,un in L:
    hit=[i for i,f in enumerate(faces) if f.contains(Point(u,v))]
    if not hit: print('MISS',t,un,(u,v)); continue
    if len(hit)>1: print('MULTI',t,un)
    used.add(hit[0]); res.append((t,un,faces[hit[0]].area))
net=defaultdict(float); rooms=defaultdict(list)
for t,un,a in res:
    rooms[un].append((t,round(a,2)))
    if t!='balcony' and un is not None: net[un]+=a
for un in sorted(net): print('unit',un,'face-net',round(net[un],2),rooms[un])
print('public corridor',round(sum(a for t,un,a in res if un is None),2))
print('unlabeled',round(sum(f.area for i,f in enumerate(faces) if i not in used),2))
