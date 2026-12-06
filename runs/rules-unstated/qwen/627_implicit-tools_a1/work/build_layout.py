import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import split, unary_union

OUTLINE = [[13.5,34.19],[13.37,26.97],[13.37,26.61],[13.36,26.48],[13.58,26.47],[13.58,26.45],[13.54,23.88],[13.48,20.59],[13.5,20.59],[13.46,17.87],[13.45,17.83],[13.45,17.37],[14.41,17.36],[15.03,17.35],[15.03,16.94],[15.02,16.94],[14.87,8.1],[14.88,8.1],[14.88,7.66],[14.59,7.67],[14.55,5.39],[14.46,0.0],[14.09,0.01],[14.09,0.0],[1.53,0.22],[1.53,0.24],[1.3,0.24],[1.36,3.55],[1.42,6.71],[1.42,7.14],[1.44,8.25],[1.57,15.74],[1.57,16.17],[1.58,16.49],[1.24,16.49],[1.16,16.5],[1.16,17.02],[1.09,17.02],[0.41,17.04],[0.41,17.03],[0.0,17.04],[0.19,27.95],[0.25,31.14],[0.3,34.4],[0.72,34.4],[0.72,34.39],[13.04,34.18],[13.04,34.2]]
CORES = [
 {"type":"shaft","polygon":[[1.3,16.64],[1.3,17.02],[1.59,17.01],[1.58,16.64]]},
 {"type":"staircase","polygon":[[5.12,29.5],[7.85,29.45],[7.74,23.17],[5.01,23.21]]},
 {"type":"staircase","polygon":[[9.13,11.18],[9.02,4.89],[6.31,4.94],[6.42,11.22],[6.51,11.22],[6.51,11.21],[6.52,11.21],[6.52,11.22]]},
]
TARGET = {0:74,1:74,2:99,3:99}
ROOMS = {0:3.5,1:3.5,2:4.5,3:4.5}

FACADE = 0.25
W = []
def wall(path, t):
    W.append({"path":[[round(x,2),round(y,2)] for x,y in path],"thickness":t})

# ---- mid demising between halves
wall([[0.0,17.2],[15.03,17.2]],0.15)
# ---- south half
wall([[6.42,17.2],[6.42,11.22],[6.31,4.94],[6.31,0.2]],0.15)      # unit0 east / stair west
wall([[1.3,16.64],[1.59,16.64],[1.59,17.2],[1.3,17.2],[1.3,16.64]],0.12)  # shaft ring
wall([[9.13,11.18],[9.02,4.89]],0.15)                             # stair east / corridor west
wall([[6.42,11.22],[9.13,11.18]],0.15)                            # stair north edge
wall([[6.31,3.55],[10.5,3.55]],0.12)                             # landing south / bed3 north
wall([[11.65,3.55],[14.6,3.55]],0.12)                             # bed2 north
# unit 0 interior
wall([[1.6,3.3],[6.31,3.3]],0.1)
wall([[5.21,3.3],[5.21,11.0]],0.1)
wall([[1.6,7.3],[5.21,7.3]],0.1)
wall([[1.6,9.2],[5.21,9.2]],0.1)
wall([[1.6,11.0],[5.21,11.0]],0.1)
wall([[5.21,11.0],[6.42,11.0]],0.0)
wall([[1.6,12.8],[6.42,12.8]],0.0)
# unit 2 interior
wall([[10.5,0.2],[10.5,11.18]],0.15)                            # corridor east / unit2 hall west
wall([[9.13,11.18],[10.5,11.18]],0.15)                           # corridor strip north
wall([[11.65,0.2],[11.65,9.6]],0.1)                               # unit2 hall east
wall([[11.65,7.2],[14.75,7.2]],0.1)                               # bed1 | bath
wall([[10.5,9.6],[11.65,9.6]],0.0)                               # hall open to living
wall([[11.65,9.6],[14.75,9.6]],0.1)                               # bath | living
wall([[13.4,9.6],[13.4,11.18]],0.1)                               # storeroom
wall([[13.4,11.18],[14.75,11.18]],0.1)                            # storeroom north
wall([[9.3,11.18],[9.3,17.2]],0.0)
wall([[6.42,13.8],[9.3,13.8]],0.0)
# ---- north half
wall([[5.12,34.25],[5.12,29.5],[5.01,23.21],[5.01,17.2]],0.15)    # unit1 east / stair west
wall([[7.85,29.45],[7.74,23.17]],0.15)                            # stair east
wall([[7.74,23.17],[7.74,17.2]],0.15)                             # corridor east
wall([[5.12,29.5],[7.85,29.45]],0.15)                             # stair north edge
wall([[7.85,29.45],[7.85,34.25]],0.1)                             # unit3 bed1|living
# unit 1 interior
wall([[0.25,20.4],[5.01,20.4]],0.1)
wall([[3.81,20.4],[3.81,28.0]],0.1)
wall([[0.3,24.4],[3.81,24.4]],0.1)
wall([[0.3,26.6],[3.81,26.6]],0.1)
wall([[0.35,28.0],[3.81,28.0]],0.1)
wall([[3.81,28.0],[5.12,28.0]],0.0)
wall([[0.4,30.0],[5.12,30.0]],0.0)
# unit 3 interior
wall([[7.85,27.2],[10.9,27.2]],0.0)                               # dining | kitchen open
wall([[7.85,29.45],[10.9,29.45]],0.0)                             # kitchen | living open
wall([[9.15,17.2],[9.15,21.2]],0.1)
wall([[9.15,21.2],[13.45,21.2]],0.1)
wall([[9.15,22.4],[9.15,25.0]],0.1)
wall([[9.15,22.4],[13.45,22.4]],0.1)
wall([[11.2,22.4],[11.2,25.0]],0.1)
wall([[7.74,25.0],[9.15,25.0]],0.0)
wall([[9.15,25.0],[13.45,25.0]],0.1)
wall([[10.9,25.0],[10.9,29.45]],0.1)
wall([[10.9,29.45],[13.45,29.45]],0.1)

