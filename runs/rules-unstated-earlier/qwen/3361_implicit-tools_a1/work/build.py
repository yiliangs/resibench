import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

S = 0.07776
C = math.sqrt(1 - S*S)

def xy(u, v):
    return (C*u - S*v, S*u + C*v)

def uv(x, y):
    return (C*x + S*y, -S*x + C*y)

OUTLINE = [[3.92,0.0],[3.9,0.24],[4.0,0.25],[3.8,2.74],[3.6,2.72],[3.58,3.01],[3.58,3.05],[2.82,12.67],[2.59,15.64],[2.55,16.14],[2.47,17.18],[2.25,20.03],[1.94,23.91],[1.93,24.0],[0.66,23.91],[0.66,23.87],[0.4,23.85],[0.39,23.91],[0.38,24.1],[0.43,24.1],[0.23,26.71],[0.07,28.69],[0.02,28.69],[0.0,28.94],[0.26,28.96],[0.27,28.87],[1.06,28.93],[2.74,29.06],[2.72,29.26],[9.41,29.79],[9.63,29.8],[9.66,29.81],[11.16,29.92],[17.27,30.4],[18.1,30.47],[18.11,30.27],[20.58,30.47],[20.57,30.54],[20.82,30.56],[20.84,30.31],[20.78,30.31],[21.14,25.73],[21.21,25.73],[21.23,25.48],[20.98,25.46],[20.97,25.53],[19.69,25.43],[19.7,25.3],[19.95,22.21],[20.28,17.94],[20.31,17.58],[16.23,17.26],[15.59,17.21],[15.74,15.33],[15.84,15.34],[20.46,15.7],[20.47,15.59],[20.48,15.39],[20.52,14.95],[20.66,13.18],[21.37,4.13],[21.16,4.11],[21.21,3.42],[21.36,1.61],[21.45,1.62],[21.47,1.38],[21.22,1.36],[21.22,1.43],[20.05,1.34],[16.63,1.07],[16.64,0.99],[16.39,0.97],[16.37,1.24],[16.45,1.24],[16.41,1.79],[16.35,2.51],[13.34,2.28],[12.64,2.22],[11.8,2.16],[8.81,1.92],[8.91,0.66],[8.99,0.66],[9.0,0.5],[9.01,0.4],[8.76,0.38],[8.75,0.46],[8.3,0.42],[4.16,0.1],[4.17,0.02]]

CORES = [
 {"type":"shaft","polygon":[[11.74,11.21],[11.95,8.49],[11.62,8.46],[11.41,11.19]]},
 {"type":"elevator","polygon":[[10.82,14.58],[10.68,16.36],[12.24,16.48],[12.38,14.7]]},
 {"type":"shaft","polygon":[[11.72,11.43],[11.74,11.27],[9.31,11.08],[9.3,11.24]]},
 {"type":"shaft","polygon":[[11.56,21.19],[13.64,21.35],[13.65,21.19],[11.22,21.0],[10.99,23.95],[11.34,23.98]]},
 {"type":"shaft","polygon":[[10.96,20.99],[8.54,20.8],[8.53,20.96],[10.63,21.12],[10.41,23.9],[10.73,23.93]]},
 {"type":"shaft","polygon":[[12.54,8.53],[12.2,8.5],[11.98,11.35],[12.32,11.38]]},
 {"type":"staircase","polygon":{"exterior":[[13.57,17.16],[13.81,17.18],[13.81,17.17],[15.5,17.3],[15.67,15.24],[15.5,15.23],[15.52,14.97],[15.53,14.97],[15.64,13.57],[9.55,13.09],[9.09,18.99],[13.4,19.33]],"holes":[[[10.45,16.54],[10.62,14.39],[12.6,14.54],[12.43,16.7],[12.22,16.69],[12.22,16.68]]]}},
]

FACADE = 0.3

# walls in uv coords: (path_uv, thickness)
WALLS = []
def W(path, t):
    WALLS.append((path, t))

