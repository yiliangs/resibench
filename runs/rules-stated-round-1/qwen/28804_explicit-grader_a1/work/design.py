import math, json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

TH = math.radians(20.35)
C, S = math.cos(TH), math.sin(TH)
# aligned (u,v) -> world
def to_world(u, v):
    x = u - 2.05
    y = v + 3.34
    return (x*C + y*S, -x*S + y*C)
def to_al(x, y):
    xr = x*C - y*S
    yr = x*S + y*C
    return (xr + 2.05, yr - 3.34)

outline_w = [[0.17,5.82],[0.0,5.88],[3.11,14.27],[3.94,16.52],[4.04,16.48],[4.05,16.51],[11.03,13.92],[12.54,13.36],[12.66,13.7],[12.73,13.88],[13.02,14.65],[13.17,15.08],[13.18,15.08],[13.26,15.3],[22.28,11.96],[22.61,11.84],[18.76,1.46],[18.75,1.46],[18.66,1.21],[18.65,1.19],[16.83,1.86],[16.34,2.04],[15.58,0.0],[14.63,0.35],[13.13,0.91],[13.42,1.71],[9.3,3.24],[8.69,1.6],[8.58,1.28],[7.26,1.77],[4.42,2.82],[4.15,2.92],[3.86,2.13],[1.4,3.04],[1.92,4.44],[2.16,5.08]]
core_w = [[9.49,11.79],[11.79,10.93],[10.22,6.68],[7.91,7.54]]
OUT = Polygon(outline_w)
CORE = Polygon(core_w)
core_al = Polygon([to_al(*p) for p in core_w])
print("core aligned bounds", core_al.bounds)

FAC = 0.25
# walls in aligned frame: (path, thickness)
W = []
def wall(pts, t):
    W.append((pts, t))

# ---- corridor (public) L-shape: x[5.3,9.16]y[11.16,13.55] + x[9.16,10.8]y[11.16,12.66]
# corridor bottom wall (also core top wall) y=11.16 from x5.3 to 10.8
wall([(5.3,11.16),(10.8,11.16)], 0.15)
# corridor left end wall x=5.3 y[11.16,13.55]
wall([(5.3,11.16),(5.3,13.55)], 0.15)
# corridor right end wall x=10.8 y[11.16,12.66]
wall([(10.8,11.16),(10.8,12.66)], 0.15)
# corridor top of right part y=12.66 x[9.16,10.8]
wall([(9.16,12.66),(10.8,12.66)], 0.15)
# corridor right part left wall vs unit0 storeroom strip x=9.16 y[12.66,13.55]
wall([(9.16,12.66),(9.16,13.55)], 0.15)
# wall between corridor and core top: core top y~11.014 x[6.844,9.309]; put wall y=11.09
wall([(6.84,11.09),(9.31,11.09)], 0.15)

# ---- demising unit0/unit1 below core: x=9.64 y[2.93,6.48]
wall([(9.64,2.93),(9.64,6.48)], 0.15)
# unit1 vs core left: x=6.84 y[6.48,11.01]
wall([(6.84,6.48),(6.84,11.09)], 0.15)
# unit1 vs core bottom: y=6.48 x[6.84,9.31]
wall([(6.84,6.48),(9.31,6.48)], 0.15)
# unit0 vs core right: x=9.31 y[6.48,11.16]
wall([(9.31,6.48),(9.31,11.16)], 0.15)
# unit0 vs core bottom small x[9.31,9.64]? unit0 starts x9.64 below; core bottom x6.84..9.31 all unit1 side. ok

