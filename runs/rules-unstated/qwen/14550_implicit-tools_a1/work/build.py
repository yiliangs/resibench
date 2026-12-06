import json
from shapely.geometry import Polygon, LineString, MultiLineString, Point
from shapely.ops import unary_union, split, polygonize
from shapely import get_parts

OUTLINE = [[0.97,0.63],[0.91,2.01],[0.75,2.0],[0.63,4.72],[0.42,9.65],[0.41,9.65],[0.26,13.18],[0.27,13.18],[0.25,13.56],[0.15,15.89],[0.13,16.33],[0.0,19.23],[0.23,19.24],[4.29,19.42],[4.56,19.43],[5.74,19.48],[6.03,19.49],[6.02,19.8],[5.97,20.89],[5.81,20.88],[5.79,21.38],[5.78,21.49],[6.09,21.5],[6.1,21.34],[12.07,21.6],[12.06,21.65],[12.26,21.66],[12.26,21.61],[18.22,21.87],[18.23,21.87],[18.22,22.03],[18.53,22.04],[18.53,21.92],[18.55,21.44],[18.39,21.43],[18.42,20.71],[18.45,20.03],[19.94,20.1],[20.27,20.11],[20.44,20.12],[24.29,20.29],[24.29,20.28],[24.49,20.29],[24.53,20.29],[24.95,10.65],[25.26,3.35],[25.27,3.07],[25.18,3.07],[25.11,3.06],[25.17,1.67],[25.34,1.68],[25.36,1.07],[25.15,1.06],[25.05,1.06],[25.04,1.22],[17.57,0.9],[17.57,0.85],[17.37,0.84],[17.36,0.89],[7.32,0.45],[6.81,0.43],[6.81,0.4],[6.69,0.39],[6.61,0.39],[6.6,0.42],[4.85,0.34],[1.15,0.18],[1.15,0.01],[0.92,0.0],[0.83,0.0],[0.83,0.07],[0.81,0.62]]
CORES = [
 [[9.81,14.1],[12.35,14.21],[12.48,11.1],[12.65,11.11],[16.91,11.29],[16.97,9.86],[10.25,9.57],[9.61,9.54],[9.62,9.3],[8.58,9.25],[8.51,10.93],[9.94,10.99],[9.94,11.07]],
 [[14.32,11.45],[12.72,11.38],[12.65,13.02],[14.25,13.09]],
]
FACADE = 0.3
plate = Polygon(OUTLINE)
cores = unary_union([Polygon(c) for c in CORES])

W = []  # (path, thickness)
def w(path, t=0.1):
    W.append((path, t))

# demising / corridor walls (0.15)
w([[7.0,6.8],[7.0,16.0]],0.15)          # D1 u0/u1 | u3/corridor
w([[7.6,0.0],[7.6,6.8]],0.15)           # u0|u3
w([[0.0,8.0],[7.0,8.0]],0.15)           # D2 u0|u1
w([[7.0,6.8],[18.3,6.8]],0.15)          # D3 u3|corridor
w([[18.3,4.4],[18.3,21.9]],0.15)        # D4 u2|corridor/u4 + u3 internal
w([[18.3,7.8],[25.4,7.8]],0.15)         # D5 u3|u2
w([[7.0,16.0],[18.3,16.0]],0.15)        # D6 corridor|u1 pocket/u4
w([[9.8,16.0],[9.8,19.4]],0.15)         # D7 u1 pocket|u4
w([[7.0,19.4],[9.8,19.4]],0.15)         # D8 u1 pocket|u4 west
w([[7.0,19.4],[7.0,21.6]],0.15)         # D9 u1 notch|u4 west

# ---- unit 0 (SW, 2.5r, 45) ----
w([[3.7,0.0],[3.7,8.0]])                # west column split
w([[0.0,4.6],[3.7,4.6]])                # bedroom|bath
w([[0.0,6.6],[3.7,6.6]])                # bath|store
w([[3.7,4.6],[5.2,4.6]])                # living|hall (door)
w([[5.2,4.6],[7.6,4.6]],0.0)            # living|kitchen open
w([[5.2,4.6],[5.2,6.9]])                # hall|kitchen (door)
w([[5.2,6.9],[7.0,6.9]])                # kitchen|vestibule
w([[5.2,6.9],[5.2,8.0]],0.0)            # hall|vestibule open

