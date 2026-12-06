import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

T = 0.06
def Y(c, x): return round(c + T*x, 2)
def rect(x0, x1, c0, c1):
    return [(x0, Y(c0,x0)), (x1, Y(c0,x1)), (x1, Y(c1,x1)), (x0, Y(c1,x0))]

outline = [[1.03,0.02],[0.73,0.0],[0.53,3.36],[0.0,12.06],[0.1,12.07],[0.29,12.08],[0.3,12.08],[1.63,12.16],[1.62,12.45],[1.6,12.71],[1.41,15.92],[1.41,15.94],[1.39,16.29],[1.51,16.29],[1.48,16.84],[1.29,20.01],[1.16,20.0],[1.14,20.38],[1.95,20.43],[2.16,20.44],[3.06,20.5],[2.95,22.25],[2.84,24.11],[2.84,24.12],[2.74,24.11],[2.74,24.19],[2.25,32.35],[2.33,32.35],[2.32,32.45],[2.39,32.45],[2.37,32.77],[2.26,35.09],[2.26,35.17],[2.18,36.63],[2.13,37.74],[1.98,37.73],[1.97,37.92],[2.04,37.92],[1.85,41.01],[1.8,41.87],[1.75,42.7],[1.81,42.71],[1.81,42.77],[1.87,42.77],[1.78,44.37],[1.66,46.31],[1.53,46.3],[1.51,46.68],[5.17,46.91],[5.31,46.92],[5.84,46.95],[5.81,47.36],[5.78,47.98],[5.92,47.99],[5.92,47.97],[8.28,48.11],[8.32,48.12],[8.33,47.91],[8.33,47.86],[8.63,47.88],[9.03,47.9],[9.06,47.91],[14.36,48.23],[14.38,47.93],[14.4,47.93],[14.55,45.47],[14.37,45.46],[14.67,40.52],[14.8,38.39],[14.96,35.72],[15.85,20.92],[15.76,20.91],[15.76,20.88],[15.34,20.86],[14.97,20.84],[14.75,20.82],[15.23,12.89],[16.91,12.99],[16.93,12.64],[17.59,0.91],[17.23,0.89],[17.22,1.09],[9.29,0.61],[8.9,0.59],[5.94,0.41],[1.03,0.11]]
cores_raw = [
 ("shaft",[[8.15,47.95],[8.17,47.57],[8.16,47.57],[8.19,47.09],[6.73,47.0],[6.68,47.86]]),
 ("shaft",[[8.9,7.11],[8.73,7.09],[8.6,9.25],[8.77,9.26]]),
 ("shaft",[[8.92,29.36],[7.74,29.29],[7.72,29.49],[8.91,29.56]]),
 ("shaft",[[7.85,31.37],[7.63,31.35],[7.62,31.49],[7.84,31.51]]),
 ("shaft",[[8.78,40.48],[7.11,40.38],[7.1,40.52],[8.77,40.62]]),
 ("staircase",[[14.66,37.48],[14.81,34.99],[9.23,34.65],[9.16,35.85],[9.19,35.86],[9.18,36.03],[9.15,36.03],[9.09,37.14]]),
 ("staircase",[[5.0,9.23],[4.83,11.95],[12.18,12.38],[12.34,9.67]]),
 ("shaft",[[8.94,20.36],[8.94,20.47],[10.13,20.54],[10.13,20.43]]),
 ("shaft",[[9.01,29.57],[9.33,29.59],[9.34,29.38],[9.02,29.36]]),
 ("shaft",[[6.58,46.99],[5.98,46.96],[5.93,47.81],[6.53,47.85]]),
 ("shaft",[[9.22,31.6],[9.23,31.46],[7.91,31.37],[7.9,31.51]]),
]
FAC = 0.3
OP = Polygon(outline)
cores = [Polygon(p) for _, p in cores_raw]
core_union = unary_union(cores)
facade_band = OP.difference(OP.buffer(-FAC))
interior = OP.buffer(-FAC).difference(core_union)
print("plate", OP.area, "interior", interior.area, "cores", core_union.area, "facade", facade_band.area)

# ---------------- spaces ----------------
# each: (key, unit(None=public corridor), type, polygon)
S = []
def add(key, unit, typ, poly): S.append((key, unit, typ, poly))

