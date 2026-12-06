import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
p0 = np.array([39.34, 0.0])
u = np.array([0.92265277, -0.38563177])
v = np.array([0.38563177, 0.92265277])
def to_xy(p):
    q = p0 + p[0]*u + p[1]*v
    return [round(float(q[0]),2), round(float(q[1]),2)]

FAC = 0.3
walls = []   # (path_st, thickness)
labels = []  # (at_st, type, unit)
doors = []   # (at_st, width, kind)

def W(path, th): walls.append((path, th))
def L(at, ty, un=None): labels.append((at, ty, un))
def D(at, w, k): doors.append((at, w, k))

# ---- demising / core walls ----
# unit0 | west core+hall
W([(-32.6,0.0),(-32.6,4.2),(-32.67,4.2),(-32.67,15.7)], 0.2)
# unit1 | west core+hall
W([(-29.46,0.0),(-29.46,15.7)], 0.2)
# unit1 | unit2
W([(-21.4,0.0),(-21.4,15.7)], 0.2)
# unit2 | east core+hall (jogs around south strip)
W([(-13.17,0.0),(-13.17,15.7)], 0.2)
# unit3 | east core+hall
W([(-9.97,0.0),(-9.97,15.7)], 0.2)
# south strip of east core -> unit2 storeroom; wall under stair
W([(-13.17,1.93),(-9.97,1.93)], 0.2)
# west hall south wall (over stair top)
W([(-32.67,9.93),(-29.46,9.93)], 0.2)
# east hall: stair top wall, elevator west wall, elevator top wall
W([(-13.17,7.86),(-11.82,7.86)], 0.2)
W([(-11.82,7.86),(-11.82,9.82)], 0.2)
W([(-11.82,9.82),(-9.97,9.82)], 0.2)

# ---- public halls ----
L((-31.05,12.8),'corridor')
L((-12.4,12.5),'corridor')
D((-31.0,9.93),1.2,'room')   # stair -> west hall
D((-12.5,7.86),1.2,'room')   # stair -> east hall
D((-10.9,9.82),1.0,'room')   # elevator -> east hall

# ================= UNIT 0  (3.5, 120)  s[-42.6,-32.77] =================
# south band
W([(-37.7,0.0),(-37.7,5.2)],0.12)          # loggia | living
W([(-42.6,5.2),(-32.67,5.2)],0.12)         # south band top (living/kitchen..)
# middle band t[5.2,10.8]
W([(-38.4,5.2),(-38.4,10.8)],0.12)         # kitchen/dining | hall+bath+store
W([(-35.6,5.2),(-35.6,10.8)],0.12)         # hall | bath/storage
# kitchen west column split kitchen/dining open at t=9.0
W([(-43.8,9.0),(-38.4,9.0)],0.0)
W([(-35.6,8.0),(-32.67,8.0)],0.12)         # bath | storage2  (east column lower)
W([(-35.6,9.6),(-32.67,9.6)],0.12)         # storage2 | hall entry extension
# north band
W([(-42.6,10.8),(-32.67,10.8)],0.12)
W([(-37.7,10.8),(-37.7,15.7)],0.12)
L((-40.5,2.4),'balcony',0)
L((-35.6,2.6),'living',0)
L((-40.5,7.0),'kitchen',0)
L((-40.5,9.9),'dining',0)
L((-37.0,7.5),'corridor',0)
L((-34.2,6.6),'bathroom',0)
L((-34.2,8.8),'storeroom',0)
L((-34.2,10.2),'corridor',0)
L((-40.2,13.2),'bedroom',0)
L((-35.2,13.2),'bedroom',0)
D((-32.67,10.2),1.0,'entrance')
D((-37.0,5.2),0.9,'room')     # living -> hall
D((-38.4,7.0),0.9,'room')     # kitchen -> hall
D((-35.6,6.6),0.8,'room')     # bath -> hall
D((-35.6,8.8),0.8,'room')     # storage -> hall
D((-37.9,10.8),0.9,'room')    # bed1 -> hall
D((-34.5,10.8),0.9,'room')    # bed2 -> hall entry ext
D((-35.6,10.2),0.9,'room')    # hall mid -> hall entry ext
D((-37.7,2.4),0.9,'room')     # living -> loggia

