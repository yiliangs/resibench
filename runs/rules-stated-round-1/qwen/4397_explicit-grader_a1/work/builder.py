import json, math
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString
from shapely.ops import unary_union, substring
from shapely import affinity
from geom import O, C, DATA, rot, ANG

FAC = 0.3
inner = O.buffer(-FAC, join_style=2)
cores_u = unary_union(C)
core_list = C
def R(u0,v0,u1,v1): return box(u0,v0,u1,v1)

rooms = {}; open_pairs = set(); rid = 0; room_index = {}
def add(unit, typ, poly):
    global rid
    rooms.setdefault(unit, []).append([typ, poly, rid])
    room_index[(unit, len(rooms[unit])-1)] = rid; rid += 1
def op(a,b): open_pairs.add(frozenset([room_index[a],room_index[b]]))

# ===== UNIT 0 (4.5,101) =====
add(0,'bedroom', R(-0.42,11.47,4.32,14.18).union(R(-0.42,14.18,1.31,14.49)))  #0 bed1
add(0,'bedroom', R(-0.42,2.61,3.6,6.8))            #1 bed2
add(0,'bedroom', R(-0.42,6.92,3.6,11.47))          #2 bed3
add(0,'corridor',R(3.72,6.0,5.6,11.47))            #3 hall
add(0,'living',  R(3.72,2.61,10.8,5.88))           #4 living
add(0,'bathroom',R(5.72,6.0,7.6,8.38))             #5 bath1
add(0,'bathroom',R(7.72,6.0,10.8,8.38))            #6 bath2
add(0,'kitchen', R(5.72,8.5,10.8,11.47))           #7 kitchen
add(0,'storeroom',R(7.7,9.0,8.25,11.0))            #8 store S1
op((0,3),(0,4))
# ===== UNIT 3 (2.5,53) =====
add(3,'living',  R(10.8,2.61,16.36,7.3))           #0
add(3,'bedroom', R(12.42,7.42,16.36,11.47))        #1
add(3,'kitchen', R(10.8,7.42,12.3,11.47))          #2
add(3,'corridor',R(11.6,11.47,12.95,14.5))         #3 hall
add(3,'bathroom',R(13.07,11.47,16.36,14.5))        #4
op((3,0),(3,2))
# ===== UNIT 5 (2.5,53) =====
add(5,'living',  R(1.31,14.18,5.0,19.0))           #0
add(5,'bedroom', R(5.12,14.18,7.9,19.0))           #1
add(5,'kitchen', R(1.31,19.12,4.0,22.6))           #2
add(5,'corridor',R(4.12,19.12,5.6,22.6))           #3
add(5,'bathroom',R(5.72,19.12,7.9,22.6))           #4
op((5,0),(5,2))
# ===== UNIT 2 (3.5,65) =====
add(2,'living',  R(9.2,14.18,14.73,18.6).difference(R(12.5,14.18,14.73,16.5)))  #0 L
add(2,'bathroom',R(12.5,14.18,14.73,16.5))         #1
add(2,'corridor',R(9.2,18.72,10.4,30.8))           #2 hall
add(2,'bedroom', R(10.52,18.72,14.73,22.6))        #3 bed1
add(2,'kitchen', R(10.52,22.72,13.0,26.0))         #4
add(2,'bedroom', R(10.52,26.12,13.0,30.8))         #5 bed2
op((2,0),(2,2)); op((2,2),(2,4))
# ===== UNIT 1 (4.5,101) =====
add(1,'living',  R(0.2,22.6,4.0,26.2))             #0
add(1,'bedroom', R(0.2,26.32,4.0,29.6))            #1 bed2
add(1,'bedroom', R(0.2,29.72,4.0,33.0))            #2 bed3
add(1,'bedroom', R(0.2,33.12,4.0,36.32))           #3 bed4
add(1,'corridor',R(4.12,22.6,5.42,36.32))          #4 hall
add(1,'kitchen', R(5.54,22.6,7.9,26.2))            #5
add(1,'bathroom',R(5.54,26.32,7.9,30.0))           #6 bath1
add(1,'bathroom',R(5.54,30.12,7.9,33.0))           #7 bath2
add(1,'storeroom',R(5.54,33.12,7.9,36.32))         #8 store S3
add(1,'corridor',R(6.03,36.32,7.9,38.83))          #9 hall ext
op((1,0),(1,4)); op((1,4),(1,9))
# ===== UNIT 6 (4.5,93) =====
add(6,'living',  R(0.2,40.13,4.6,45.0))            #0
add(6,'kitchen', R(4.72,40.13,8.4,45.0))           #1
add(6,'bedroom', R(0.2,45.12,4.0,48.38))           #2 bed2
add(6,'bedroom', R(0.2,48.5,4.0,52.75))            #3 bed3
add(6,'bedroom', R(5.32,48.5,8.4,52.75))           #4 bed4
add(6,'corridor',R(4.12,45.12,5.2,52.75))          #5 hall
add(6,'bathroom',R(5.32,45.12,8.4,46.7))           #6 bath1
add(6,'bathroom',R(5.32,46.82,8.4,48.38))          #7 bath2
add(6,'storeroom',R(6.0,41.6,8.0,44.3))            #8 store S4
add(6,'storeroom',R(6.03,38.83,8.4,40.13))         #9 store2 ext
op((6,0),(6,1)); op((6,0),(6,5))
# ===== UNIT 4 (3.5,65) =====
add(4,'living',  R(8.4,48.0,13.0,52.75).difference(R(8.4,48.0,10.38,50.0)))  #0 L
add(4,'kitchen', R(8.4,48.0,10.38,50.0))           #1
add(4,'bedroom', R(10.5,43.5,13.0,47.88))          #2 bed1
add(4,'bedroom', R(10.5,38.83,13.0,43.38))         #3 bed2
add(4,'corridor',R(8.4,38.83,10.38,47.88).union(R(9.2,35.2,10.38,38.83)))  #4 hall
add(4,'bathroom',R(10.5,35.2,13.0,38.71))          #5
op((4,0),(4,1)); op((4,0),(4,4))

