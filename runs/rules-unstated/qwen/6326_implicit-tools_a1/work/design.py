import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
C, S = 0.94923, -0.31449
OU, OV = 1.21, 3.645
def to_world(p):
    u, v = p[0]-OU, p[1]+OV
    return (round(C*u - S*v, 2), round(S*u + C*v, 2))
def to_local(p):
    x, y = p
    return (C*x + S*y + OU, -S*x + C*y - OV)

FAC = 0.2
walls = []   # (path_local, thickness)
labels = []  # (at_local, type, unit)
doors = []   # (at_local, width, kind)

def W(path, t):
    walls.append((path, t))
def L(at, typ, unit=None):
    labels.append((at, typ, unit))
def D(at, w, kind):
    doors.append((at, w, kind))

WE, EE, SE, NE = 0.12, 12.12, 0.12, 47.62  # wall ends inside facade band

# ---------------- UNIT 2 (S) ----------------
W([(WE,7.05),(9.4,7.05)],0.2)            # S1 core A south / pocket south
W([(3.8,SE),(3.8,7.13)],0.1)             # S2
W([(WE,3.6),(3.8,3.6)],0.1)              # S3
W([(3.8,5.0),(9.4,5.0)],0.0)             # S4 living|kitchen open
W([(9.4,SE),(9.4,3.6)],0.0)              # S5 living|dining open
W([(9.4,3.6),(9.4,7.13)],0.1)            # S6
W([(9.4,7.13),(9.4,11.16)],0.2)          # S7+M1d hall|pocket, pocket|living
W([(9.4,3.6),(EE,3.6)],0.1)              # S8
W([(10.6,3.6),(10.6,9.66)],0.1)          # S9
W([(10.6,7.13),(EE,7.13)],0.1)           # S10
W([(9.4,9.66),(EE,9.66)],0.2)            # S11 S|M1 demising
L((1.9,1.8),'bedroom',2); L((1.9,5.4),'bedroom',2)
L((6.6,2.5),'living',2); L((6.6,6.1),'kitchen',2)
L((10.8,1.8),'dining',2); L((10.0,6.6),'corridor',2)
L((11.4,5.4),'bathroom',2); L((11.4,8.4),'storeroom',2)
D((9.4,8.4),1.0,'entrance')
D((9.4,4.3),0.9,'room')
D((10.6,5.2),0.8,'room')
D((10.6,8.4),0.8,'room')
D((3.8,1.8),0.8,'room')
D((3.8,4.3),0.8,'room')

# ---------------- UNIT 3 (M1) ----------------
W([(WE,9.74),(7.74,9.74)],0.2)           # M1a core A north
W([(4.8,9.66),(4.8,11.16)],0.12)         # M1b
W([(4.8,11.16),(9.4,11.16)],0.12)        # M1c
W([(4.8,11.16),(4.8,19.60)],0.1)         # M1e
W([(WE,13.2),(4.8,13.2)],0.1)            # M1f
W([(WE,16.6),(4.8,16.6)],0.1)            # M1g
W([(6.2,11.16),(6.2,19.60)],0.1)         # M1h
W([(6.2,15.0),(8.2,15.0)],0.1)           # M1i
W([(6.2,17.5),(8.2,17.5)],0.1)           # M1j
W([(8.2,11.16),(8.2,15.0)],0.0)          # M1k dining|living open
W([(8.2,15.0),(8.2,16.0)],0.1)           # M1l
W([(8.2,16.0),(EE,16.0)],0.0)            # M1m living|kitchen open
W([(8.2,16.0),(8.2,19.60)],0.1)          # M1n
W([(WE,19.60),(EE,19.60)],0.2)           # M1o M1|M2 demising
L((2.4,11.4),'bedroom',3); L((2.4,14.9),'bedroom',3); L((2.4,18.1),'bedroom',3)
L((10.6,13.0),'living',3); L((10.2,17.8),'kitchen',3)
L((7.2,13.0),'dining',3); L((5.5,15.4),'corridor',3)
L((7.2,16.2),'bathroom',3); L((7.2,18.6),'storeroom',3)
D((5.5,11.16),1.0,'entrance')
D((4.8,12.0),0.8,'room'); D((4.8,14.8),0.8,'room'); D((4.8,18.0),0.8,'room')
D((6.2,13.0),0.9,'room'); D((6.2,16.2),0.8,'room'); D((6.2,18.6),0.8,'room')

