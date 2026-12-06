import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

OUT = [[1.59,9.59],[1.49,10.4],[1.51,10.41],[0.52,18.38],[0.49,18.37],[0.39,19.17],[0.36,19.41],[0.4,19.41],[0.4,19.42],[0.02,22.47],[0.53,22.54],[0.03,26.55],[0.0,26.83],[0.17,26.85],[0.31,26.87],[0.32,26.83],[8.37,27.78],[9.51,27.92],[9.52,27.92],[9.56,27.93],[10.26,28.02],[10.26,28.01],[11.21,28.13],[11.79,28.2],[12.05,28.23],[12.23,28.25],[12.74,24.1],[13.96,14.11],[13.97,14.04],[14.02,13.68],[14.51,13.74],[14.54,13.49],[14.08,13.43],[14.35,11.22],[14.51,11.24],[14.78,11.27],[14.81,11.02],[14.32,10.96],[15.46,1.73],[15.49,1.44],[10.12,0.8],[3.9,0.07],[3.65,0.04],[3.31,0.0],[2.78,4.31],[2.27,4.25],[2.01,6.38],[1.61,9.59]]
poly = Polygon(OUT)
TH = math.radians(7.0)
C, S = math.cos(TH), math.sin(TH)
OX, OY = 3.31, 0.0

def xy(u, v):
    return (OX + u*C - v*S, OY + u*S + v*C)

def clip_end(p_end, p_ref):
    # line through p_ref and p_end, extended both ways; pick boundary crossing nearest p_end
    dx, dy = p_end[0]-p_ref[0], p_end[1]-p_ref[1]
    L = math.hypot(dx, dy)
    dx, dy = dx/L, dy/L
    a = (p_ref[0]-dx*5, p_ref[1]-dy*5)
    b = (p_end[0]+dx*5, p_end[1]+dy*5)
    inter = LineString([a, b]).intersection(poly.boundary)
    if inter.is_empty:
        return p_end
    if inter.geom_type == 'Point':
        return (inter.x, inter.y)
    pts = [(p.x, p.y) for p in inter.geoms]
    return min(pts, key=lambda q: (q[0]-p_end[0])**2+(q[1]-p_end[1])**2)

walls_uv = []
def W(pts, t=0.15, clip_first=False, clip_last=False):
    walls_uv.append((pts, t, clip_first, clip_last))