# ---- unit 1 (W, 3.5r, 78) ----
w([[0.0,11.6],[3.6,11.6]])              # bed1|passage (door)
w([[3.6,11.6],[5.4,11.6]])              # store|passage (door)
w([[5.4,11.6],[7.0,11.6]],0.0)          # hall|passage open
w([[3.6,8.0],[3.6,11.6]])               # bed1|bath/store
w([[3.6,10.4],[5.4,10.4]])              # bath|store
w([[5.4,8.0],[5.4,11.6]])               # bath/store|hall (doors)
w([[0.0,12.8],[3.6,12.8]])              # bed2|passage (door)
w([[3.6,12.8],[7.0,12.8]],0.0)          # kitchen|passage open
w([[3.6,12.8],[3.6,16.0]])              # bed2|kitchen
w([[0.0,16.0],[3.6,16.0]])              # bed2|living
w([[3.6,16.0],[7.0,16.0]],0.0)          # kitchen|living open

# ---- unit 4 (N, 2.5r, 46) ----
w([[9.8,18.1],[11.6,18.1]])             # hall|living (door)
w([[11.6,18.1],[13.6,18.1]])            # bath|living
w([[13.6,18.1],[15.4,18.1]],0.0)        # kitchen|living open
w([[15.4,18.1],[18.3,18.1]])            # store|bedroom
w([[11.6,16.0],[11.6,18.1]])            # hall|bath (door)
w([[13.6,16.0],[13.6,18.1]])            # bath|kitchen
w([[15.4,16.0],[15.4,21.9]])            # kitchen|store (door) / living|bedroom (door)

# ---- unit 2 (E, 3.5r, 72) ----
w([[19.5,10.0],[22.4,10.0]])            # bath|passage
w([[22.4,10.0],[25.4,10.0]])            # store|passage (door)
w([[20.3,7.8],[20.3,10.0]])             # hall|bath (door)
w([[22.4,7.8],[22.4,10.0]])             # bath|store
w([[19.5,11.2],[21.6,11.2]],0.0)        # kitchen|passage open
w([[21.6,11.2],[25.4,11.2]])            # bed1|passage (door)
w([[19.5,11.2],[19.5,14.6]],0.0)        # kitchen|passage open
w([[19.5,14.6],[19.5,16.8]])            # bed2|passage (door)
w([[21.6,11.2],[21.6,14.6]])            # kitchen|bed1
w([[19.5,14.6],[25.4,14.6]])            # kitchen/bed1|bed2
w([[18.3,16.8],[19.5,16.8]])            # passage|living (door)
w([[19.5,16.8],[25.4,16.8]])            # bed2|living

# ---- unit 3 (S, 4.5r, 101) ----
w([[8.2,4.4],[10.2,4.4]])               # living|hall (door at 9.2)
w([[8.2,4.4],[8.2,6.8]])                # living|hall
w([[10.2,4.4],[12.6,4.4]])              # bath south
w([[12.6,4.4],[14.8,4.4]])              # wc south (door from dining)
w([[14.8,4.4],[18.3,4.4]],0.0)          # kitchen|dining open
w([[12.6,0.0],[12.6,4.4]],0.0)          # living|dining open
w([[10.2,4.4],[10.2,6.8]])              # hall|bath (door at 5.0)
w([[12.6,4.4],[12.6,6.8]])              # bath|wc
w([[14.8,4.4],[14.8,6.8]])              # wc|kitchen
w([[17.7,0.0],[17.7,3.9]])              # dining|bed1 (u3 internal)
w([[17.7,3.9],[17.7,4.4]],0.0)          # dining|passage open
w([[17.7,3.9],[25.4,3.9]])              # bed1/bed2|passage (doors)
w([[21.0,0.0],[21.0,3.9]])              # bed1|bed2
w([[18.3,5.2],[25.4,5.2]])              # passage|store/bed3 (doors)
w([[20.6,5.2],[20.6,7.8]])              # store|bed3

L = []
def lab(x,y,t,u=None):
    d={"at":[x,y],"type":t}
    if u is not None: d["unit"]=u
    L.append(d)