# ================= UNIT 1  (3.5, 113)  s[-29.36,-21.5] =================
W([(-29.46,5.6),(-21.4,5.6)],0.12)         # south band top
W([(-27.0,0.0),(-27.0,5.6)],0.0)           # kitchen | living open
W([(-26.9,5.6),(-26.9,10.9)],0.12)         # hall | bath/storage
W([(-24.3,5.6),(-24.3,10.9)],0.12)         # bath/storage | dining
W([(-26.9,8.3),(-24.3,8.3)],0.12)          # bath | storage
W([(-24.3,5.6),(-21.4,5.6)],0.0)           # living | dining open
W([(-29.46,10.9),(-21.4,10.9)],0.12)       # north band
W([(-25.4,10.9),(-25.4,15.7)],0.12)
L((-28.2,2.8),'kitchen',1)
L((-24.2,2.8),'living',1)
L((-28.1,8.2),'corridor',1)
L((-25.6,6.9),'bathroom',1)
L((-25.6,9.6),'storeroom',1)
L((-22.9,8.2),'dining',1)
L((-27.4,13.3),'bedroom',1)
L((-23.4,13.3),'bedroom',1)
D((-29.46,10.2),1.0,'entrance')
D((-28.2,5.6),0.9,'room')     # kitchen -> hall
D((-26.9,6.9),0.8,'room')     # bath -> hall
D((-26.9,9.6),0.8,'room')     # storage -> hall
D((-28.0,10.9),0.9,'room')    # bed1 -> hall
D((-23.0,10.9),0.9,'room')    # bed2 -> dining

# ================= UNIT 2  (4.5, 109)  s[-21.3,-13.27] + south strip =================
W([(-21.4,5.6),(-13.17,5.6)],0.12)         # south band top
W([(-18.3,0.0),(-18.3,5.6)],0.12)          # bed3 | living
W([(-15.8,0.0),(-15.8,3.6)],0.12)          # loggia | living
W([(-15.8,3.6),(-13.17,3.6)],0.12)         # loggia top
W([(-21.4,5.6),(-18.3,5.6)],0.12)          # bed3 | kitchen
W([(-18.3,5.6),(-15.6,5.6)],0.12)          # living | bath
W([(-15.6,5.6),(-13.17,5.6)],0.0)          # living | dining open
W([(-18.3,5.6),(-18.3,9.7)],0.12)          # kitchen | bath/storage
W([(-15.6,5.6),(-15.6,9.7)],0.12)          # bath/storage | dining
W([(-18.3,7.4),(-15.6,7.4)],0.12)          # storage | bath
W([(-21.4,9.7),(-13.17,9.7)],0.12)         # hall spine
W([(-21.4,10.9),(-13.17,10.9)],0.12)       # north band
W([(-17.3,10.9),(-17.3,15.7)],0.12)
L((-19.8,2.8),'bedroom',2)
L((-17.0,2.0),'living',2)
L((-14.5,1.5),'balcony',2)
L((-19.8,7.5),'kitchen',2)
L((-17.0,8.6),'bathroom',2)
L((-17.0,6.5),'storeroom',2)
L((-14.4,7.5),'dining',2)
L((-17.3,10.3),'corridor',2)
L((-19.3,13.3),'bedroom',2)
L((-15.3,13.3),'bedroom',2)
L((-11.6,0.9),'storeroom',2)
D((-13.17,10.3),1.0,'entrance')
D((-18.3,3.5),0.9,'room')     # bed3 -> living
D((-19.8,9.7),0.9,'room')     # kitchen -> hall
D((-17.0,9.7),0.8,'room')     # bath -> hall
D((-15.6,6.5),0.8,'room')     # storage -> dining
D((-14.4,9.7),0.9,'room')     # dining -> hall
D((-19.3,10.9),0.9,'room')    # bed1 -> hall
D((-15.3,10.9),0.9,'room')    # bed2 -> hall
D((-15.8,1.5),0.9,'room')     # living -> loggia