corr = R(7.9,14.18,9.2,38.83).union(R(9.2,30.8,13.0,35.2)).union(R(0.2,38.83,6.03,40.13))

allrooms = [(u,t,p,g) for u,lst in rooms.items() for t,p,g in lst]

def net_area(poly, gid):
    g = poly.intersection(inner).difference(cores_u); a = g.area
    b = poly.boundary
    for (u2,t2,p2,gid2) in allrooms:
        if gid2==gid: continue
        L = b.intersection(p2.boundary).length
        if L>1e-6:
            u = next(u for u,t,p,gg in allrooms if gg==gid)
            t = 0.0 if frozenset([gid,gid2]) in open_pairs else (0.2 if u2!=u else 0.12)
            a -= t/2*L
    for c in core_list:
        L = b.intersection(c.boundary).length
        if L>1e-6: a -= 0.1*L
    return a

targets={0:101,1:101,2:65,3:53,4:65,5:53,6:93}
unitnet={u:0 for u in rooms}
detail=[]
for u,t,p,g in allrooms:
    n=net_area(p,g); unitnet[u]+=n; detail.append((u,t,p.area,n))
print("UNIT NET")
for u in sorted(rooms):
    tt=targets[u]; n=unitnet[u]
    print(f"  u{u}: {n:6.2f} [{tt*.9:.1f},{tt*1.1:.1f}] {'OK' if tt*.9<=n<=tt*1.1 else 'FAIL'}")
print("ROOMS (unit type poly net)")
for u,t,pa,n in detail:
    flag=''
    if t in('bedroom','living') and n<10: flag=' <10!'
    if t=='kitchen' and n<3.2: flag=' <3.2!'
    if t=='bathroom' and n<1.2: flag=' <1.2!'
    print(f"  u{u} {t:9s} {pa:6.2f} {n:6.2f}{flag}")
print("corridor", corr.intersection(inner).difference(cores_u).area, "budget", .087*690.55)
claimed = unary_union([p for _,_,p,_ in allrooms]).union(corr).intersection(O)
unused = O.difference(claimed).difference(cores_u)
print("unused", unused.area)
for g in (unused.geoms if unused.geom_type=='MultiPolygon' else [unused]):
    if g.area>0.15: print("  ",round(g.area,2),[round(v,2) for v in g.bounds])