# public corridor
lab(7.75,10.0,"corridor")
# u0
lab(5.5,2.3,"living",0); lab(6.4,5.7,"kitchen",0); lab(1.8,2.3,"bedroom",0)
lab(1.8,5.6,"bathroom",0); lab(1.8,7.3,"storeroom",0); lab(4.4,6.3,"corridor",0)
lab(6.1,7.45,"corridor",0)
# u1
lab(1.8,9.8,"bedroom",1); lab(4.5,9.2,"bathroom",1); lab(4.5,11.0,"storeroom",1)
lab(6.2,9.5,"corridor",1); lab(3.5,12.2,"corridor",1); lab(1.8,14.4,"bedroom",1)
lab(5.3,14.4,"kitchen",1); lab(3.0,17.7,"living",1)
# u4
lab(10.7,17.1,"corridor",4); lab(12.6,17.1,"bathroom",4); lab(14.5,17.1,"kitchen",4)
lab(16.8,17.1,"storeroom",4); lab(12.5,20.0,"living",4); lab(16.8,20.0,"bedroom",4)
# u2
lab(21.3,8.8,"bathroom",2); lab(23.6,8.8,"storeroom",2)
lab(18.9,13.0,"corridor",2); lab(23.2,12.9,"bedroom",2); lab(20.5,12.9,"kitchen",2)
lab(22.0,15.7,"bedroom",2); lab(21.5,18.5,"living",2)
# u3
lab(10.0,2.2,"living",3); lab(15.0,2.2,"dining",3); lab(16.5,5.6,"kitchen",3)
lab(11.4,5.6,"bathroom",3); lab(13.7,5.6,"bathroom",3); lab(9.2,5.6,"corridor",3)
lab(21.0,4.55,"corridor",3); lab(19.5,2.0,"bedroom",3)
lab(23.0,2.0,"bedroom",3); lab(22.7,6.4,"bedroom",3); lab(19.4,6.4,"storeroom",3)

D = []
def door(x,y,wd,kind):
    D.append({"at":[x,y],"width":wd,"kind":kind})
# entrances
door(7.0,7.45,0.95,"entrance")   # u0
door(7.0,9.0,0.95,"entrance")    # u1
door(11.0,16.0,0.95,"entrance")  # u4
door(18.3,8.8,0.95,"entrance")   # u2
door(9.0,6.8,0.95,"entrance")    # u3
# u0 rooms
door(3.7,3.4,0.8,"room"); door(3.7,5.6,0.7,"room"); door(3.7,7.3,0.7,"room")
door(4.4,4.6,0.85,"room"); door(5.2,5.7,0.8,"room")
# u1 rooms
door(2.0,11.6,0.8,"room"); door(4.5,11.6,0.7,"room"); door(5.4,9.2,0.7,"room")
door(2.0,12.8,0.8,"room")
# u4 rooms
door(10.7,18.1,0.85,"room"); door(11.6,17.1,0.7,"room"); door(15.4,17.1,0.7,"room")
door(15.4,19.8,0.8,"room")
# u2 rooms
door(20.3,8.8,0.7,"room"); door(23.6,10.0,0.7,"room"); door(23.5,11.2,0.8,"room")
door(19.5,15.7,0.8,"room"); door(18.9,16.8,0.85,"room")
# u3 rooms
door(9.2,4.4,0.9,"room"); door(10.2,5.0,0.7,"room"); door(13.7,4.4,0.7,"room")
door(19.5,3.9,0.8,"room"); door(23.0,3.9,0.8,"room")
door(22.5,5.2,0.8,"room"); door(19.4,5.2,0.7,"room")

# ---------- build & check ----------
inner = plate.buffer(-FACADE, join_style=2)
bands = []
zero_lines = []
for path,t in W:
    if t==0:
        zero_lines.append(LineString(path))
    else:
        bands.append(LineString(path).buffer(t/2, cap_style=2, join_style=2))
solid = unary_union(bands+[cores])
free = inner.difference(solid)
# polygonize using free-region boundaries plus zero-thickness wall lines
edges = unary_union([free.boundary] + zero_lines)
final = [p for p in get_parts(polygonize(edges)) if p.area>0.05
         and inner.covers(p.representative_point()) and not cores.covers(p.representative_point())]

