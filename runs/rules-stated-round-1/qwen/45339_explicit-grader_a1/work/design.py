import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

outline = [[3.89,3.97],[4.87,4.35],[4.83,4.47],[4.59,5.08],[4.68,5.12],[6.23,5.73],[6.47,5.82],[5.7,7.77],[5.76,7.8],[5.99,7.89],[6.84,8.22],[7.07,8.31],[6.61,9.48],[6.28,10.33],[5.99,10.21],[5.85,10.16],[4.91,9.79],[4.72,10.27],[3.53,13.28],[1.89,12.63],[1.61,13.33],[0.0,17.42],[1.65,18.07],[1.59,18.2],[1.95,18.34],[6.46,20.12],[9.13,21.17],[9.36,21.26],[13.84,23.03],[14.07,23.12],[14.42,23.26],[15.7,20.01],[18.59,12.67],[18.59,12.66],[18.68,12.43],[18.73,12.32],[17.62,11.88],[17.59,11.87],[17.62,11.79],[17.73,11.5],[19.72,6.45],[19.82,6.21],[19.95,5.87],[18.21,5.18],[8.61,1.4],[8.61,1.39],[8.19,1.23],[6.97,0.74],[6.74,0.65],[6.38,0.51],[6.33,0.65],[5.98,0.51],[4.68,0.0],[3.22,3.7]]
core = [[6.62,10.64],[9.67,11.84],[10.59,9.51],[7.53,8.31],[7.49,8.42],[7.5,8.42]]
plate = Polygon(outline)
corep = Polygon(core)
print("plate area", plate.area, "core", corep.area)

th = math.radians(21.5)
c, s_ = math.cos(th), math.sin(th)
def to_global(p):
    x, y = p
    return (x*c - y*s_, x*s_ + y*c)
def to_local(p):
    x, y = p
    return (x*c + y*s_, -x*s_ + y*c)

# verify core local bounds
cl = [to_local(p) for p in core]
print("core local", [(round(a,3),round(b,3)) for a,b in cl])

FAC = 0.3
# walls in local coords: (name, [(s,t),...], thickness, end0_facade?, end1_facade?)
# facade ends given as approximate local points on outline; snapped to outline intersection pulled 0.03 inside
walls_local = [
    ("W1",  [(8.15,4.3),(21.94,4.3)], 0.15, True, True),
    ("W2",  [(13.415,6.7),(21.94,6.7)], 0.15, False, True),
    ("V3",  [(13.415,4.3),(13.415,11.5)], 0.15, False, False),
    ("CW",  [(9.97,4.3),(9.97,7.55)], 0.15, False, False),
    ("CN",  [(9.97,7.55),(13.415,7.55)], 0.15, False, False),
    ("V1",  [(12.5,-1.86),(12.5,0.6)], 0.12, True, False),
    ("VH",  [(14.0,0.6),(14.0,4.3)], 0.12, False, False),
    ("V1b", [(11.5,2.26),(11.5,4.3)], 0.12, False, False),
    ("V2",  [(16.5,-1.86),(16.5,4.3)], 0.12, True, False),
    ("H2",  [(12.5,0.6),(16.5,0.6)], 0.12, False, False),
    ("H3",  [(16.5,1.5),(20.71,1.5)], 0.12, False, True),
    ("H1",  [(6.13,2.26),(14.0,2.26)], 0.12, True, False),
    ("V4",  [(10.05,7.55),(10.05,10.3)], 0.12, False, False),
    ("H4",  [(8.15,7.31),(10.05,7.31)], 0.12, True, False),
    ("H5",  [(8.15,10.3),(10.05,10.3)], 0.12, True, False),
    ("BAR", [(6.39,11.5),(21.94,11.5)], 0.12, True, True),
    ("P1",  [(9.5,11.5),(9.5,16.35)], 0.12, False, True),
    ("P2",  [(12.6,11.5),(12.6,16.35)], 0.12, False, True),
    ("P3",  [(15.7,11.5),(15.7,16.35)], 0.12, False, True),
    ("P4",  [(18.8,11.5),(18.8,16.35)], 0.12, False, True),
    ("P5",  [(20.4,11.5),(20.4,16.35)], 0.12, False, True),
]