# ---- corridor shell ----
W([(9.1,10.56),(9.1,18.302)], 0.15)          # corridor west wall
W([(9.1,10.558),(12.7,10.558)], 0.15)        # corridor S arm south boundary (unit3 N) / shaft B N
W([(12.7,9.4),(16.81,9.4)], 0.15)            # lobby S boundary (unit1 N)
W([(16.81,9.4),(16.81,12.31)], 0.15)         # lobby E end (unit1 bedroom W)
W([(10.465,12.235),(16.65,12.235)], 0.15)    # stair S face
W([(10.465,12.31),(10.465,18.23)], 0.15)     # stair W face
W([(10.54,18.302),(17.6,18.302)], 0.15)      # stair N face + pocket N
W([(9.1,19.995),(16.0,19.995)], 0.15)        # corridor N arm north boundary
W([(16.0,18.302),(16.0,19.995)], 0.15)       # corridor N arm E end
W([(9.1,18.302),(9.1,19.995)], 0.15)         # corridor N arm W end

# ---- unit3 / unit1 demising ----
W([(12.7,-0.37),(12.7,10.558)], 0.15)
# ---- unit3 / unit0 demising ----
W([(3.65,16.2),(9.1,16.2)], 0.15)
# ---- unit0 / unit2 demising (upper split u=12.7) ----
W([(12.7,20.07),(12.7,28.85)], 0.15)

# ---- shaft gap walls ----
W([(12.70,7.535),(12.70,10.385)], 0.248)
W([(12.689,20.064),(12.689,23.023)], 0.26)

# ---- shaft A/B/C walls (south) ----
W([(10.15,7.46),(13.24,7.46)], 0.15)         # store N / shaft A,C S faces
W([(12.17,7.535),(12.17,10.263)], 0.15)      # shaft A W face (unit3 bath E)
W([(10.15,10.247),(12.581,10.247)], 0.15)    # shaft B S face (unit3 bath N)
W([(10.068,10.322),(10.068,10.483)], 0.15)   # shaft B W end
W([(13.24,7.53),(13.24,10.385)], 0.15)       # shaft C E face (unit1 kitchen)
W([(12.749,9.4),(12.749,10.385)], 0.15)      # shaft C W face in lobby
W([(12.824,10.46),(13.165,10.46)], 0.15)     # shaft C N face in lobby

# ---- shaft D/E walls (north) ----
W([(12.162,20.23),(12.162,23.02)], 0.15)     # shaft E vertical E face (unit0 bath W... actually bath E)
W([(10.134,20.155),(12.559,20.155)], 0.15)   # shaft E arm N face (unit0 bath S)
W([(13.245,20.23),(13.245,23.02)], 0.15)     # shaft D vertical E face (unit2 bath W)
W([(12.819,20.30),(15.256,20.30)], 0.15)     # shaft D arm N face (unit2 bath S)

# ---- stair E faces / pockets ----
W([(14.938,16.047),(14.938,18.23)], 0.15)    # stair main E face (unit2 pocket W)
W([(14.863,16.122),(16.80,16.122)], 0.15)    # stair extension N face (unit2 pocket S)
W([(16.875,13.977),(16.875,16.047)], 0.15)   # stair extension E face
W([(16.722,12.31),(16.722,13.977)], 0.15)    # stair lower E face (unit1 bedroom W)