# ---------------- UNIT 4 (M2) ----------------
W([(WE,29.46),(7.79,29.46)],0.2)         # M2a core B south
W([(4.8,28.04),(4.8,29.54)],0.12)        # M2b
W([(4.8,28.04),(9.4,28.04)],0.12)        # M2c
W([(9.4,28.04),(9.4,32.05)],0.2)         # M2d pocket B east
W([(4.8,19.60),(4.8,28.04)],0.1)         # M2e
W([(WE,26.0),(4.8,26.0)],0.1)            # M2f
W([(WE,22.6),(4.8,22.6)],0.1)            # M2g
W([(6.2,19.60),(6.2,28.04)],0.1)         # M2h
W([(6.2,24.2),(8.2,24.2)],0.1)           # M2i
W([(6.2,21.7),(8.2,21.7)],0.1)           # M2j
W([(8.2,24.2),(8.2,28.04)],0.0)          # M2k open
W([(8.2,23.2),(8.2,24.2)],0.1)           # M2l
W([(8.2,23.2),(EE,23.2)],0.0)            # M2m open
W([(8.2,19.60),(8.2,23.2)],0.1)          # M2n
W([(9.4,29.54),(EE,29.54)],0.2)          # M2p M2|BC demising
L((2.4,27.8),'bedroom',4); L((2.4,24.3),'bedroom',4); L((2.4,21.1),'bedroom',4)
L((10.6,26.0),'living',4); L((10.2,21.4),'kitchen',4)
L((7.2,26.0),'dining',4); L((5.5,23.8),'corridor',4)
L((7.2,23.0),'bathroom',4); L((7.2,20.6),'storeroom',4)
D((5.5,28.04),1.0,'entrance')
D((4.8,27.0),0.8,'room'); D((4.8,24.3),0.8,'room'); D((4.8,21.0),0.8,'room')
D((6.2,26.0),0.9,'room'); D((6.2,23.0),0.8,'room'); D((6.2,20.6),0.8,'room')

# ---------------- UNIT 0 (BC) ----------------
W([(WE,32.13),(9.4,32.13)],0.2)          # BCa core B north
W([(9.4,32.05),(10.8,32.05)],0.1)        # BCb hall|living/dining
W([(10.8,29.54),(10.8,32.05)],0.1)       # BCc hall|bath2
W([(10.8,32.05),(EE,32.05)],0.1)         # BCm bath2|dining
W([(3.9,32.05),(3.9,39.05)],0.1)         # BCe
W([(WE,35.5),(3.9,35.5)],0.1)            # BCf
W([(3.9,36.6),(7.4,36.6)],0.0)           # living|kitchen open
W([(7.4,36.6),(9.4,36.6)],0.1)           # living|bath
W([(9.4,36.6),(EE,36.6)],0.1)            # living/dining|store
W([(7.4,36.6),(7.4,39.05)],0.1)          # BCh kitchen|bath
W([(9.4,36.6),(9.4,39.05)],0.1)          # BCi bath|store
W([(10.4,32.05),(10.4,36.6)],0.0)        # BCj living|dining open
W([(5.85,39.05),(EE,39.05)],0.2)         # BCk BC|landingC + BC|N
W([(WE,38.97),(5.85,38.97)],0.2)         # core C south
L((1.95,33.8),'bedroom',0); L((1.95,37.3),'bedroom',0)
L((7.0,34.3),'living',0); L((11.3,34.3),'dining',0)
L((5.6,37.8),'kitchen',0); L((8.4,37.8),'bathroom',0)
L((10.8,37.8),'storeroom',0); L((10.1,30.8),'corridor',0)
L((11.5,30.8),'bathroom',0)
D((9.4,30.8),1.0,'entrance')
D((9.9,32.05),0.9,'room'); D((10.8,30.8),0.8,'room')
D((3.9,33.5),0.8,'room'); D((3.9,36.0),0.8,'room')
D((8.4,36.6),0.8,'room'); D((11.3,36.6),0.8,'room')

# ---------------- UNIT 1 (N) ----------------
W([(WE,41.62),(7.5,41.62)],0.2)          # Na core C north
W([(7.5,41.54),(9.2,41.54)],0.0)         # Nb hall|dining open
W([(9.2,41.54),(EE,41.54)],0.1)          # Nc store|kitchen
W([(7.5,39.05),(7.5,41.54)],0.2)         # Nd landingC|hall
W([(9.2,39.05),(9.2,41.54)],0.1)         # Ne hall|store
W([(4.0,41.54),(4.0,NE)],0.1)            # Nf
W([(WE,44.0),(4.0,44.0)],0.1)            # Ng bath|bedroom
W([(4.0,44.0),(9.2,44.0)],0.0)           # Nh dining|living open
W([(9.2,44.0),(9.2,NE)],0.0)             # Ni living|kitchen open
W([(9.2,41.54),(9.2,44.0)],0.1)          # Nj dining|kitchen
L((2.0,45.9),'bedroom',1); L((6.6,45.9),'living',1)
L((10.7,45.0),'kitchen',1); L((6.0,42.8),'dining',1)
L((8.3,40.3),'corridor',1); L((2.0,42.8),'bathroom',1)
L((10.7,40.3),'storeroom',1)
D((7.5,40.3),1.0,'entrance')
D((9.2,40.3),0.8,'room'); D((4.0,42.8),0.8,'room'); D((4.0,45.5),0.8,'room')