# global / demising
W([(-0.7,9.40),(9.0,9.40)], 0.2, clip_first=True)
W([(7.30,9.40),(7.30,9.70),(12.15,9.70)], 0.2, clip_last=True)
W([(7.30,9.70),(7.30,17.6)], 0.2)
W([(-0.7,17.6),(12.15,17.6)], 0.3, clip_first=True, clip_last=True)
W([(7.30,15.5),(8.58,15.5)], 0.15)
W([(8.58,12.27),(8.58,16.3)], 0.15)
W([(10.0,12.27),(10.0,16.3)], 0.15)
W([(8.58,16.3),(10.0,16.3)], 0.15)
W([(10.0,12.30),(12.15,12.30)], 0.15, clip_last=True)
W([(10.0,15.0),(12.15,15.0)], 0.15, clip_last=True)
W([(11.6,15.0),(11.6,17.6)], 0.15)
W([(8.3,16.3),(8.58,16.3)], 0.15)
W([(8.3,16.3),(8.3,17.6)], 0.15)
# south unit 0
W([(3.6,-0.2),(3.6,9.40)], 0.15, clip_first=True)
W([(-0.7,5.3),(3.6,5.3)], 0.15, clip_first=True)
W([(3.6,4.2),(6.6,4.2)], 0.15)
W([(3.6,6.6),(6.6,6.6)], 0.15)
W([(6.6,-0.2),(6.6,7.0)], 0.15, clip_first=True)
W([(6.5,7.0),(9.1,7.0)], 0.0)
W([(9.0,7.0),(9.0,9.40)], 0.15)
W([(2.0,7.6),(2.0,9.40)], 0.15)
W([(2.0,7.6),(3.6,7.6)], 0.15)
W([(6.6,7.0),(6.6,9.40)], 0.15)
# middle unit 2
W([(5.55,9.95),(5.55,12.1)], 0.15)
W([(3.75,9.3),(3.75,12.2)], 0.0)
W([(3.75,12.1),(3.75,13.7)], 0.15)
W([(3.75,13.7),(3.75,17.6)], 0.15)
W([(-0.7,13.7),(3.75,13.7)], 0.15, clip_first=True)
W([(3.75,12.1),(5.55,12.1)], 0.15)
W([(5.40,13.7),(5.40,17.6)], 0.15)
W([(3.75,13.7),(7.30,13.7)], 0.15)
W([(5.55,9.40),(5.55,9.95),(6.30,9.95),(6.30,9.40)], 0.15)
# north unit 1
W([(2.5,17.6),(2.5,21.6)], 0.2)
W([(2.5,19.8),(7.4,19.8)], 0.2)
W([(5.55,17.6),(5.55,19.8)], 0.2)
W([(7.4,17.6),(7.4,22.8)], 0.2)
W([(7.4,22.8),(7.4,27.2)], 0.2, clip_last=True)
W([(2.5,21.6),(7.4,21.6)], 0.2)
W([(-0.7,21.6),(2.5,21.6)], 0.2, clip_first=True)
W([(0.225,21.6),(0.225,22.71)], 0.15)
W([(3.6,21.6),(3.6,27.2)], 0.2, clip_last=True)
W([(7.3,22.8),(9.9,22.8)], 0.0)
W([(9.8,22.8),(9.8,27.2)], 0.2, clip_last=True)
W([(9.8,22.8),(12.15,22.8)], 0.2, clip_last=True)
W([(5.5,21.6),(5.5,22.85),(7.4,22.85)], 0.15)

labels_uv = [
 (1.6,2.6,'bedroom',0),(1.0,6.2,'bedroom',0),(5.1,2.2,'bedroom',0),
 (5.1,5.4,'corridor',0),(5.1,8.0,'bathroom',0),(9.3,3.6,'living',0),
 (7.8,8.2,'kitchen',0),(2.8,8.5,'bathroom',0),
 (1.8,11.2,'living',2),(4.65,10.6,'kitchen',2),(1.8,15.7,'bedroom',2),
 (6.4,10.9,'corridor',2),(6.4,15.7,'bathroom',2),(4.55,15.7,'storeroom',2),
 (1.2,19.5,'bedroom',1),(1.8,24.2,'bedroom',1),(5.7,24.5,'bedroom',1),
 (9.7,20.2,'living',1),(8.6,24.8,'kitchen',1),(10.9,24.8,'bathroom',1),
 (4.2,18.7,'bathroom',1),(6.5,18.7,'storeroom',1),(5.0,20.7,'corridor',1),
 (11.0,13.5,'storeroom',1),(10.8,15.7,'corridor',1),
 (9.3,13.5,'corridor',None),
]
doors_uv = [
 (11.4,9.70,1.0,'entrance'),(7.30,10.8,1.0,'entrance'),(9.1,16.3,1.0,'entrance'),
 (3.6,4.75,0.9,'room'),(3.6,6.0,0.9,'room'),(5.0,4.2,0.9,'room'),(4.5,6.6,0.9,'room'),
 (6.6,5.5,0.9,'room'),(9.0,8.5,0.9,'room'),(2.8,7.6,0.9,'room'),
 (5.55,10.9,0.9,'room'),(3.75,12.8,0.9,'room'),(2.0,13.7,0.9,'room'),
 (4.55,13.7,0.9,'room'),(6.4,13.7,0.9,'room'),
 (10.8,15.0,0.9,'room'),(11.0,17.6,0.9,'room'),
 (2.5,20.7,0.9,'room'),(4.2,19.8,0.9,'room'),(6.5,19.8,0.9,'room'),
 (7.4,20.7,0.9,'room'),(3.04,21.6,0.9,'room'),(4.5,21.6,0.9,'room'),
 (11.0,22.8,0.9,'room'),
]