# ================= UNIT 3 (SW, 4.5 rooms) =================
W([(3.65,6.3),(10.15,6.3)], 0.1)             # living/bed1 + kitchen/hall N
W([(8.0,6.3),(8.0,10.56)], 0.1)              # bed1 E / hall
W([(8.6,1.1),(8.6,6.4)], 0.0)                # living / kitchen open
W([(10.15,6.3),(12.7,6.3)], 0.1)             # kitchen N / store S
W([(10.15,6.3),(10.15,10.322)], 0.1)         # hall E / store+bath W
W([(3.65,10.56),(8.0,10.56)], 0.1)           # bed1 N / bed2 S
W([(8.0,10.56),(8.0,16.2)], 0.1)             # bed2/bed3 E / hall strip
W([(3.65,13.3),(8.0,13.3)], 0.1)             # bed2 / bed3
W([(8.5,1.23),(9.0,1.23)], 0.0)              # living / kitchen open (notch part)
W([(10.0,1.23),(10.0,3.5)], 0.15)            # kitchen / loggia W
W([(10.0,3.5),(12.7,3.5)], 0.15)             # kitchen / loggia N
# ================= UNIT 1 (SE, 2.5 rooms) =================
W([(12.6,6.3),(15.1,6.3)], 0.0)              # living / kitchen open
W([(15.0,6.3),(18.8,6.3)], 0.1)              # living / hall+bath
W([(15.0,6.3),(15.0,9.4)], 0.1)              # kitchen / hall
W([(16.81,6.3),(16.81,9.4)], 0.1)            # hall / bath
W([(18.8,6.3),(18.8,9.4)], 0.1)              # bath / living E
W([(16.81,9.4),(18.8,9.4)], 0.1)             # bath N / living
W([(16.81,10.56),(21.77,10.56)], 0.1)        # living / bedroom
W([(16.8,-0.37),(16.8,4.0)], 0.15)           # loggia W
W([(16.8,4.0),(21.77,4.0)], 0.15)            # loggia N
# ================= UNIT 0 (NW, 3.5 rooms) =================
W([(3.65,18.23),(8.0,18.23)], 0.1)           # dining N / bed1 S
W([(7.9,18.23),(9.1,18.23)], 0.0)            # dining / hall open
W([(8.0,18.23),(8.0,25.5)], 0.1)             # bed1/bed2 E / hall
W([(3.65,22.0),(8.0,22.0)], 0.1)             # bed1 / bed2
W([(3.65,25.5),(10.15,25.5)], 0.1)           # bed2+hall / living
W([(3.8,24.0),(3.8,28.85)], 0.15)            # loggia E / living+bed2 W
W([(10.15,20.23),(10.15,28.85)], 0.1)        # hall E / bath+store+kitchen W
W([(10.15,23.02),(12.7,23.02)], 0.1)         # bath / store
W([(10.15,25.5),(12.7,25.5)], 0.1)           # store / kitchen
W([(10.059,20.07),(10.059,20.23)], 0.15)     # shaft E arm W end
# ================= UNIT 2 (NE, 3.5 rooms) =================
W([(15.26,20.07),(15.26,24.3)], 0.1)         # hall W / bath+store E
W([(12.7,23.02),(15.26,23.02)], 0.1)         # bath / store2
W([(12.7,24.3),(17.5,24.3)], 0.1)            # store2+hall / living
W([(17.4,24.3),(19.1,24.3)], 0.0)            # dining / living open
W([(19.0,24.3),(23.25,24.3)], 0.1)           # kitchen+store3 S
W([(20.8,23.9),(20.8,28.85)], 0.1)           # kitchen / loggia
W([(17.5,18.15),(17.5,24.3)], 0.1)           # hall E / bed2+dining W
W([(17.3,18.23),(21.77,18.23)], 0.1)         # bed1 N / bed2 S
W([(17.5,22.5),(21.77,22.5)], 0.1)           # bed2 N / dining S
W([(19.0,24.3),(19.0,28.85)], 0.1)           # living / kitchen

# doors: (uv point, width, kind, direction 'u' or 'v' = wall runs along u or v)
DOORS = []
def D(pt, w, kind, along):
    DOORS.append((pt, w, kind, along))

D((9.55,10.558), 0.95, "entrance", "u")   # unit3 entrance
D((15.9,9.4), 0.95, "entrance", "u")      # unit1 entrance
D((9.55,19.995), 0.95, "entrance", "u")   # unit0 entrance
D((15.8,19.995), 0.95, "entrance", "u")   # unit2 entrance
D((10.465,15.2), 1.0, "room", "v")        # stair door