# public corridor
cs1 = [(4.9,Y(7.73,4.9)),(8.35,Y(7.73,8.35)),(8.35,Y(6.34,8.35)),(9.15,Y(6.34,9.15)),(9.15,Y(7.73,9.15)),(17.45,Y(7.73,17.45)),(17.45,Y(8.93,17.45)),(12.34,Y(8.93,12.34)),(5.0,Y(8.93,5.0)),(4.9,Y(8.93,4.9))]
add("CS1", None, "corridor", cs1)
add("CS2", None, "corridor", rect(0.55,12.34,11.66,13.0))
add("HALL", None, "corridor", rect(12.34,16.95,8.93,13.0))
spine = [(7.85,Y(23.0,7.85)),(9.05,Y(23.0,9.05)),(9.05,34.5),(9.23,34.65),(9.09,37.14),(7.85,Y(36.6,7.85)),(7.85,Y(31.8,7.85)),(6.4,Y(31.8,6.4)),(6.4,Y(29.0,6.4)),(7.85,Y(29.0,7.85))]
add("SPINE", None, "corridor", spine)

# unit 2 (south-west, 4.5)
add("u0_living",2,"living",rect(5.0,12.4,0.2,4.3))
add("u0_kitchen",2,"kitchen",rect(9.0,12.4,4.3,7.73))
add("u0_hall",2,"corridor",rect(3.9,5.7,3.9,7.73))
add("u0_bed1",2,"bedroom",rect(0.2,5.0,0.2,3.9))
add("u0_bed2",2,"bedroom",rect(0.2,3.9,3.9,7.73))
add("u0_bath",2,"bathroom",rect(5.7,9.0,4.3,6.1))
add("u0_store",2,"storeroom",rect(5.7,9.0,6.1,7.73))
add("u0_bed3",2,"bedroom",rect(0.2,3.3,7.73,11.66))
add("u0_hallext",2,"corridor",rect(3.3,4.9,7.73,9.6))
add("u0_store2",2,"storeroom",rect(3.3,4.9,9.6,11.66))
# unit 4
add("u4_living",4,"living",rect(12.4,17.35,0.2,4.6))
add("u4_kitchen",4,"kitchen",rect(14.5,17.35,4.6,7.73))
add("u4_bath",4,"bathroom",rect(12.4,14.5,4.6,6.5))
add("u4_hall",4,"corridor",rect(12.4,14.5,6.5,7.73))
# unit 0 (mid-west, 4.5)
add("u2_hall",0,"corridor",rect(4.6,7.1,13.0,14.6))
add("u2_kitchen",0,"kitchen",rect(4.6,7.1,14.6,17.6))
add("u2_bath",0,"bathroom",rect(4.6,7.1,17.6,19.8))
add("u2_store",0,"storeroom",rect(4.6,7.1,19.8,21.8))
add("u2_bed1",0,"bedroom",rect(7.1,9.7,13.0,16.9))
add("u2_bed2",0,"bedroom",rect(9.7,12.34,13.0,16.9))
add("u2_living",0,"living",[(7.1,Y(16.9,7.1)),(12.34,Y(16.9,12.34)),(12.34,Y(23.0,12.34)),(7.85,Y(23.0,7.85)),(7.85,Y(21.8,7.85)),(7.1,Y(21.8,7.1))])
add("u2_store3",0,"storeroom",rect(12.34,13.14,13.0,23.0))
add("u2_bed3",0,"bedroom",rect(0.2,4.6,13.0,17.6))
add("u2_store2",0,"storeroom",rect(0.2,4.6,17.6,21.8))
# unit 1
add("u1_bed1",1,"bedroom",rect(13.14,15.6,13.0,21.8))
add("u1_east",1,"corridor",rect(13.14,15.6,21.8,23.0))
add("u1_bed2",1,"bedroom",rect(9.05,12.3,23.0,26.8))
add("u1_bath",1,"bathroom",rect(12.3,14.2,23.0,25.6))
add("u1_hall2",1,"corridor",rect(14.2,15.6,23.0,25.6))
add("u1_kitchen",1,"kitchen",rect(12.3,15.6,25.6,28.0))
add("u1_hall",1,"corridor",rect(9.05,10.6,26.8,31.0))
add("u1_hallext",1,"corridor",rect(10.6,12.3,26.8,28.0))
add("u1_living",1,"living",[(9.05,Y(31.0,9.05)),(10.6,Y(31.0,10.6)),(10.6,Y(28.0,10.6)),(15.6,Y(28.0,15.6)),(15.2,Y(34.1,15.2)),(9.05,Y(34.1,9.05))])
# unit 3
add("u3_living",3,"living",[(1.5,Y(27.5,1.5)),(7.85,Y(27.5,7.85)),(7.85,Y(29.0,7.85)),(6.4,Y(29.0,6.4)),(6.4,Y(31.8,6.4)),(7.85,Y(31.8,7.85)),(7.85,Y(33.8,7.85)),(1.5,Y(33.8,1.5))])
add("u3_bed",3,"bedroom",rect(1.5,4.6,21.8,27.5))
add("u3_kitchen",3,"kitchen",rect(4.6,7.85,24.8,27.5))
add("u3_bath",3,"bathroom",rect(4.6,7.85,21.8,23.8))
add("u3_hall",3,"corridor",rect(4.6,7.85,23.8,24.8))
# unit 6
add("u6_bed2",6,"bedroom",rect(1.5,5.5,33.8,36.6))
add("u6_bath",6,"bathroom",rect(5.5,7.85,33.8,35.2))
add("u6_halls",6,"corridor",rect(5.5,7.85,35.2,36.6))
add("u6_bed1",6,"bedroom",rect(1.5,4.8,36.6,40.5))
add("u6_halln",6,"corridor",rect(4.8,6.0,36.6,40.5))
add("u6_kitchen",6,"kitchen",rect(6.0,7.6,36.6,40.5))
add("u6_living",6,"living",rect(1.5,7.6,40.5,47.9))
add("u6_store",6,"storeroom",rect(1.5,3.5,40.5,42.5))
# unit 5
add("u5_hall",5,"corridor",rect(7.6,9.6,36.6,38.4))
add("u5_bath",5,"bathroom",rect(9.6,11.4,36.6,38.4))
add("u5_bed2",5,"bedroom",rect(11.4,14.7,36.6,40.0))
add("u5_bed1",5,"bedroom",[(7.6,Y(38.4,7.6)),(11.4,Y(38.4,11.4)),(11.4,Y(40.0,11.4)),(10.9,Y(40.0,10.9)),(10.9,Y(42.0,10.9)),(7.6,Y(42.0,7.6))])
add("u5_kitchen",5,"kitchen",rect(10.9,14.7,40.0,42.0))
add("u5_living",5,"living",rect(7.6,14.7,42.0,47.9))
add("u5_store",5,"storeroom",rect(7.6,9.2,42.0,44.0))