# ---- UNIT 1 internal walls
# living bottom y=9.3 (wall to bedroom1 x[0,3.4]; open to hall x[3.4,5.2]; storeroom top x[5.2,6.84])
wall([(0,9.3),(3.4,9.3)], 0.1)
wall([(3.4,9.3),(5.2,9.3)], 0.0)   # open living-hall
wall([(5.2,9.3),(6.84,9.3)], 0.1)  # storeroom top
# living right notch x=5.3 y[9.3,11.16] is interior (no wall); corridor left wall covers y[11.16,13.55]
# bedroom1 right x=3.4 y[5.6,9.3]
wall([(3.4,5.6),(3.4,9.3)], 0.1)
# bedroom1 bottom / bath top y=5.6 x[0,3.4]
wall([(0,5.6),(3.4,5.6)], 0.1)
# bath right x=2.31 y[2.17,5.6]
wall([(2.31,2.17),(2.31,5.6)], 0.1)
# hall stub top y=5.3 x[2.31,3.4] (bedroom1 bottom already covers x0..3.4) 
# bedroom2 top y=4.5 x[2.31,5.2]
wall([(2.31,4.5),(5.2,4.5)], 0.1)
# bedroom2 right / kitchen left x=5.2 y[0.84,4.5]
wall([(5.2,0.84),(5.2,4.5)], 0.1)
# kitchen top y=4.5 x[5.2,7.2]
wall([(5.2,4.5),(7.2,4.5)], 0.1)
# kitchen right / dining left x=7.2 y[0.84,4.5] open
wall([(7.2,0.84),(7.2,4.5)], 0.0)
# dining top y=4.5 x[7.2,9.64]
wall([(7.2,4.5),(9.64,4.5)], 0.1)
# hall bottom y=4.5 x[3.4,4.93] (bedroom2 top covers 2.31..4.93) ; hall over kitchen open? use door
# hall right boundary below core x=9.64 handled by demising; hall ext top y=6.48 x[6.84,9.64] = core bottom wall (6.84..9.31) + demising? need wall y6.48 x[9.31,9.64]
wall([(9.31,6.48),(9.64,6.48)], 0.15)
# storeroom in hall: x[5.2,6.84] y[7.0,9.3]
wall([(5.2,7.0),(6.84,7.0)], 0.1)
wall([(5.2,7.0),(5.2,9.3)], 0.1)
# hall east x=6.84 y[4.5,6.48]? that's unit1 below-core ext east of core? core left x6.84 y6.48..11.01; below 6.48 hall ext spans to 9.64. no wall needed at 6.84 below 6.48.

# ---- UNIT 0 internal walls
# entry hall x[10.8,12.3] y[10.8,15.62]; living x[12.3,16.6] y[10.8,15.62]
wall([(12.3,10.8),(12.3,15.62)], 0.0)  # open hall-living
# living right / bedroom1 left x=16.6 y[10.8,15.62]
wall([(16.6,10.8),(16.6,15.62)], 0.1)
# bedroom1 bottom / bedroom2 top y=10.8 x[16.6,19.13]
wall([(16.6,10.8),(19.13,10.8)], 0.1)
# living+hall bottom y=10.8 x[10.8,16.6]
wall([(10.8,10.8),(16.6,10.8)], 0.1)
# bedroom2 left x=16.3 y[6.5,10.8]
wall([(16.3,6.5),(16.3,10.8)], 0.1)
# bedroom2 bottom y=6.5 x[16.3,19.13]  (bath1 top x16.66..19.13, bed3? )
wall([(16.3,6.5),(19.13,6.5)], 0.1)
# bedroom3 right x=16.66 y[2.08,6.5]
wall([(16.66,2.08),(16.66,6.5)], 0.1)
# bedroom3 top y=6.5 x[13.8,16.66]
wall([(13.8,6.5),(16.66,6.5)], 0.1)
# kitchen right / bedroom3 left x=13.8 y[2.93,6.5]
wall([(13.8,2.93),(13.8,6.5)], 0.1)
# kitchen top y=6.5 x[11.3,13.8]
wall([(11.3,6.5),(13.8,6.5)], 0.1)
# kitchen left / dining right x=11.3 y[2.93,6.5] open
wall([(11.3,2.93),(11.3,6.5)], 0.0)
# dining top y=6.5 x[9.64,11.3]
wall([(9.64,6.5),(11.3,6.5)], 0.1)
# bath1 left x=16.66 y[4.26,6.5]
wall([(16.66,4.26),(16.66,6.5)], 0.1)
# bath2 x[10.8,12.3] y[8.5,10.8]
wall([(10.8,8.5),(12.3,8.5)], 0.1)
wall([(12.3,8.5),(12.3,10.8)], 0.1)
wall([(10.8,8.5),(10.8,10.8)], 0.1)
# hall ext beside core x[9.31,10.8] y[6.48,11.01]: left x9.31 core wall done; bottom y6.48? dining top 6.5; 
# storeroom strip x[9.16,10.8] y[12.66,15.62]: right x10.8 y[12.66,15.62]
wall([(10.8,12.66),(10.8,15.62)], 0.1)
# hall main east x=16.3 y[6.5,10.8] = bedroom2 left done
# hall bottom y=6.5 x[10.8,16.3] partly kitchen/dining/bed3 tops; segment x[12.3,14.04]? kitchen top covers 11.3..14.04; bed3 14.04..16.66; need hall bottom over bath2? bath2 y8.5..10.8. hall region x10.8..16.3 y6.5..10.8 minus bath2. fine.