# unit3 room doors
D((8.3,6.3), 0.85, "room", "u")           # living->hall
D((8.0,8.5), 0.8, "room", "v")            # bed1
D((8.0,11.9), 0.8, "room", "v")           # bed2
D((8.0,14.5), 0.8, "room", "v")           # bed3
D((10.15,6.8), 0.8, "room", "v")          # store
D((10.15,9.0), 0.8, "room", "v")          # bath
D((11.3,3.5), 0.9, "room", "u")           # loggia
# unit1
D((15.9,6.3), 0.85, "room", "u")          # living->hall
D((16.81,7.8), 0.8, "room", "v")          # bath
D((19.5,10.56), 0.8, "room", "u")         # bedroom
D((19.0,4.0), 0.9, "room", "u")           # loggia
# unit0
D((8.0,20.0), 0.8, "room", "v")           # bed1
D((8.0,23.5), 0.8, "room", "v")           # bed2
D((9.0,25.5), 0.85, "room", "u")          # living
D((10.15,21.5), 0.8, "room", "v")         # bath
D((10.15,24.0), 0.8, "room", "v")         # store
D((10.15,26.5), 0.8, "room", "v")         # kitchen
D((3.8,27.0), 0.9, "room", "v")           # loggia
# unit2
D((16.6,18.302), 0.8, "room", "u")        # bed1 (pocket) from hall strip
D((15.26,21.5), 0.8, "room", "v")         # bath
D((15.26,23.6), 0.8, "room", "v")         # store2
D((16.3,24.3), 0.85, "room", "u")         # living from hall
D((17.5,21.2), 0.8, "room", "v")          # bed2
D((19.0,26.5), 0.8, "room", "v")          # kitchen
D((20.8,26.5), 0.8, "room", "v")          # loggia

# labels: (uv, type, unit)
LABELS = [
 ((5.8,3.0),"living",3),
 ((9.5,4.5),"kitchen",3),
 ((11.3,2.3),"balcony",3),
 ((5.8,8.4),"bedroom",3),
 ((5.5,11.9),"bedroom",3),
 ((5.5,14.6),"bedroom",3),
 ((11.2,8.9),"bathroom",3),
 ((9.0,8.5),"corridor",3),
 ((11.4,6.9),"storeroom",3),
 ((14.5,3.5),"living",1),
 ((13.9,7.9),"kitchen",1),
 ((19.2,12.2),"bedroom",1),
 ((17.8,7.9),"bathroom",1),
 ((15.9,7.9),"corridor",1),
 ((19.2,2.2),"balcony",1),
 ((6.0,17.0),"dining",0),
 ((5.8,20.0),"bedroom",0),
 ((5.8,23.7),"bedroom",0),
 ((6.0,27.0),"living",0),
 ((11.4,27.0),"kitchen",0),
 ((11.2,21.6),"bathroom",0),
 ((9.0,22.0),"corridor",0),
 ((11.4,24.2),"storeroom",0),
 ((15.8,17.1),"bedroom",2),
 ((19.5,20.5),"bedroom",2),
 ((15.5,26.5),"living",2),
 ((19.5,23.4),"dining",2),
 ((20.2,26.5),"kitchen",2),
 ((14.2,21.6),"bathroom",2),
 ((16.3,22.0),"corridor",2),
 ((14.2,23.6),"storeroom",2),
 ((22.0,26.5),"balcony",2),
 ((3.0,26.5),"balcony",0),
 ((9.8,15.0),"corridor",None),
]

def build():
    outline = Polygon(OUTLINE)
    inner = outline.buffer(-FACADE)
    cores = []
    for c in CORES:
        p = c["polygon"]
        if isinstance(p, dict):
            cores.append(Polygon(p["exterior"], p["holes"]))
        else:
            cores.append(Polygon(p))
    core_union = unary_union(cores)
    wall_polys = []
    for path, t in WALLS:
        if t <= 0:
            continue
        pts = [xy(u,v) for u,v in path]
        wall_polys.append(LineString(pts).buffer(t/2, cap_style=2, join_style=2))
    wall_union = unary_union(wall_polys)
    # door openings
    door_polys = []
    for (u,v), w, kind, along in DOORS:
        cx, cy = xy(u,v)
        if along == "u":
            du = (C, S); dv = (-S, C)
        else:
            du = (-S, C); dv = (C, S)
        hw = w/2; hd = 0.25
        p1 = (cx+du[0]*hw+dv[0]*hd, cy+du[1]*hw+dv[1]*hd)
        p2 = (cx+du[0]*hw-dv[0]*hd, cy+du[1]*hw-dv[1]*hd)
        p3 = (cx-du[0]*hw-dv[0]*hd, cy-du[1]*hw-dv[1]*hd)
        p4 = (cx-du[0]*hw+dv[0]*hd, cy-du[1]*hw+dv[1]*hd)
        door_polys.append(Polygon([p1,p2,p3,p4]))
    openings = unary_union(door_polys)
    walls_open = wall_union.difference(openings)
    free = inner.difference(walls_open).difference(core_union)
    return outline, free, walls_open, core_union