def snap_facade(p_local, other_local):
    # extend ray from other through p to outline, pull 0.03 inside
    p = to_global(p_local); o = to_global(other_local)
    d = (p[0]-o[0], p[1]-o[1]); L = math.hypot(*d); d = (d[0]/L, d[1]/L)
    far = (p[0]+d[0]*5, p[1]+d[1]*5)
    line = LineString([o, far])
    inter = line.intersection(plate.boundary)
    pts = []
    if inter.geom_type == 'Point': pts=[inter]
    elif inter.geom_type == 'MultiPoint': pts=list(inter.geoms)
    elif inter.geom_type in ('LineString','MultiLineString'):
        g = inter.geoms if inter.geom_type=='MultiLineString' else [inter]
        for gg in g: pts += [Point(cc) for cc in gg.coords]
    # choose farthest along direction
    best = max(pts, key=lambda q: (q.x-o[0])*d[0]+(q.y-o[1])*d[1])
    return (best.x - d[0]*0.03, best.y - d[1]*0.03)

walls = []
for name, pts, t, f0, f1 in walls_local:
    gp = [to_global(p) for p in pts]
    if f0: gp[0] = snap_facade(pts[0], pts[1])
    if f1: gp[-1] = snap_facade(pts[-1], pts[-2])
    walls.append({"path": [[round(x,2),round(y,2)] for x,y in gp], "thickness": t})

labels_local = [
    ((8.0,0.3),"living",0), ((14.0,-0.6),"kitchen",0), ((15.25,2.5),"corridor",0),
    ((18.5,0.0),"bedroom",0), ((18.5,3.0),"bedroom",0), ((9.8,3.4),"bathroom",0),
    ((12.7,3.4),"storeroom",0),
    ((18.0,9.0),"living",1), ((9.2,8.8),"kitchen",1), ((11.7,9.8),"corridor",1),
    ((8.0,14.0),"bedroom",1), ((11.0,14.0),"bedroom",1), ((14.2,14.0),"bedroom",1),
    ((17.2,14.0),"bedroom",1), ((19.6,14.0),"bathroom",1), ((21.15,14.0),"bathroom",1),
    ((17.5,5.5),"corridor",None),
]
labels = []
for p, ty, u in labels_local:
    g = to_global(p)
    lab = {"at":[round(g[0],2),round(g[1],2)], "type":ty}
    if u is not None: lab["unit"]=u
    labels.append(lab)

doors_local = [
    ((15.25,4.3),1.0,"entrance"), ((14.5,6.7),1.0,"entrance"),
    ((13.415,5.9),1.0,"room"), ((13.415,9.2),0.8,"room"), ((10.05,9.0),0.8,"room"),
    ((8.0,11.5),0.8,"room"), ((11.0,11.5),0.8,"room"), ((14.5,11.5),0.8,"room"),
    ((17.2,11.5),0.8,"room"), ((19.6,11.5),0.8,"room"), ((21.2,11.5),0.8,"room"),
    ((14.0,1.2),0.8,"room"), ((15.25,0.6),0.8,"room"), ((16.5,1.05),0.8,"room"),
    ((16.5,3.0),0.8,"room"), ((9.5,2.26),0.8,"room"), ((14.0,3.3),0.8,"room"),
]
doors = []
for p,w,k in doors_local:
    g = to_global(p)
    doors.append({"at":[round(g[0],2),round(g[1],2)],"width":w,"kind":k})

layout = {"facade":FAC, "walls":walls, "labels":labels, "doors":doors}
with open("layout.json","w") as f: json.dump(layout,f)

# ---- self check: rebuild rooms ----
inner = plate.buffer(-FAC, join_style=2)
wallpolys = [LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2) for w in walls]
used = inner.difference(corep)
for wp in wallpolys: used = used.difference(wp)
pieces = list(used.geoms) if used.geom_type=='MultiPolygon' else [used]
print("n pieces", len(pieces))
tot = {0:0.0, 1:0.0}
unlabeled = 0.0
for lab in labels:
    pt = Point(lab["at"])
    hits = [p for p in pieces if p.contains(pt)]
    if len(hits)!=1:
        print("LABEL PROBLEM", lab, len(hits)); continue
    a = hits[0].area
    u = lab.get("unit")
    print(f'{lab["type"]:10s} u={u} area={a:.2f}')
    if u is not None and lab["type"]!="balcony": tot[u]+=a
for p in pieces:
    if not any(p.contains(Point(l["at"])) for l in labels):
        unlabeled += p.area
        if p.area>0.05: print("unlabeled piece", round(p.area,3), p.centroid.coords[0])
print("unit nets", {k:round(v,2) for k,v in tot.items()}, "targets 77 / 115")
print("unlabeled total", round(unlabeled,2))
covered = plate.area - unlabeled
print("tiling approx", round(100*(plate.area-unlabeled)/plate.area,2))