LABELS = [
 # unit 0
 {"at":[3.9,1.9],"type":"bedroom","unit":0},
 {"at":[5.75,6.0],"type":"corridor","unit":0},
 {"at":[3.4,5.3],"type":"bedroom","unit":0},
 {"at":[3.4,8.2],"type":"bathroom","unit":0},
 {"at":[3.4,10.1],"type":"storeroom","unit":0},
 {"at":[3.9,11.9],"type":"kitchen","unit":0},
 {"at":[3.9,15.0],"type":"living","unit":0},
 # unit 2
 {"at":[8.0,1.9],"type":"bedroom","unit":2},
 {"at":[13.0,1.9],"type":"bedroom","unit":2},
 {"at":[11.05,6.5],"type":"corridor","unit":2},
 {"at":[13.0,5.3],"type":"bedroom","unit":2},
 {"at":[13.0,8.4],"type":"bathroom","unit":2},
 {"at":[14.0,10.4],"type":"storeroom","unit":2},
 {"at":[12.0,14.0],"type":"living","unit":2},
 {"at":[7.8,12.5],"type":"dining","unit":2},
 {"at":[7.8,15.5],"type":"kitchen","unit":2},
 # south public corridor
 {"at":[9.7,8.0],"type":"corridor"},
 # unit 1
 {"at":[2.5,18.9],"type":"bedroom","unit":1},
 {"at":[4.4,24.0],"type":"corridor","unit":1},
 {"at":[2.0,22.4],"type":"bedroom","unit":1},
 {"at":[2.0,25.5],"type":"bathroom","unit":1},
 {"at":[2.0,27.3],"type":"storeroom","unit":1},
 {"at":[2.5,29.0],"type":"kitchen","unit":1},
 {"at":[2.5,32.0],"type":"living","unit":1},
 # unit 3
 {"at":[9.4,26.1],"type":"dining","unit":3},
 {"at":[9.4,28.3],"type":"kitchen","unit":3},
 {"at":[8.5,19.5],"type":"corridor","unit":3},
 {"at":[11.2,19.3],"type":"bedroom","unit":3},
 {"at":[10.2,23.7],"type":"bathroom","unit":3},
 {"at":[12.2,23.7],"type":"bathroom","unit":3},
 {"at":[12.0,27.2],"type":"bedroom","unit":3},
 {"at":[11.5,32.0],"type":"living","unit":3},
 {"at":[6.5,31.8],"type":"bedroom","unit":3},
 # north public corridor
 {"at":[6.4,20.0],"type":"corridor"},
]