def split_zero(parts):
    from shapely.ops import split
    zero_lines = []
    for path, t in WALLS:
        if t <= 0:
            pts = [xy(u,v) for u,v in path]
            # extend ends slightly
            (x1,y1),(x2,y2) = pts[0], pts[-1]
            dx,dy = x2-x1, y2-y1
            L = math.hypot(dx,dy); dx,dy = dx/L, dy/L
            zero_lines.append(LineString([(x1-dx*0.3,y1-dy*0.3),(x2+dx*0.3,y2+dy*0.3)]))
    out = []
    for p in parts:
        cur = [p]
        for ln in zero_lines:
            nxt = []
            for q in cur:
                if q.intersects(ln):
                    try:
                        r = split(q, ln)
                        nxt.extend(list(r.geoms))
                    except Exception:
                        nxt.append(q)
                else:
                    nxt.append(q)
            cur = nxt
        out.extend(cur)
    return out

def report():
    outline, free, walls_open, core_union = build()
    # room polygons: solid walls (no door openings)
    inner = outline.buffer(-FACADE)
    wall_polys = []
    for path, t in WALLS:
        pts = [xy(u,v) for u,v in path]
        tt = t/2 if t > 0 else 0.015
        wall_polys.append(LineString(pts).buffer(tt, cap_style=2, join_style=2))
    solid = inner.difference(unary_union(wall_polys)).difference(core_union)
    parts = list(solid.geoms) if solid.geom_type=="MultiPolygon" else [solid]
    parts = [p for p in parts if p.area > 0.01]
    print("num spaces:", len(parts))
    labeled = []
    for lu, lv, typ, unit in [(l[0][0],l[0][1],l[1],l[2]) for l in LABELS]:
        px, py = xy(lu,lv)
        pt = Point(px,py)
        found = None
        for i,p in enumerate(parts):
            if p.contains(pt):
                found = i; break
        labeled.append((typ,unit,found, parts[found].area if found is not None else 0))
    from collections import defaultdict
    comp_labels = defaultdict(list)
    for typ,unit,idx,area in labeled:
        comp_labels[idx].append((typ,unit,area))
    unit_areas = defaultdict(float)
    for idx, labs in comp_labels.items():
        if idx is None:
            print("UNMATCHED LABEL:", labs); continue
        a = parts[idx].area
        units = set(u for t,u,_ in labs if u is not None)
        print(f"space {idx}: area={a:.2f} labels={[(t,u) for t,u,_ in labs]}")
        if len(labs) > 1:
            print("   !! MULTIPLE LABELS IN ONE SPACE")
        if len(units)==1:
            uu = list(units)[0]
            if not any(t=="balcony" for t,_,_ in labs):
                unit_areas[uu] += a
    print("UNIT NET AREAS:")
    targets = {0:87,1:72,2:87,3:99}
    for u in sorted(targets):
        print(f"  unit {u}: {unit_areas[u]:.2f}  target {targets[u]}  diff {unit_areas[u]-targets[u]:+.2f}")
    unl = [ (i,p.area) for i,p in enumerate(parts) if i not in comp_labels and p.area>0.05]
    print("unlabeled spaces:", [(i,round(a,2)) for i,a in unl], "total", round(sum(a for _,a in unl),2))
    print("total free:", round(free.area,2), "plate:", round(outline.area,2))

if __name__ == "__main__":
    report()