# labels aligned
labels = [
 (2.6,11.4,"living",0 if False else 1),
 (1.7,7.3,"bedroom",1),
 (1.1,3.7,"bathroom",1),
 (3.6,2.2,"bedroom",1),
 (6.0,2.6,"kitchen",1),
 (8.4,2.6,"dining",1),
 (4.3,6.5,"corridor",1),
 (6.0,8.2,"storeroom",1),
 (7.0,12.3,"corridor",None),
 (14.4,13.2,"living",0),
 (17.9,13.2,"bedroom",0),
 (17.7,8.6,"bedroom",0),
 (15.3,4.3,"bedroom",0),
 (12.6,4.7,"kitchen",0),
 (10.4,4.7,"dining",0),
 (17.9,5.4,"bathroom",0),
 (11.5,9.6,"bathroom",0),
 (13.5,8.6,"corridor",0),
 (10.0,14.2,"storeroom",0),
]

# doors aligned (point on wall centreline, width, kind)
doors = [
 (5.3,12.3,1.0,"entrance"),   # unit1 entrance corridor->living
 (10.8,11.9,1.0,"entrance"),  # unit0 entrance corridor->hall
 (8.0,11.09,1.2,"room"),      # corridor->staircase
 (3.4,7.3,0.85,"room"),       # bed1->hall
 (2.31,5.0,0.85,"room"),      # bath->hall stub
 (4.1,4.5,0.85,"room"),       # bed2->hall
 (5.9,4.5,0.85,"room"),       # kitchen->hall
 (8.4,4.5,0.85,"room"),       # dining->hall ext
 (6.0,7.0,0.8,"room"),        # storeroom->hall
 (16.6,13.2,0.85,"room"),     # bed1->living
 (16.3,9.0,0.85,"room"),      # bed2->hall
 (15.3,6.5,0.85,"room"),      # bed3->hall
 (12.6,6.5,0.85,"room"),      # kitchen->hall
 (10.4,6.5,0.85,"room"),      # dining->hall ext
 (11.5,10.8,0.85,"room"),     # entry hall->main hall
 (17.8,6.5,0.85,"room"),      # bath1->bed2
 (11.5,8.5,0.8,"room"),       # bath2->hall
 (10.8,14.2,0.8,"room"),      # storeroom->hall
]

# transform
def r2(p):
    return [round(p[0],2), round(p[1],2)]
walls_out = [{"path":[r2(to_world(*p)) for p in pts], "thickness":t} for pts,t in W]
labels_out = [{"at":r2(to_world(u,v)), "type":ty, **({} if un is None else {"unit":un})} for u,v,ty,un in labels]
doors_out = [{"at":r2(to_world(u,v)), "width":w, "kind":k} for u,v,w,k in doors]
layout = {"facade":FAC, "walls":walls_out, "labels":labels_out, "doors":doors_out}

# ---- estimate spaces in WORLD coords
fac_band = OUT.difference(OUT.buffer(-FAC, join_style=2))
inner = OUT.buffer(-FAC, join_style=2)
wallpolys = []
for w in walls_out:
    ls = LineString(w["path"])
    t = w["thickness"]
    wallpolys.append(ls.buffer(max(t/2, 0.001), cap_style=2, join_style=2))
wallunion = unary_union(wallpolys)
spaces_geom = inner.difference(wallunion).difference(CORE)
if isinstance(spaces_geom, Polygon):
    comps=[spaces_geom]
else:
    comps=list(spaces_geom.geoms)
print("num components", len(comps))
# assign labels
res=[]
for lab in labels_out:
    p=Point(lab["at"])
    found=None
    for c in comps:
        if c.contains(p):
            found=c; break
    if found is None:
        print("LABEL NOT IN SPACE", lab)
        res.append((lab,0,None)); continue
    res.append((lab, found.area, found))
# report
from collections import defaultdict
unit_area=defaultdict(float)
seen=set()
for lab,a,g in res:
    u=lab.get("unit")
    dup = g is not None and id(g) in seen
    print(f"{lab['type']:10s} unit={u} area={a:6.2f} at={lab['at']}{'  DUP!' if dup else ''}")
    if g is not None:
        if id(g) in seen:
            continue
        seen.add(id(g))
    if u is not None and lab['type']!='balcony':
        unit_area[u]+=a
print("UNIT NET AREAS:", dict(unit_area))
# coverage
claimed = unary_union([g for lab,a,g in res if g is not None])
cov = claimed.union(wallunion).union(CORE).union(fac_band)
print("coverage fraction", cov.intersection(OUT).area/OUT.area)
# unused
unused = OUT.difference(cov)
print("unused area", unused.area)

json.dump(layout, open("/home/agent/work/layout.json","w"))
print("wrote layout.json")
