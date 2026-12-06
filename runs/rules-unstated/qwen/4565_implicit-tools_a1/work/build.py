import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize

th = math.atan(0.264)
C, S = math.cos(th), math.sin(th)
def L2XY(p):
    a, b = p
    a -= 2.4; b += 9.0
    return (round(C*a + S*b, 2), round(-S*a + C*b, 2))

OUT = [[3.63, 8.4], [3.57, 8.42], [3.57, 8.43], [2.14, 8.81], [0.15, 9.33], [0.13, 9.22], [0.0, 9.26], [0.42, 10.87], [0.31, 10.9], [1.72, 16.29], [1.9, 16.24], [2.01, 16.66], [2.36, 18.01], [2.18, 18.06], [2.32, 18.6], [3.44, 22.86], [3.67, 22.8], [3.68, 22.82], [4.75, 22.54], [9.85, 21.2], [11.42, 20.79], [20.51, 18.41], [20.63, 18.38], [20.82, 18.33], [21.72, 18.09], [21.95, 18.03], [22.82, 17.8], [31.01, 15.65], [34.96, 14.62], [38.74, 13.63], [38.74, 13.61], [38.97, 13.55], [37.91, 9.47], [37.71, 8.74], [37.54, 8.79], [37.07, 7.01], [37.25, 6.96], [36.79, 5.21], [35.84, 1.57], [35.71, 1.6], [35.29, 0.0], [35.16, 0.03], [35.19, 0.14], [34.23, 0.4], [31.8, 1.03], [31.79, 0.99], [31.72, 1.01], [31.73, 1.05], [21.3, 3.78], [21.3, 3.77], [21.23, 3.78], [21.24, 3.8], [18.08, 4.63], [17.72, 4.72], [17.72, 4.71], [17.65, 4.73], [17.66, 4.74], [16.27, 5.1], [14.15, 5.66], [14.14, 5.65], [14.11, 5.65], [14.08, 5.66], [14.08, 5.68], [3.64, 8.42]]
CORES = [[[16.42, 14.78], [15.54, 11.41], [14.13, 11.78], [14.48, 13.11], [14.28, 13.17], [9.04, 14.54], [9.57, 16.57], [13.05, 15.66]],
         [[24.59, 10.45], [24.25, 9.12], [22.84, 9.49], [23.72, 12.86], [30.56, 11.06], [30.03, 9.03], [24.73, 10.42], [24.73, 10.41]]]
PROG = {0:63,1:63,2:70,3:52,4:70,5:53}
outline = Polygon(OUT)
cores = [Polygon(c) for c in CORES]

FACADE = 0.30
DEM = 0.20      # demising / core walls
PART = 0.12     # internal partitions

# ---- walls in local coords: (path, thickness) ----
W = []
def wall(path, t=PART): W.append((path, t))

# ===== Unit boundaries (demising) =====
# Unit0 rect s0-7.42 t0-9.47 ; Unit3 s0-12.05 t9.47-14
wall([(0,9.47),(7.42,9.47)], DEM)          # u0/u3
wall([(7.42,0),(7.42,9.47)], DEM)          # u0 east (u1 + arm1)
# Unit3 south along arm1 (s7.42-12.05) core wall
wall([(7.42,9.47),(12.05,9.47)], DEM)
wall([(12.05,9.47),(12.05,14.0)], DEM)     # u3 east / corridor
# Unit1 boundary
wall([(7.42,7.37),(13.05,7.37)], DEM)      # u1 north along arm1
wall([(13.05,7.37),(13.05,6.0)], DEM)      # around flight1
wall([(13.05,6.0),(14.51,6.0)], DEM)
wall([(14.51,6.0),(14.51,7.37)], DEM)
wall([(14.51,7.37),(17.45,7.37)], DEM)     # u1 north / corridor mid
wall([(17.45,0),(17.45,7.37)], DEM)        # u1/u2
# Unit2 boundary
wall([(17.45,7.37),(22.05,7.37)], DEM)     # u2 north / corridor mid
wall([(22.05,7.37),(22.05,6.01)], DEM)     # around flight2
wall([(22.05,6.01),(23.52,6.01)], DEM)
wall([(23.52,6.01),(23.52,7.39)], DEM)
wall([(23.52,7.39),(28.0,7.39)], DEM)      # u2 north along arm2
wall([(28.0,0),(28.0,7.39)], DEM)          # u2/u4
# Unit4 rect s28-36.6 t0-9.5
wall([(28.0,7.39),(28.0,9.5)], DEM)        # u4 west along arm2
wall([(28.0,9.5),(36.6,9.5)], DEM)         # u4/u5
# Unit5 s24.65-36.6 t9.5-14
wall([(24.65,9.5),(29.13,9.5)], DEM)       # u5 south along arm2
wall([(24.65,9.5),(24.65,14.0)], DEM)      # u5 west / corridor
# corridor mid north edge is open to corridor north (no wall t9.5 s14.51-22.05)
# corridor north west/east ends already walled by u3/u5