labels=[]
for d in L:
    pt=Point(d["at"])
    hit=[i for i,p in enumerate(final) if p.covers(pt)]
    labels.append((d,hit))

print("plate",round(plate.area,2),"inner",round(inner.area,2))
used=set()
for d,hit in labels:
    if len(hit)!=1:
        print("LABEL PROBLEM",d,hit)
    else:
        i=hit[0]
        if i in used: print("DUPLICATE POLYGON",d)
        used.add(i)
        print(d.get("unit"),d["type"],round(final[i].area,2))
unused=[(round(p.area,2),round(p.centroid.x,2),round(p.centroid.y,2)) for i,p in enumerate(final) if i not in used]
print("UNUSED:",unused)
covered = inner.area - sum(p.area for i,p in enumerate(final) if i not in used)
total = covered + (plate.area-inner.area) + cores.area + unary_union(bands).intersection(plate).area - unary_union(bands).intersection(inner).area*0
# simpler: coverage = plate - unused - (parts of inner not in any space/wall/core)
lab_area=sum(final[i].area for i in used)
wall_in_inner=unary_union(bands).intersection(inner).area
print("labeled net",round(lab_area,2),"walls-in-inner",round(wall_in_inner,2),"cores",round(cores.area,2))
cov=(lab_area+wall_in_inner+cores.area+(plate.area-inner.area))/plate.area
print("coverage approx",round(cov,4))
# unit totals
tot={}
for d,hit in labels:
    if len(hit)==1 and d.get("unit") is not None:
        tot[d["unit"]]=tot.get(d["unit"],0)+final[hit[0]].area
print("unit nets",{k:round(v,1) for k,v in sorted(tot.items())})

# ---- door & connectivity checks ----
from shapely.geometry import box
import math
wall_lines=[(LineString(p),t) for p,t in W if t>0]
door_rects=[]
for d in D:
    pt=Point(d["at"])
    cands=[(ln,t) for ln,t in wall_lines if ln.distance(pt)<0.02]
    if not cands:
        print("DOOR NOT ON WALL",d); continue
    ln,t=min(cands,key=lambda c:c[0].distance(pt))
    # local direction
    segs=list(ln.coords)
    best=None
    for a,b in zip(segs,segs[1:]):
        ls=LineString([a,b])
        if ls.distance(pt)<0.02:
            best=(a,b); break
    a,b=best
    dx,dy=b[0]-a[0],b[1]-a[1]; seglen=math.hypot(dx,dy); dx,dy=dx/seglen,dy/seglen
    hw=d["width"]/2; ht=t/2+0.03
    corners=[(d["at"][0]+dx*hw-dy*ht,d["at"][1]+dy*hw+dx*ht),
             (d["at"][0]+dx*hw+dy*ht,d["at"][1]+dy*hw-dx*ht),
             (d["at"][0]-dx*hw+dy*ht,d["at"][1]-dy*hw-dx*ht),
             (d["at"][0]-dx*hw-dy*ht,d["at"][1]-dy*hw+dx*ht)]
    door_rects.append(Polygon(corners))
passable=unary_union([free]+[LineString(zl).buffer(0.02) for zl in zero_lines]+door_rects)
comps=[c for c in get_parts(passable) if c.area>0.1]
cellcomp={}
for i,p in enumerate(final):
    rp=p.representative_point()
    hit=[j for j,c in enumerate(comps) if c.covers(rp)]
    cellcomp[i]=hit[0] if len(hit)==1 else None
    if len(hit)!=1: print("CELL COMP PROBLEM",i,hit)
corridor_cells=[i for i,(d,h) in enumerate(labels) if len(h)==1 and d.get("unit") is None]
main=cellcomp[corridor_cells[0]]
bad=[(L[i],cellcomp[i]) for i in range(len(final)) if i in used and cellcomp[i]!=main]
print("DISCONNECTED:",bad)
print("components:",len(comps),"main area",round(comps[main].area,1))

json.dump({"facade":FACADE,
           "walls":[{"path":p,"thickness":t} for p,t in W],
           "labels":L,"doors":D}, open("layout.json","w"))