DOORS = [
 {"at":[6.31,4.15],"width":1.0,"kind":"entrance"},
 {"at":[5.7,3.3],"width":0.8,"kind":"room"},
 {"at":[5.21,5.3],"width":0.8,"kind":"room"},
 {"at":[5.21,8.2],"width":0.8,"kind":"room"},
 {"at":[5.21,10.1],"width":0.8,"kind":"room"},
 {"at":[10.5,5.5],"width":1.0,"kind":"entrance"},
 {"at":[10.5,2.0],"width":0.8,"kind":"room"},
 {"at":[11.65,2.0],"width":0.8,"kind":"room"},
 {"at":[11.65,5.3],"width":0.8,"kind":"room"},
 {"at":[11.65,8.4],"width":0.8,"kind":"room"},
 {"at":[13.4,10.4],"width":0.8,"kind":"room"},
 {"at":[5.01,22.5],"width":1.0,"kind":"entrance"},
 {"at":[7.74,22.5],"width":1.0,"kind":"entrance"},
 {"at":[4.36,20.4],"width":0.8,"kind":"room"},
 {"at":[3.81,22.4],"width":0.8,"kind":"room"},
 {"at":[3.81,25.5],"width":0.8,"kind":"room"},
 {"at":[3.81,27.3],"width":0.8,"kind":"room"},
 {"at":[9.15,19.3],"width":0.8,"kind":"room"},
 {"at":[10.2,22.4],"width":0.8,"kind":"room"},
 {"at":[12.1,22.4],"width":0.8,"kind":"room"},
 {"at":[10.9,26.2],"width":0.8,"kind":"room"},
 {"at":[7.85,31.8],"width":0.8,"kind":"room"},
]

layout = {"facade":FACADE,"walls":W,"labels":LABELS,"doors":DOORS}

# ================= check =================
plate = Polygon(OUTLINE)
core_polys = [Polygon(c["polygon"]) for c in CORES]
facade_band = plate.difference(plate.buffer(-FACADE))
wall_polys = []
zero_lines = []
for w in W:
    ls = LineString(w["path"])
    if w["thickness"] > 0:
        wall_polys.append(ls.buffer(w["thickness"]/2, cap_style=2, join_style=2))
    else:
        zero_lines.append(ls)
solid = unary_union([facade_band]+wall_polys+core_polys)
free = plate.difference(solid)
from shapely.ops import polygonize
linework = unary_union([free.boundary] + zero_lines)
pieces = []
for c in polygonize(linework):
    if c.area > 1e-6 and free.covers(c.representative_point()):
        pieces.append(c)

# assign labels
assign = {}
for i,p in enumerate(pieces):
    hits = [l for l in LABELS if p.covers(Point(l["at"]))]
    if len(hits)!=1:
        print(f"PIECE {i} area={p.area:.2f} centroid={p.centroid.coords[0]} labels={len(hits)}")
    assign[i] = hits[0] if hits else None

unit_area = {u:0.0 for u in TARGET}
unused = 0.0
print("\n--- spaces ---")
for i,p in enumerate(pieces):
    l = assign[i]
    if l is None:
        unused += p.area
        if p.area > 0.05:
            print(f"UNUSED area={p.area:.3f} at {p.centroid.coords[0]}")
        continue
    u = l.get("unit")
    if u is not None: unit_area[u]+=p.area
    print(f"{l['type']:10s} u={u} area={p.area:6.2f} at {l['at']}")

print("\n--- unit areas ---")
for u in TARGET:
    print(f"unit {u}: {unit_area[u]:.2f} / target {TARGET[u]}  ({100*(unit_area[u]-TARGET[u])/TARGET[u]:+.1f}%)")
cov = 1 - unused/plate.area
print(f"coverage = {cov*100:.2f}%  (plate {plate.area:.2f}, unused {unused:.2f})")

# room counts
for u in TARGET:
    types=[l["type"] for l in LABELS if l.get("unit")==u]
    n = types.count("living")+types.count("bedroom")+0.5*types.count("kitchen")
    print(f"unit {u} rooms convention: {n} (target {ROOMS[u]})")

# door checks: point on a wall centreline, opening connects two spaces
print("\n--- doors ---")
def space_at(pt):
    for i,p in enumerate(pieces):
        if p.covers(Point(pt)): return i
    return None