# ===== Internal partitions =====
# Unit0
wall([(3.6,0),(3.6,5.8)])                 # bed2 | living/bath
wall([(0,5.8),(3.6,5.8)])                 # bed1/bed2
wall([(3.6,2.6),(5.4,2.6)])               # bath | living
wall([(5.4,0),(5.4,2.6)])                 # bath/kitchen
wall([(3.6,2.6),(3.6,9.47)])              # living east spine (bed1 side)
wall([(0,1.6),(3.6,1.6)])                 # store/bed2
wall([(5.4,2.6),(7.42,2.6)])              # kitchen top
wall([(6.2,8.0),(7.42,8.0)])              # hall
wall([(6.2,8.0),(6.2,9.47)])
# zero-thickness open plan: kitchen->living
wall([(5.4,0),(5.4,2.6)], 0)              # (already wall above; keep open kitchen via gap) -> remove dup later
# Unit3
wall([(3.4,9.47),(3.4,14.0)])             # bedroom | living
wall([(3.4,11.6),(5.6,11.6)])             # bath top
wall([(5.6,9.47),(5.6,11.6)])             # bath east
wall([(9.6,9.47),(9.6,14.0)], 0)          # kitchen open to living
wall([(6.4,9.47),(6.4,10.8)])             # hall
wall([(6.4,10.8),(7.8,10.8)])
wall([(7.8,9.47),(7.8,10.8)])
# Unit5
wall([(33.0,9.5),(33.0,14.0)])            # bedroom | living
wall([(30.6,9.5),(30.6,11.6)])            # bath
wall([(30.6,11.6),(32.6,11.6)])
wall([(32.6,9.5),(32.6,11.6)])
wall([(27.4,9.5),(27.4,14.0)], 0)         # kitchen open
wall([(25.8,9.5),(25.8,10.9)])            # hall
wall([(25.8,10.9),(27.2,10.9)])
wall([(27.2,9.5),(27.2,10.9)])
# Unit1
wall([(10.6,0),(10.6,3.6)])               # living | bed1
wall([(13.8,0),(13.8,3.6)])               # bed1 | bed2
wall([(10.6,3.6),(17.45,3.6)])            # bedrooms north / hall
wall([(10.6,3.6),(10.6,5.0)])
wall([(9.0,5.0),(17.45,5.0)])             # hall south spine
wall([(9.0,5.0),(9.0,7.37)])              # entry hall west
wall([(12.0,5.0),(12.0,7.37)])            # hall | kitchen
wall([(14.51,5.0),(14.51,6.0)])           # kitchen/bath (strip)
wall([(16.0,5.0),(16.0,7.37)])            # bath | store
# Unit2  (s17.45-28 t0-7.39, notch flight2)
wall([(21.0,0),(21.0,3.6)])               # living | bed1
wall([(24.2,0),(24.2,3.6)])               # bed1 | bed2
wall([(21.0,3.6),(28.0,3.6)])             # bedrooms north / hall
wall([(21.0,3.6),(21.0,5.0)])
wall([(19.4,5.0),(28.0,5.0)])             # hall spine
wall([(19.4,5.0),(19.4,7.37)])            # entry hall
wall([(22.05,5.0),(22.05,6.01)])          # kitchen/bath strip
wall([(25.6,5.0),(25.6,7.39)])            # bath | store
# Unit4 (s28-36.6 t0-9.5)
wall([(31.6,0),(31.6,4.4)])               # bed1 | bed2
wall([(28.0,4.4),(31.6,4.4)])
wall([(31.6,4.4),(33.4,4.4)])             # bed2 north
wall([(33.4,0),(33.4,4.4)])               # bed2 | bath
wall([(33.4,4.4),(36.6,4.4)])
wall([(33.4,2.2),(36.6,2.2)])             # bath/store
wall([(31.6,4.4),(31.6,9.5)])             # living east spine
wall([(28.0,6.6),(31.6,6.6)])             # kitchen
wall([(30.0,6.6),(30.0,9.5)])             # hall
wall([(30.0,7.8),(31.6,7.8)])