# open-plan pairs (0 thickness)
OPEN = {frozenset(p) for p in [
 ("u0_living","u0_kitchen"),("u0_hall","u0_hallext"),
 ("u4_living","u4_kitchen"),
 ("u2_kitchen","u2_living"),
 ("u1_hall","u1_hallext"),("u1_kitchen","u1_living"),("u1_hallext","u1_living"),
 ("u6_kitchen","u6_living"),("u6_halls","u6_halln"),
 ("u5_kitchen","u5_living"),
 ("CS2","HALL"),
]}

inner = OP.buffer(-FAC)
polys = {k: Polygon(p).intersection(inner) for k,_,_,p in S}
unit_of = {k:u for k,u,_,_ in S}
type_of = {k:t for k,_,t,_ in S}

# coverage of interior by spaces
su = unary_union(list(polys.values()))
gap = interior.difference(su)
over = su.difference(interior)
print("interior not covered by spaces:", gap.area)
print("spaces outside interior:", over.area)
if gap.area > 0.5:
    for g in (gap.geoms if hasattr(gap,'geoms') else [gap]):
        if g.area > 0.3: print("  GAP", round(g.area,2), [list(map(lambda v: round(v,2), c)) for c in g.exterior.coords][:8])

# ---------------- derive walls ----------------
# collect boundary segments
segs = {}
for k,p in polys.items():
    cs = list(p.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        key = tuple(sorted([tuple(a),tuple(b)]))
        segs.setdefault(key, []).append(k)

walls = []
wall_index = []  # (a,b,thickness,keys)
for key, ks in segs.items():
    a,b = key
    if len(ks) == 1:
        k = ks[0]
        # edge against facade or core or nothing
        mid = ((a[0]+b[0])/2,(a[1]+b[1])/2)
        # outward normal sample
        dx,dy = b[0]-a[0], b[1]-a[1]
        L = math.hypot(dx,dy)
        if L < 1e-9: continue
        nx,ny = -dy/L, dx/L
        p1 = Point(mid[0]+nx*0.05, mid[1]+ny*0.05)
        p2 = Point(mid[0]-nx*0.05, mid[1]-ny*0.05)
        outside = None
        for pp in (p1,p2):
            if not polys[k].contains(pp):
                outside = pp; break
        if outside is None: continue
        if core_union.contains(outside):
            th = 0.12
        elif facade_band.contains(outside) or not OP.contains(outside):
            continue  # facade handles
        else:
            th = 0.12
        walls.append({"path":[list(a),list(b)],"thickness":th})
        wall_index.append((a,b,th,ks))
    else:
        k1,k2 = ks[0],ks[1]
        pair = frozenset([k1,k2])
        if pair in OPEN:
            th = 0.0
        elif unit_of[k1] is None and unit_of[k2] is None:
            th = 0.0
        elif unit_of[k1] == unit_of[k2]:
            th = 0.08
        elif unit_of[k1] is None or unit_of[k2] is None:
            th = 0.12
        else:
            th = 0.18
        if th > 0:
            walls.append({"path":[list(a),list(b)],"thickness":th})
        wall_index.append((a,b,th,ks))

# core rings: offset outward so inner face flush
for cp in cores:
    ring = cp.buffer(0.07, join_style=2)
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in ring.exterior.coords], "thickness":0.14})