for d in DOORS:
    x,y = d["at"]
    on_wall = any(abs(LineString(w["path"]).distance(Point(x,y)))<0.011 for w in W if w["thickness"]>0)
    # find wall direction
    best=None;bd=1e9
    for w in W:
        if w["thickness"]<=0: continue
        ls=LineString(w["path"]); dd=ls.distance(Point(x,y))
        if dd<bd: bd=dd;best=w
    seg=None
    pts=best["path"]
    for a,b in zip(pts[:-1],pts[1:]):
        ls=LineString([a,b])
        if ls.distance(Point(x,y))<0.02:
            seg=(a,b);break
    dx,dy = seg[1][0]-seg[0][0], seg[1][1]-seg[0][1]
    n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=best["thickness"]/2+0.06
    s1=space_at((x+nx*off,y+ny*off)); s2=space_at((x-nx*off,y-ny*off))
    l1=assign.get(s1);l2=assign.get(s2)
    def desc(l): return f"{l['type']}(u{l.get('unit')})" if l else "NONE"
    ok = on_wall and s1 is not None and s2 is not None and s1!=s2
    print(f"door {d['kind']:8s} at {d['at']} onwall={on_wall} sides={desc(l1)} | {desc(l2)} {'OK' if ok else '*** BAD'}")

# connectivity per unit via doors + zero-wall adjacency
print("\n--- connectivity ---")
adj={i:set() for i in range(len(pieces))}
for d in DOORS:
    x,y=d["at"]
    best=None;bd=1e9
    for w in W:
        if w["thickness"]<=0: continue
        ls=LineString(w["path"]); dd=ls.distance(Point(x,y))
        if dd<bd: bd=dd;best=w
    pts=best["path"];seg=None
    for a,b in zip(pts[:-1],pts[1:]):
        if LineString([a,b]).distance(Point(x,y))<0.02: seg=(a,b);break
    dx,dy=seg[1][0]-seg[0][0],seg[1][1]-seg[0][1]
    n=math.hypot(dx,dy);nx,ny=-dy/n,dx/n
    off=best["thickness"]/2+0.06
    s1=space_at((x+nx*off,y+ny*off));s2=space_at((x-nx*off,y-ny*off))
    if s1 is not None and s2 is not None:
        adj[s1].add(s2);adj[s2].add(s1)
# zero-wall adjacency: pieces sharing boundary along zero lines
for i in range(len(pieces)):
    for j in range(i+1,len(pieces)):
        if pieces[i].touches(pieces[j]) or pieces[i].distance(pieces[j])<1e-9:
            shared=pieces[i].boundary.intersection(pieces[j].boundary)
            if shared.length>0.05:
                adj[i].add(j);adj[j].add(i)
for u in TARGET:
    idxs=[i for i,l in assign.items() if l and l.get("unit")==u]
    ent=[i for i in idxs if any(True for _ in [])]
    # entrance space: side of entrance door inside unit
    start=None
    for d in DOORS:
        if d["kind"]!="entrance": continue
        x,y=d["at"]
        best=None;bd=1e9
        for w in W:
            if w["thickness"]<=0: continue
            ls=LineString(w["path"]);dd=ls.distance(Point(x,y))
            if dd<bd:bd=dd;best=w
        pts=best["path"];seg=None
        for a,b in zip(pts[:-1],pts[1:]):
            if LineString([a,b]).distance(Point(x,y))<0.02:seg=(a,b);break
        dx,dy=seg[1][0]-seg[0][0],seg[1][1]-seg[0][1]
        n=math.hypot(dx,dy);nx,ny=-dy/n,dx/n
        off=best["thickness"]/2+0.06
        for s in (space_at((x+nx*off,y+ny*off)),space_at((x-nx*off,y-ny*off))):
            if s is not None and assign.get(s) and assign[s].get("unit")==u:
                start=s
    seen={start};stack=[start]
    while stack:
        cur=stack.pop()
        for nb in adj[cur]:
            if nb not in seen and assign.get(nb) and assign[nb].get("unit")==u:
                seen.add(nb);stack.append(nb)
    missing=[assign[i]["type"] for i in idxs if i not in seen]
    print(f"unit {u}: reachable {len(seen)}/{len(idxs)} missing={missing}")
# corridor touches staircase core
for i,l in assign.items():
    if l and l["type"]=="corridor" and l.get("unit") is None:
        touch=[c["type"] for c,cp in zip(CORES,core_polys) if pieces[i].distance(cp)<0.2]
        print(f"public corridor at {l['at']} touches cores: {touch}")

with open("/home/agent/work/layout.json","w") as f:
    json.dump(layout,f)
print("\nwrote layout.json")