# ---- labels (local) ----
LAB = []
def lab(p, t, u=None): LAB.append((p, t, u))
# unit0
lab((1.8,7.6),'bedroom',0); lab((1.8,3.7),'bedroom',0); lab((1.8,0.8),'storeroom',0)
lab((4.5,1.3),'bathroom',0); lab((6.4,1.3),'kitchen',0)
lab((5.0,5.5),'living',0); lab((6.8,8.7),'corridor',0)
# unit3
lab((1.7,11.7),'bedroom',3); lab((4.5,10.5),'bathroom',3)
lab((6.5,12.5),'living',3); lab((10.8,11.7),'kitchen',3); lab((7.1,10.1),'corridor',3)
# unit5
lab((34.8,11.7),'bedroom',5); lab((31.6,10.5),'bathroom',5)
lab((30.0,12.5),'living',5); lab((26.0,12.0),'kitchen',5); lab((26.5,10.2),'corridor',5)
# unit1
lab((9.0,2.5),'living',1); lab((12.2,1.8),'bedroom',1); lab((15.6,1.8),'bedroom',1)
lab((12.5,6.2),'kitchen',1); lab((15.2,6.2),'bathroom',1); lab((16.7,6.2),'storeroom',1)
lab((9.8,6.2),'corridor',1)
# unit2
lab((19.2,2.5),'living',2); lab((22.6,1.8),'bedroom',2); lab((26.0,1.8),'bedroom',2)
lab((22.8,6.2),'kitchen',2); lab((24.8,6.2),'bathroom',2); lab((26.8,6.2),'storeroom',2)
lab((20.2,6.2),'corridor',2)
# unit4
lab((29.8,2.2),'bedroom',4); lab((32.5,2.2),'bedroom',4)
lab((35.0,1.1),'storeroom',4); lab((35.0,3.3),'bathroom',4)
lab((29.8,7.8),'living',4); lab((29.0,5.5),'kitchen',4); lab((30.8,8.6),'corridor',4)
# public corridor
lab((18.3,11.7),'corridor')

# ---- doors (local) ----
DOORS = []
def door(p, w, k): DOORS.append((p, w, k))
# entrances
door((7.42,8.4),0.95,'entrance')   # u0
door((10.0,7.37),0.95,'entrance')  # u1
door((25.8,7.39),0.95,'entrance')  # u2
door((8.4,9.47),0.95,'entrance')   # u3
door((28.0,8.45),0.95,'entrance')  # u4
door((26.5,9.5),0.95,'entrance')   # u5
# room doors unit0
door((3.6,7.2),0.8,'room'); door((3.6,4.8),0.8,'room'); door((1.8,1.6),0.7,'room')
door((4.5,2.6),0.7,'room'); door((6.4,2.6),0.8,'room'); door((5.0,6.5),0.9,'room')
door((6.2,8.7),0.8,'room')
# unit3
door((3.4,11.7),0.8,'room'); door((4.5,11.6),0.7,'room'); door((7.1,10.8),0.8,'room')
# unit5
door((33.0,11.7),0.8,'room'); door((31.6,11.6),0.7,'room'); door((26.5,10.9),0.8,'room')
# unit1
door((12.2,3.6),0.8,'room'); door((15.6,3.6),0.8,'room'); door((9.8,5.0),0.9,'room')
door((12.5,5.0),0.8,'room'); door((15.2,5.0),0.7,'room'); door((16.7,5.0),0.7,'room')
# unit2
door((22.6,3.6),0.8,'room'); door((26.0,3.6),0.8,'room'); door((20.2,5.0),0.9,'room')
door((22.8,5.0),0.8,'room'); door((24.8,5.0),0.7,'room'); door((26.8,5.0),0.7,'room')
# unit4
door((29.8,4.4),0.8,'room'); door((32.5,4.4),0.8,'room'); door((35.0,2.2),0.7,'room')
door((35.0,4.4),0.7,'room'); door((29.8,6.6),0.9,'room'); door((30.8,7.8),0.8,'room')

# ---- build & check ----
facade_band = outline.difference(outline.buffer(-FACADE))
wall_polys = []
for path, t in W:
    if t <= 0: continue
    ls = LineString([L2XY(p) for p in path])
    wall_polys.append(ls.buffer(t/2, cap_style=2, join_style=2))
walls_u = unary_union(wall_polys)
cores_u = unary_union(cores)
blocked = unary_union([facade_band, walls_u, cores_u])
free = outline.difference(blocked)
faces = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 0.05]

# assign labels to faces
def face_at(pt):
    p = Point(L2XY(pt))
    for f in faces:
        if f.contains(p): return f
    return None

net = {u:0.0 for u in PROG}
face_info = []
for pt, t, u in LAB:
    f = face_at(pt)
    if f is None:
        print('LABEL NOT IN FACE:', pt, t, u); continue
    a = f.area
    face_info.append((t,u,a))
    if u is not None: net[u] += a

print('=== net areas ===')
for u in PROG:
    print(f'unit {u}: net {net[u]:.1f}  target {PROG[u]}  dev {100*(net[u]-PROG[u])/PROG[u]:+.1f}%')
cor = sum(a for t,u,a in face_info if t=='corridor' and u is None)
print('public corridor area', round(cor,1))
covered = unary_union([walls_u, cores_u, facade_band] + [face_at(pt) for pt,t,u in LAB if face_at(pt)]).area
print('coverage %', round(100*covered/outline.area,2))
print('num faces', len(faces), 'num labels', len(LAB))
# unlabeled faces
lab_faces = set(id(face_at(pt)) for pt,t,u in LAB)
for f in faces:
    if id(f) not in lab_faces:
        print('UNLABELED face area', round(f.area,2), 'centroid', f.centroid.coords[0])
