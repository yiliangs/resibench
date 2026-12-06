import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from geom import outline, core, to_uv, to_xy

F = 0.30
T_DEM = 0.15
T_INT = 0.12

# spine (public gallery) edge faces, tuned to hit net targets
E0 = 15.78     # unit0 north-east edge (spine west face)
E1 = 20.05     # unit1 north-west edge (spine east face)
SW = E0 + T_DEM/2      # spine west wall centreline
SE = E1 - T_DEM/2      # spine east wall centreline
B0 = 14.90     # unit0 bath/store divider
H0 = 12.90     # unit0 hall-north east / bath west edge

walls=[]; labels=[]; doors=[]
def W(p,t=T_INT): walls.append((p,t))
def L(u,v,ty,un=None): labels.append((u,v,ty,un))
def D(u,v,w,k): doors.append((u,v,w,k))

# --- core / landing / spine ---
W([(15.335,-7.4),(15.335,-2.3)],T_DEM)      # unit0 east, flush core west
W([(18.075,-7.4),(18.075,-2.3)],T_DEM)      # unit1 west, flush core east
W([(15.335,-7.41),(18.075,-7.41)],0.10)     # seal core south sliver
W([(15.335,-4.235),(18.075,-4.235)],T_DEM)  # core north / landing south
W([(15.335,-2.3),(SW,-2.3)],T_DEM)          # landing north west seg
W([(18.075,-2.3),(SE,-2.3)],T_DEM)          # landing north east seg
W([(SW,-2.3),(SW,5.2)],T_DEM)               # spine west
W([(SE,-2.3),(SE,5.3)],T_DEM)               # spine east
D(16.7,-4.235,1.0,"room")                   # stair -> landing
L((SW+SE)/2,2.0,"corridor")

# --- unit 0 (west) ---
W([(11.3,-6.6),(11.3,-2.3)])                # living | kitchen/hall
W([(5.2,-2.3),(11.3,-2.3)])                 # living | bed2/arm
W([(11.3,-3.6),(15.335,-3.6)])              # kitchen | hall-south
W([(8.6,-2.3),(8.6,-1.3)])                  # arm west | bed2
W([(8.6,-1.3),(11.3,-1.3)])                 # arm | bed1
W([(H0,-1.3),(SW,-1.3)])                  # arm | bath/storeS
W([(8.6,-1.3),(8.6,3.7)])                   # bed2 | bed1
W([(11.3,-1.3),(11.3,5.2)])                 # bed1 | hall-north/storeB
W([(H0,-1.3),(H0,1.6)])                 # hall-north | bath/bed3
W([(H0,0.6),(SW,0.6)])                    # bath/storeS | bed3
W([(B0,-1.3),(B0,0.6)])                     # bath | storeS
W([(11.3,1.6),(H0,1.6)])                  # hall-north | storeB
W([(H0,1.6),(H0,5.2)])                  # storeB | bed3
L(8.3,-4.2,"living",0)
L(13.3,-4.9,"kitchen",0)
L(13.3,-2.9,"corridor",0)
L(7.0,1.0,"bedroom",0)
L(9.9,1.5,"bedroom",0)
L(14.5,3.0,"bedroom",0)
L(14.0,-0.3,"bathroom",0)
L((B0+E0)/2,-0.3,"storeroom",0)
L(12.2,3.5,"storeroom",0)
D(SW,-1.8,1.0,"entrance")
D(11.3,-2.95,0.8,"room")
D(13.3,-3.6,0.8,"room")
D(8.6,-1.8,0.8,"room")
D(9.9,-1.3,0.8,"room")
D(H0,-0.2,0.75,"room")
D((B0+E0)/2,-1.3,0.7,"room")
D(12.2,1.6,0.7,"room")
D(H0,1.1,0.8,"room")