# ---------------- compute net areas ----------------
# build wall band union
bands = [LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2) for w in walls if w["thickness"]>0]
wall_union = unary_union(bands)
# effective space = space polygon minus wall bands minus facade minus cores
net = {}
for k,u,t,p in S:
    eff = polys[k].difference(wall_union).difference(facade_band).difference(core_union)
    net.setdefault(u, 0.0)
    net[u] += eff.area
targets = {0:92,1:76,2:101,3:54,4:37,5:65,6:65}
print("\nnet areas:")
for u in sorted(targets):
    print(f"  unit {u}: {net.get(u,0):.1f}  target {targets[u]}  diff {net.get(u,0)-targets[u]:+.1f}")
print("  public corridor:", round(net.get(None,0),1))
print("\nper-room:")
for k,u,t,p in S:
    eff = polys[k].difference(wall_union).difference(facade_band).difference(core_union)
    print(f"  {k:14s} {eff.area:6.2f}")

# coverage check: rooms+corridors+cores+doors+walls >= 95%
covered = unary_union([polys[k] for k in polys]).union(core_union).union(wall_union).union(facade_band)
cov = covered.intersection(OP).area / OP.area
print("coverage:", round(cov*100,2), "%")

json.dump({"walls":walls}, open("/home/agent/work/walls_dbg.json","w"))

# ---------------- labels ----------------
labels = []
for k,u,t,p in S:
    eff = polys[k].difference(wall_union).difference(facade_band).difference(core_union)
    if eff.is_empty or eff.area < 0.3:
        print("WARN tiny space", k, eff.area); continue
    rp = eff.representative_point()
    lab = {"at":[round(rp.x,2), round(rp.y,2)], "type":t}
    if u is not None: lab["unit"] = u
    labels.append(lab)