# ================= UNIT 3  (4.5, 112)  s[-9.87,0] =================
W([(-9.97,5.4),(0.0,5.4)],0.12)           # south band top
W([(-6.0,0.0),(-6.0,5.4)],0.12)            # bed3 | living
W([(-2.4,5.4),(-2.4,10.6)],0.12)           # kitchen | east loggia
W([(-3.5,10.6),(-3.5,15.7)],0.12)          # bed2 | north loggia
W([(-3.5,10.6),(0.0,10.6)],0.12)           # north loggia bottom
W([(-9.97,9.4),(-2.4,9.4)],0.12)           # hall spine bottom
W([(-9.97,10.6),(-3.5,10.6)],0.12)         # north band bottom
W([(-6.6,10.6),(-6.6,15.7)],0.12)          # bed1 | bed2
W([(-7.2,5.4),(-7.2,9.4)],0.12)            # dining | bath/storage
W([(-4.6,5.4),(-4.6,9.4)],0.12)            # bath/storage | kitchen
W([(-7.2,6.9),(-4.6,6.9)],0.12)            # storage | bath
W([(-4.6,5.4),(-2.4,5.4)],0.0)             # living | kitchen open
L((-8.0,2.7),'bedroom',3)
L((-3.0,2.7),'living',3)
L((-8.5,7.4),'dining',3)
L((-5.9,8.2),'bathroom',3)
L((-5.9,6.1),'storeroom',3)
L((-3.5,7.4),'kitchen',3)
L((-5.8,10.0),'corridor',3)
L((-8.2,13.1),'bedroom',3)
L((-5.0,13.1),'bedroom',3)
L((-1.7,13.1),'balcony',3)
L((-1.2,8.0),'balcony',3)
D((-9.97,10.0),1.0,'entrance')
D((-6.0,3.0),0.9,'room')     # bed3 -> living
D((-8.5,9.4),0.9,'room')     # dining -> hall
D((-5.9,9.4),0.8,'room')     # bath -> hall
D((-7.2,6.1),0.8,'room')     # storage -> dining
D((-3.2,9.4),0.9,'room')     # kitchen -> hall
D((-8.2,10.6),0.9,'room')    # bed1 -> hall
D((-5.0,10.6),0.9,'room')    # bed2 -> hall
D((-2.4,8.0),0.9,'room')     # kitchen -> east loggia
D((-2.9,10.6),0.9,'room')    # hall -> north loggia
D((-13.17,0.9),0.8,'room')   # unit2 storeroom strip -> loggia