# --- unit 1 (east) ---
W([(20.9,-6.6),(20.9,-2.3)])                # kitchen/hallS | living
W([(20.9,-2.3),(24.6,-2.3)])                # living | bath/store
W([(18.075,-3.6),(20.9,-3.6)])              # kitchen | hallS
W([(21.05,-2.3),(21.05,0.5)])               # hallN | bath
W([(22.9,-2.3),(22.9,0.5)])                 # bath | store
W([(24.6,-2.3),(24.6,0.5)])                 # store | living-ext
W([(SE,0.5),(26.8,0.5)])                    # beds south
W([(22.9,0.5),(22.9,5.2)])                  # bed1 | bed2
L(19.5,-4.9,"kitchen",1)
L(19.5,-2.9,"corridor",1)
L(23.7,-4.2,"living",1)
L(21.9,-1.0,"bathroom",1)
L(23.7,-1.0,"storeroom",1)
L((E1+22.9)/2,2.8,"bedroom",1)
L(24.7,2.8,"bedroom",1)
D(SE,-1.0,1.0,"entrance")
D(19.5,-3.6,0.8,"room")
D(20.9,-2.95,0.8,"room")
D(21.05,-1.0,0.75,"room")
D(24.6,-1.0,0.7,"room")
D((E1+21.05)/2,0.5,0.8,"room")
D(25.5,0.5,0.8,"room")

# ---------------- transform & emit ----------------
def r2(p): return [round(p[0],2),round(p[1],2)]
out={"facade":F,
 "walls":[{"path":[r2(to_xy(p)) for p in path],"thickness":t} for path,t in walls],
 "labels":[],"doors":[{"at":r2(to_xy((u,v))),"width":w,"kind":k} for u,v,w,k in doors]}
seen=set()
for u,v,ty,un in labels:
    key=(ty,un)
    if un==1 and ty=="corridor":
        if key in seen: continue
        seen.add(key)
    d={"at":r2(to_xy((u,v))),"type":ty}
    if un is not None: d["unit"]=un
    out["labels"].append(d)
with open("/home/agent/work/layout.json","w") as f: json.dump(out,f)

# ---------------- checker ----------------
plate=Polygon(outline); interior=plate.buffer(-F,join_style=2)
solids=[Polygon(core)]; zero=[]
for w in out["walls"]:
    ls=LineString(w["path"])
    if w["thickness"]>0: solids.append(ls.buffer(w["thickness"]/2,cap_style=2,join_style=2))
    else: zero.append(ls)
free=interior.difference(unary_union(solids))
polys=[]
for g in (free.geoms if free.geom_type=="MultiPolygon" else [free]):
    if g.area<1e-6: continue
    parts=[g]
    for zl in zero:
        nxt=[]
        for p in parts:
            nxt.extend(split(p,zl).geoms if p.intersects(zl) else [p])
        parts=nxt
    polys.extend(parts)
unit_area={}; unused=0.0; rooms={}
for p in polys:
    labs=[l for l in out["labels"] if p.contains(Point(l["at"]))]
    if len(labs)!=1:
        unused+=p.area
        if p.area>0.05: print(f"  UNUSED area={p.area:.3f} labs={[(l['type'],l.get('unit')) for l in labs]}")
        continue
    l=labs[0]; un=l.get("unit","public")
    unit_area[un]=unit_area.get(un,0)+p.area
    if un is not None: rooms.setdefault(un,[]).append(l["type"])
    print(f"  {l['type']:10s} unit={str(un):6s} area={p.area:7.2f}")
print("unit areas:",{k:round(v,2) for k,v in unit_area.items()},"targets 103/80")
print("unused:",round(unused,3))
for l in out["labels"]:
    pt=Point(l["at"])
    if not interior.contains(pt): print("LABEL IN FACADE:",l)
    for w in out["walls"]:
        if w["thickness"]>0 and LineString(w["path"]).distance(pt)<w["thickness"]/2: print("LABEL IN WALL:",l)
for d in out["doors"]:
    if not any(LineString(w["path"]).distance(Point(d["at"]))<0.02 for w in out["walls"]): print("DOOR NOT ON WALL:",d)
# room-count check
for un,rl in rooms.items():
    n=rl.count("living")+rl.count("bedroom")+0.5*rl.count("kitchen")
    print(f"unit {un}: rooms={n} types={sorted(rl)}")