# ---------------- doors ----------------
def D(x,c,w,kind): return {"at":[round(x,2), Y(c,x)], "width":w, "kind":kind}
def DV(x,y,w,kind): return {"at":[round(x,2),round(y,2)], "width":w, "kind":kind}
doors = [
 # entrances
 D(5.3,7.73,1.0,"entrance"),    # unit2 south hall <- CS1
 D(13.2,7.73,1.0,"entrance"),   # unit4 hall <- CS1
 D(5.8,13.0,1.0,"entrance"),    # unit0 mid hall <- CS2
 DV(9.05,Y(28.8,9.05),1.0,"entrance"), # unit1 hall <- spine
 DV(7.85,Y(24.3,7.85),0.9,"entrance"), # unit3 hall <- spine
 DV(7.85,Y(35.9,7.85),0.9,"entrance"), # unit6 halls <- spine
 D(8.3,36.6,1.0,"entrance"),    # unit5 hall <- spine
 # staircase doors
 D(8.0,11.66,1.0,"room"),       # stair A north <- CS2
 D(8.0,8.93,1.0,"room"),        # stair A south <- CS1
 DV(9.15,36.0,1.0,"room"),      # stair B west <- spine
 # unit2 south rooms
 D(5.35,3.9,0.9,"room"), D(3.9,5.5,0.8,"room"), D(5.7,5.2,0.8,"room"),
 D(5.7,6.9,0.8,"room"), D(3.3,8.6,0.8,"room"), D(4.1,9.6,0.8,"room"),
 D(10.5,4.3,1.2,"room"), D(5.0,2.0,0.8,"room"),
 # unit4
 D(13.2,6.5,0.8,"room"), D(14.5,7.1,0.8,"room"), D(15.8,4.6,1.2,"room"),
 # unit0 mid
 D(5.8,14.6,0.9,"room"), D(4.6,13.8,0.8,"room"), D(7.1,13.8,0.8,"room"),
 D(5.8,17.6,0.8,"room"), D(7.1,17.2,1.0,"room"), D(11.0,16.9,0.8,"room"),
 D(12.34,20.0,0.8,"room"), D(7.1,20.8,0.8,"room"),
 # unit1
 D(14.5,21.8,0.8,"room"), D(14.9,23.0,0.9,"room"), D(14.2,24.3,0.8,"room"),
 D(14.9,25.6,0.9,"room"), D(14.0,28.0,1.2,"room"), D(9.8,26.8,0.8,"room"),
 D(10.6,29.5,0.9,"room"),
 # unit3
 D(6.2,23.8,0.8,"room"), D(6.2,24.8,0.9,"room"), D(4.6,24.3,0.8,"room"),
 D(6.2,27.5,1.0,"room"), D(3.0,27.5,0.8,"room"),
 # unit6
 D(6.7,35.2,0.8,"room"), D(6.0,38.5,0.8,"room"), D(6.8,36.6,0.9,"room"),
 D(5.5,35.9,0.8,"room"), D(4.8,38.5,0.8,"room"), D(6.8,40.5,1.2,"room"),
 D(2.5,40.5,0.8,"room"),
 # unit5
 D(9.6,37.5,0.8,"room"), D(8.6,38.4,0.8,"room"), D(10.9,41.0,0.8,"room"),
 D(12.8,40.0,0.8,"room"), D(12.8,42.0,1.2,"room"), D(8.4,42.0,0.8,"room"),
]

# verify doors lie on a wall
wl = [(LineString(w["path"]), w["thickness"]) for w in walls if w["thickness"]>0]
bad=0
for d in doors:
    pt = Point(d["at"])
    ok = any(ls.distance(pt) <= th/2+0.02 for ls,th in wl)
    if not ok:
        bad+=1; print("DOOR NOT ON WALL:", d)
print("doors off-wall:", bad)

# verify labels clear of walls
for lab in labels:
    pt=Point(lab["at"])
    if any(ls.distance(pt) <= th/2 for ls,th in wl):
        print("LABEL IN WALL:", lab)

# room convention check
from collections import defaultdict
cnt=defaultdict(lambda:[0,0,0])
for k,u,t,p in S:
    if u is None: continue
    if t=="bedroom": cnt[u][0]+=1
    if t=="living": cnt[u][1]+=1
    if t=="kitchen": cnt[u][2]+=1
prog={0:4.5,1:3.5,2:4.5,3:2.5,4:1.5,5:3.5,6:3.5}
for u in sorted(prog):
    b,l,k=cnt[u]; r=b+l+0.5*k
    print(f"unit {u}: rooms={r} expected {prog[u]} {'OK' if abs(r-prog[u])<1e-6 else 'MISMATCH'}")

out={"facade":FAC,"walls":[{"path":[[round(x,2),round(y,2)] for x,y in w["path"]],"thickness":w["thickness"]} for w in walls],
     "labels":labels,"doors":doors}
json.dump(out, open("/home/agent/work/layout.json","w"))
print("wrote layout.json: walls",len(walls),"labels",len(labels),"doors",len(doors))