# ---------------- build output ----------------
out = {'facade': FAC,
       'walls': [{'path':[to_xy(p) for p in path], 'thickness': th} for path,th in walls],
       'labels': [{'at': to_xy(at), 'type': ty, **({'unit':un} if un is not None else {})} for at,ty,un in labels],
       'doors': [{'at': to_xy(at), 'width': w, 'kind': k} for at,w,k in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)

# ---------------- checker (simulate converter) ----------------
facade_band = outline.difference(outline.buffer(-FAC, join_style=2))
wpolys = []
zlines = []
for path,th in walls:
    ls = LineString([p0+p[0]*u+p[1]*v for p in path])
    if th<=0:
        zlines.append(ls); continue
    wpolys.append(ls.buffer(th/2, cap_style=2, join_style=2))
wunion = unary_union(wpolys)
core_polys = [Polygon(c['polygon']) for c in data['cores']]
cunion = unary_union(core_polys)
lines = unary_union([outline.boundary, facade_band.boundary, wunion.boundary, cunion.boundary] + zlines)
rooms = []
for r in polygonize(lines):
    rp = r.representative_point()
    if not outline.contains(rp): continue
    if facade_band.contains(rp) or wunion.contains(rp) or cunion.contains(rp): continue
    rooms.append(r)
print('num rooms', len(rooms))
net = {i:0.0 for i in range(4)}
assigned = []
unused = []
for r in rooms:
    lab = None
    for at,ty,un in labels:
        pt = Point(p0+at[0]*u+at[1]*v)
        if r.contains(pt):
            lab = (ty,un); break
    if lab is None:
        unused.append(r.area)
        c = r.centroid
        d = np.array([c.x,c.y])-p0
        print('UNUSED', round(r.area,2), 'at st', round(float(d@u),2), round(float(d@v),2))
    else:
        assigned.append((lab[0],lab[1],round(r.area,2)))
        if lab[1] is not None and lab[0]!='balcony':
            net[lab[1]] += r.area
for i,tgt in zip(range(4),[120,113,109,112]):
    print(f'unit {i}: net {net[i]:.1f} target {tgt} diff {100*(net[i]-tgt)/tgt:+.1f}%')
print('unused total', round(sum(unused),2), 'pieces', len(unused), 'max', round(max(unused),2) if unused else 0)
covered = outline.area - sum(unused)
print('coverage %', round(100*covered/outline.area,2))
print('public areas', [(t,round(a,1)) for t,u_,a in assigned if u_ is None])
for a in sorted(assigned, key=lambda z:(str(z[1]),z[0])): print(a)
print('unused pieces:', [round(x,2) for x in unused])

# ---- connectivity check ----
def room_at(pt):
    for i,r in enumerate(rooms):
        if r.contains(pt): return i
    return None
edges = set()
def link(p1,p2):
    a,b = room_at(p1), room_at(p2)
    if a is not None and b is not None and a!=b: edges.add((min(a,b),max(a,b)))
for at,w,k in doors:
    p = p0+at[0]*u+at[1]*v
    # find wall direction
    best=None
    for path,th in walls:
        ls = LineString([p0+q[0]*u+q[1]*v for q in path])
        if ls.distance(Point(p))<0.02:
            # local direction
            proj = ls.project(Point(p))
            d1 = ls.interpolate(max(0,proj-0.3)); d2 = ls.interpolate(min(ls.length,proj+0.3))
            dx,dy = d2.x-d1.x, d2.y-d1.y
            n = np.array([-dy,dx]); n=n/np.linalg.norm(n)
            link(Point(p+n*0.3), Point(p-n*0.3))
            best=ls
            break
    if best is None: print('DOOR NOT ON WALL', at, k)
for path,th in walls:
    if th>0: continue
    ls = LineString([p0+q[0]*u+q[1]*v for q in path])
    d1 = np.array(ls.coords[0]); d2 = np.array(ls.coords[-1])
    dv = d2-d1; dv=dv/np.linalg.norm(dv); n=np.array([-dv[1],dv[0]])
    for f in np.arange(0.3, ls.length, 0.5):
        q = ls.interpolate(f)
        link(Point(np.array(q.coords[0])+n*0.08), Point(np.array(q.coords[0])-n*0.08))
import collections
adj = collections.defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
lab_of = {}
for i,r in enumerate(rooms):
    for at,ty,un in labels:
        if r.contains(Point(p0+at[0]*u+at[1]*v)): lab_of[i]=(ty,un); break
for un in range(4):
    ids = [i for i,l in lab_of.items() if l[1]==un]
    # entrance room
    ent = [at for at,w,k in doors if k=='entrance']
    start=None
    for at,w,k in doors:
        if k!='entrance': continue
        p=p0+at[0]*u+at[1]*v
        for i in ids:
            if rooms[i].distance(Point(p))<0.35: start=i; break
        if start is not None: break
    seen={start}; stack=[start]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    missing=[lab_of[i] for i in ids if i not in seen]
    print(f'unit {un} rooms {len(ids)} reachable {len([i for i in ids if i in seen])} missing {missing}')