walls = []
for pts, t, cf, cl in walls_uv:
    p = [xy(u,v) for u,v in pts]
    if cf: p[0] = clip_end(p[0], p[1])
    if cl: p[-1] = clip_end(p[-1], p[-2])
    walls.append({"path": [[round(x,2),round(y,2)] for x,y in p], "thickness": t})

labels = []
for u,v,typ,un in labels_uv:
    x,y = xy(u,v)
    d = {"at":[round(x,2),round(y,2)],"type":typ}
    if un is not None: d["unit"]=un
    labels.append(d)
doors = []
for u,v,w,k in doors_uv:
    x,y = xy(u,v)
    doors.append({"at":[round(x,2),round(y,2)],"width":w,"kind":k})

out = {"facade":0.3,"walls":walls,"labels":labels,"doors":doors}
with open('/home/agent/work/layout.json','w') as f:
    json.dump(out,f)

# ---- self-check: approximate room areas in uv space ----
facade = 0.3
inner = poly.buffer(-facade)
bands = []
for pts,t,cf,cl in walls_uv:
    if t>0:
        p=[xy(u,v) for u,v in pts]
        if cf: p[0]=clip_end(p[0],p[1])
        if cl: p[-1]=clip_end(p[-1],p[-2])
        bands.append(LineString(p).buffer(t/2, cap_style=2))
cores = [Polygon([[8.3,10.28],[8.31,10.18],[7.74,10.11],[7.72,10.21]]),
         Polygon([[6.14,23.15],[6.13,23.26],[6.69,23.32],[6.7,23.22]]),
         Polygon([[8.31,10.57],[8.32,10.47],[7.66,10.39],[7.65,10.48]])]
stair = Polygon([[9.38,10.6],[8.65,16.23],[9.9,16.38],[10.29,13.22],[10.28,13.22],[10.3,13.05],[13.7,13.47],[13.7,13.46],[13.82,13.48],[14.1,11.19],[14.09,11.19],[14.1,11.1],[14.04,11.09],[14.03,11.12],[9.39,10.55]])
blocked = unary_union(bands+cores+[stair])
free = inner.difference(blocked)
from shapely.ops import split
from shapely.geometry import MultiLineString
zlines = []
for pts,t,cf,cl in walls_uv:
    if t==0:
        p=[xy(u,v) for u,v in pts]
        zlines.append(LineString(p))
if zlines:
    free = free.difference(unary_union([l.buffer(0.002) for l in zlines]))
rooms = list(free.geoms) if free.geom_type in ('MultiPolygon','GeometryCollection') else [free]
rooms = [r for r in rooms if r.geom_type=='Polygon']
tot = {}
for lab in labels_uv:
    pt = Point(xy(lab[0],lab[1]))
    hit = [r for r in rooms if r.contains(pt)]
    if not hit:
        print("LABEL NOT IN ROOM:", lab); continue
    r = max(hit,key=lambda r:r.area)
    key=(lab[2],lab[3])
    tot.setdefault(key,0)
    tot[key]+=r.area
print("room areas by label:")
for lab in labels_uv:
    pt=Point(xy(lab[0],lab[1]))
    hit=[r for r in rooms if r.contains(pt)]
    if hit:
        r=max(hit,key=lambda r:r.area)
        print(f"  {lab[2]:10s} unit={lab[3]} at uv({lab[0]},{lab[1]}) area={r.area:.2f}")
units={}
for (typ,un),a in tot.items():
    if un is not None and typ!='balcony':
        units[un]=units.get(un,0)+a
print("unit nets:", {k:round(v,1) for k,v in units.items()})
print("free total:", round(free.area,1), "outline:", round(poly.area,1))
covered = poly.area - free.area + sum(r.area for r in rooms if not any(Point(xy(l[0],l[1])).within(r) for l in labels_uv))
print("unlabeled free:", round(free.area - sum(max([r for r in rooms if r.contains(Point(xy(l[0],l[1])))],key=lambda r:r.area).area for l in labels_uv if any(r.contains(Point(xy(l[0],l[1]))) for r in rooms)),2))