# ---------------- CORE walls / fills ----------------
W([(5.775,7.13),(5.775,9.66)],0.19)      # stair A - lift A gap
W([(7.82,7.60),(7.82,9.18)],0.2)         # lift A east
W([(5.815,29.54),(5.815,32.05)],0.19)    # stair B - lift B gap
W([(7.87,30.01),(7.87,31.58)],0.2)       # lift B east
W([(5.93,39.05),(5.93,41.54)],0.2)       # stair C east
# stair / lift doors
D((5.25,9.74),0.8,'room')
D((7.82,8.4),0.9,'room')
D((5.25,29.46),0.8,'room')
D((7.87,30.8),0.9,'room')
D((5.93,40.3),1.0,'room')
# public landing labels
L((8.5,10.4),'corridor'); L((8.5,29.0),'corridor'); L((6.7,40.3),'corridor')

# ================= build world output =================
out = {"facade": FAC,
       "walls": [{"path":[to_world(p) for p in path], "thickness": t} for path,t in walls],
       "labels": [{"at": to_world(at), "type": typ, **({"unit":u} if u is not None else {})} for at,typ,u in labels],
       "doors": [{"at": to_world(at), "width": w, "kind": k} for at,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ================= simulation / checks =================
outline = Polygon(data['outline'])
inner = outline.buffer(-FAC, join_style=2)
cores = []
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        cores.append(Polygon(poly['exterior'], poly['holes']))
    else:
        cores.append(Polygon(poly))
core_u = unary_union(cores)

wall_polys = []
for path,t in walls:
    if t<=0: continue
    wp = LineString([to_world(p) for p in path]).buffer(t/2, cap_style=2, join_style=2)
    wall_polys.append(wp)
wall_u = unary_union(wall_polys)
free = inner.difference(wall_u).difference(core_u)
regions = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
regions = [r for r in regions if r.area>1e-6]

# zero-thickness walls split regions further via polygonize on noded arrangement
zero_lines = [LineString([to_world(p) for p in path]) for path,t in walls if t==0]
if zero_lines:
    all_lines = unary_union([r.boundary for r in regions] + zero_lines)
    faces = list(polygonize(all_lines))
    regions = [f for f in faces if f.area>1e-6 and free.covers(f.representative_point())]

def region_of(pt):
    p=Point(pt)
    for i,r in enumerate(regions):
        if r.covers(p): return i
    return None

print("num regions:", len(regions))
lab_region={}
unit_areas={}
room_report=[]
unlabeled=[]
for at,typ,u in labels:
    wp=to_world(at)
    ri=region_of(wp)
    if ri is None:
        print("LABEL NOT IN ANY REGION:", at, typ, u); continue
    if ri in lab_region:
        print("DUPLICATE LABEL REGION:", at, typ, u, "and", lab_region[ri])
    lab_region[ri]=(typ,u)
    a=regions[ri].area
    room_report.append((u,typ,round(a,2),at))
    if u is not None:
        unit_areas[u]=unit_areas.get(u,0)+a
for i,r in enumerate(regions):
    if i not in lab_region:
        unlabeled.append((round(r.area,3), tuple(round(c,2) for c in r.centroid.coords[0])))
print("UNLABELED regions:", unlabeled)
print("UNIT NET AREAS:")
tot=0
for u in sorted(unit_areas):
    tgt=[p['net_area'] for p in data['programme'] if p['unit_index']==u][0]
    print(f"  unit {u}: {unit_areas[u]:.2f}  target {tgt}  diff {unit_areas[u]-tgt:+.2f}")
    tot+=unit_areas[u]
print("  total net:", round(tot,2), "target 455")
print("ROOMS:")
for u,typ,a,at in sorted(room_report, key=lambda x:(x[0] if x[0] is not None else 99, x[1])):
    print(f"  u{u} {typ:10s} {a:6.2f}  at {at}")

# coverage
facade_band = outline.difference(inner)
covered = unary_union([wall_u, core_u, facade_band]+[regions[i] for i in lab_region])
cov = covered.intersection(outline).area/outline.area
covered2 = unary_union([wall_u, core_u]+[regions[i] for i in lab_region])
cov2 = covered2.intersection(outline).area/outline.area
print("COVERAGE (with facade): %.4f   (without facade): %.4f" % (cov, cov2))
print("facade band area: %.2f" % facade_band.area)

# door connectivity
def wall_dir_at(pt):
    p=Point(pt)
    best=None
    for path,t in walls:
        ls=LineString([to_world(q) for q in path])
        if ls.distance(p)<0.06:
            # direction
            coords=list(ls.coords)
            for a,b in zip(coords[:-1],coords[1:]):
                seg=LineString([a,b])
                if seg.distance(p)<0.06:
                    dx,dy=b[0]-a[0],b[1]-a[1]
                    n=math.hypot(dx,dy)
                    best=(-dy/n,dx/n,t)
                    break
        if best: break
    return best
print("DOOR CHECK:")
adj={}
for at,w,k in doors:
    wp=to_world(at)
    wd=wall_dir_at(wp)
    if wd is None:
        print("  DOOR NOT ON WALL:", at, k); continue
    nx,ny,t=wd
    off=t/2+0.06
    r1=region_of((wp[0]+nx*off, wp[1]+ny*off))
    r2=region_of((wp[0]-nx*off, wp[1]-ny*off))
    l1=lab_region.get(r1); l2=lab_region.get(r2)
    print(f"  {k:8s} at {at} -> {l1} | {l2}")
    if r1 is not None and r2 is not None:
        adj.setdefault(r1,set()).add(r2); adj.setdefault(r2,set()).add(r1)
# also zero-thickness openings connect regions
for zl in zero_lines:
    # sample along line, find regions on both sides
    for f in (0.2,0.5,0.8):
        p=zl.interpolate(f,normalized=True)
        dx,dy=zl.coords[1][0]-zl.coords[0][0], zl.coords[1][1]-zl.coords[0][1]
        n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        r1=region_of((p.x+nx*0.05,p.y+ny*0.05)); r2=region_of((p.x-nx*0.05,p.y-ny*0.05))
        if r1 is not None and r2 is not None:
            adj.setdefault(r1,set()).add(r2); adj.setdefault(r2,set()).add(r1)
# connectivity per unit
from collections import deque
print("UNIT CONNECTIVITY:")
for u in sorted(unit_areas):
    rms=[i for i,(t,uu) in lab_region.items() if uu==u]
    ent=[i for i in rms if any(lab_region.get(j,(None,None))[1] is None and j in adj.get(i,set()) for j in adj.get(i,set()))]
    # BFS from any room, check all reached
    if not rms: continue
    seen={rms[0]}; q=deque([rms[0]])
    while q:
        x=q.popleft()
        for y in adj.get(x,set()):
            if y in rms and y not in seen:
                seen.add(y); q.append(y)
    missing=[lab_region[i] for i in rms if i not in seen]
    print(f"  unit {u}: rooms {len(rms)} reached {len(seen)} missing {missing}")

# ================= render =================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
fig,ax=plt.subplots(figsize=(10,20))
ox,oy=outline.exterior.xy; ax.fill(ox,oy,color='#dddddd')
ix,iy=inner.exterior.xy; ax.fill(ix,iy,color='white')
for cp in cores:
    x,y=cp.exterior.xy; ax.fill(x,y,color='#555555')
cmap={0:'#f4a9a8',1:'#a8c8f4',2:'#b8e0b0',3:'#f4d9a8',4:'#d9b8e8',None:'#eeee99'}
for i,r in enumerate(regions):
    if i in lab_region:
        typ,u=lab_region[i]
        x,y=r.exterior.xy; ax.fill(x,y,color=cmap.get(u,'#ffffff'),alpha=0.7)
for wp in wall_polys:
    for g in (wp.geoms if isinstance(wp,MultiPolygon) else [wp]):
        x,y=g.exterior.xy; ax.fill(x,y,color='black')
for at,typ,u in labels:
    w=to_world(at); ax.plot(w[0],w[1],'k.',ms=2)
    ax.annotate(typ[:3]+(str(u) if u is not None else ''),w,fontsize=5,ha='center')
for at,wd,k in doors:
    w=to_world(at); ax.plot(w[0],w[1],('r^' if k=='entrance' else 'gs'),ms=4)
ax.set_aspect('equal'); ax.set_title('floor 6326')
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=110)
print("rendered plan.png")
