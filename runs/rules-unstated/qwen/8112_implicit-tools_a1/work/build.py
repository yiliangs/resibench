import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely import affinity

OUT = [[1.73,10.64],[1.87,10.82],[3.65,13.21],[5.32,12.21],[9.42,17.69],[9.98,18.45],[8.53,19.79],[10.43,22.32],[10.88,22.52],[12.14,24.6],[12.48,25.07],[12.9,24.82],[14.1,24.1],[14.74,24.95],[18.83,30.42],[18.82,30.42],[17.34,31.69],[19.13,34.08],[19.2,34.18],[20.97,36.54],[22.62,35.55],[22.86,35.87],[31.7,29.26],[31.71,29.27],[31.97,29.08],[29.5,25.78],[29.25,25.97],[29.24,25.97],[29.14,26.05],[28.79,26.32],[26.25,22.92],[24.79,20.97],[20.83,15.68],[20.43,15.13],[16.01,9.21],[15.02,7.89],[14.58,7.3],[12.01,3.87],[12.73,3.34],[12.59,3.16],[12.6,3.14],[10.45,0.26],[10.44,0.26],[10.25,0.0],[3.64,4.95],[1.48,6.56],[1.47,6.55],[1.22,6.73],[1.42,7.0],[0.96,7.43],[0.0,8.32]]
CORES = [[[11.09,11.76],[15.21,8.68],[13.87,6.89],[9.75,9.97]],
         [[25.08,21.89],[20.93,24.99],[22.3,26.82],[26.45,23.71]]]
TARGET = {0:54,1:45,2:53,3:54,4:53,5:44}
F = 0.45  # facade thickness

def xy(s,w): return (0.6*s-0.8*w, 0.8*s+0.6*w)
def sw(p): return (0.6*p[0]+0.8*p[1], -0.8*p[0]+0.6*p[1])

# walls in (s,w): (list of (s,w) pts, thickness)
W = []
def wline(s1,w1,s2,w2,t): W.append(([(s1,w1),(s2,w2)],t))
def wpath(pts,t): W.append((pts,t))

# --- demising / corridor walls (0.2) ---
wline(6.15,-0.62,21.0,-0.62,0.2)
wline(23.1,-0.62,25.6,-0.62,0.2)
wline(27.45,-0.62,42.4,-0.62,0.2)
# core0 south edge (exact) + U1/C1 wall
wpath([sw(CORES[0][3]),sw(CORES[0][2])],0.2)
wline(13.83,-1.82,13.83,-0.62,0.2)
# core0 north edge (exact) + U3/c wall
wpath([sw(CORES[0][0]),sw(CORES[0][1])],0.2)
wline(16.066,-2.7,16.066,-1.82,0.2)
wline(16.066,-2.7,21.0,-2.7,0.2)
wline(21.0,-2.7,21.0,-0.62,0.2)
wline(23.1,-7.2,23.1,-0.62,0.2)
wline(25.6,-0.62,25.6,5.0,0.2)
wline(27.45,-3.0,27.45,-0.62,0.2)
wline(27.45,-3.0,32.555,-3.0,0.2)
# core1 south edge + U4/C2 wall
wpath([sw(CORES[1][0]),sw(CORES[1][1])],0.2)
wline(32.555,-3.0,32.555,-1.75,0.2)
# core1 north edge + U5/C2 wall
wpath([sw(CORES[1][2]),sw(CORES[1][3])],0.2)
wline(34.837,-1.75,34.837,-0.62,0.2)
wline(20.5,-0.62,20.5,3.05,0.2)
wline(28.1,-0.62,28.1,2.85,0.2)

# --- internal walls (0.1) ---
# U0
wline(11.1,-0.62,11.1,1.4,0.1)
wline(11.1,1.45,12.65,1.45,0.1)
wline(12.65,0.95,12.65,2.9,0.1)
wline(12.65,0.95,16.55,0.95,0.1)
wline(15.25,0.95,15.25,2.9,0.1)
wline(16.55,-0.62,16.55,2.9,0.1)
# U1
wline(6.15,-4.55,9.55,-4.55,0.1)
wline(9.55,-4.55,9.55,-0.62,0.1)
wline(9.55,-2.4,13.83,-2.4,0.1)
wline(11.65,-2.4,11.65,-0.62,0.1)
# U3
wline(16.066,-4.35,18.05,-4.35,0.1)
wline(18.05,-7.2,18.05,-2.7,0.1)
wline(21.0,-1.82,23.1,-1.82,0.1)
wline(20.5,1.55,25.6,1.55,0.1)
wline(23.55,-0.62,23.55,1.55,0.1)
# U4
wline(23.1,-4.55,25.45,-4.55,0.1)
wline(25.45,-7.2,25.45,-1.82,0.1)
wline(25.45,-1.82,27.45,-1.82,0.1)
wline(28.65,-7.2,28.65,-3.0,0.1)
wline(25.6,0.95,28.1,0.95,0.1)
# U2
wline(31.4,-0.62,31.4,2.9,0.1)
wline(31.4,0.95,35.9,0.95,0.1)
wline(33.95,0.95,33.95,2.9,0.1)
wline(35.9,0.95,35.9,5.1,0.1)
wline(35.9,1.45,38.9,1.45,0.1)
wline(38.9,-0.62,38.9,1.45,0.1)
# U5
wline(39.15,-4.55,42.4,-4.55,0.1)
wline(39.15,-4.55,39.15,-0.62,0.1)
wline(34.837,-2.4,39.15,-2.4,0.1)
wline(37.05,-2.4,37.05,-0.62,0.1)

# --- open-plan zero-thickness lines ---
wline(11.1,1.4,11.1,4.95,0.0)   # U0 living/kitchen
wline(9.55,-7.95,9.55,-4.55,0.0) # U1 living/kitchen
wline(38.9,1.45,38.9,5.1,0.0)  # U2 living/kitchen
wline(39.15,-7.95,39.15,-4.55,0.0)# U5 living/kitchen

# labels (s,w,type,unit)
L = [
 (18.0,-1.3,'corridor',None),
 (30.5,-1.3,'corridor',None),
 # U0
 (8.6,2.0,'living',0),(13.6,0.2,'corridor',0),(11.65,3.0,'kitchen',0),
 (14.1,1.85,'bathroom',0),(15.9,1.85,'storeroom',0),(18.7,1.1,'bedroom',0),
 # U1
 (8.0,-2.6,'bedroom',1),(8.0,-6.2,'kitchen',1),(12.0,-5.0,'living',1),
 (10.6,-1.66,'bathroom',1),(12.7,-1.66,'corridor',1),
 # U3
 (17.1,-3.4,'corridor',3),(17.1,-5.65,'kitchen',3),(20.5,-4.7,'living',3),
 (22.2,0.5,'corridor',3),(23.3,3.1,'bedroom',3),(24.55,0.5,'bathroom',3),
 # U4
 (24.3,-5.75,'bathroom',4),(25.3,-1.22,'corridor',4),(27.0,-4.4,'bedroom',4),
 (30.5,-4.7,'living',4),(26.6,3.1,'kitchen',4),
 # U2
 (29.6,1.1,'bedroom',2),(34.7,0.2,'corridor',2),(32.8,1.87,'bathroom',2),
 (34.65,1.87,'storeroom',2),(36.85,3.1,'kitchen',2),(39.7,2.1,'living',2),
 # U5
 (36.0,-1.66,'corridor',5),(38.1,-1.66,'bathroom',5),(36.5,-5.0,'living',5),
 (40.6,-6.2,'kitchen',5),(40.6,-2.6,'bedroom',5),
]

# doors (s,w,width,kind)
D = [
 (14.5,-0.62,0.9,'entrance'),(13.83,-1.2,0.9,'entrance'),(16.066,-3.4,0.9,'entrance'),
 (31.5,-3.0,0.9,'entrance'),(33.7,-0.62,0.9,'entrance'),(34.837,-1.2,0.9,'entrance'),
 (11.1,0.2,0.85,'room'),(11.6,1.45,0.85,'room'),(14.1,0.95,0.75,'room'),
 (15.9,0.95,0.75,'room'),(16.55,0.2,0.85,'room'),
 (9.55,-2.5,0.85,'room'),(11.65,-1.66,0.75,'room'),(12.7,-2.4,0.85,'room'),
 (17.1,-4.35,0.85,'room'),(18.05,-3.4,0.85,'room'),(22.2,-1.82,0.85,'room'),
 (22.3,1.55,0.85,'room'),(23.55,0.5,0.75,'room'),
 (24.3,-4.55,0.75,'room'),(26.5,-1.82,0.85,'room'),(28.65,-4.5,0.85,'room'),
 (26.6,0.95,0.85,'room'),
 (31.4,0.2,0.85,'room'),(32.8,0.95,0.75,'room'),(34.9,0.95,0.75,'room'),
 (36.85,1.45,0.85,'room'),(38.9,0.2,0.85,'room'),
 (37.05,-1.66,0.75,'room'),(39.15,-2.5,0.85,'room'),(36.0,-2.4,0.85,'room'),
]

outline = Polygon(OUT)
facade_band = outline.difference(outline.buffer(-F, join_style=2))
core_polys = [Polygon(c) for c in CORES]

# build wall bands and centerline arrangement
bands = []
lines = []
for pts,t in W:
    ls = LineString([xy(s,w) for s,w in pts])
    lines.append(ls)
    if t>0: bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
wall_union = unary_union(bands)

from shapely.ops import split
obstacles = unary_union([facade_band, wall_union] + core_polys)
free = outline.difference(obstacles)
zero_lines = [ls for ls,(pts,t) in zip(lines,W) if t==0]
pieces = [free]
for zl in zero_lines:
    nxt = []
    for p in pieces:
        try:
            nxt.extend(split(p, zl).geoms)
        except Exception:
            nxt.append(p)
    pieces = nxt
faces = []
for p in pieces:
    for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
        if g.area>1e-6: faces.append(g)

def net_area(f):
    return f.area

# assign labels
report = []
unit_net = {i:0.0 for i in range(6)}
unlabeled = 0.0
used_labels = set()
for f in faces:
    hits = [i for i,(s,w,t,u) in enumerate(L) if f.contains(Point(xy(s,w)))]
    if len(hits)==1:
        i = hits[0]; s,w,t,u = L[i]; used_labels.add(i)
        na = net_area(f)
        report.append((t,u,round(na,2)))
        if u is not None: unit_net[u]+=na
    elif len(hits)==0:
        na = net_area(f)
        unlabeled += na
        if na>0.05:
            c=f.representative_point(); ss,ww=sw((c.x,c.y))
            report.append(('UNLABELED',None,round(na,2),round(ss,2),round(ww,2)))
    else:
        report.append(('MULTILABEL',hits,round(f.area,2)))

print("facade",F)
for r in sorted(report,key=lambda r:(str(r[1]),r[0])): print(r)
print("unlabeled total", round(unlabeled,2))
for i in range(6):
    print(f"unit {i}: net {unit_net[i]:.2f} target {TARGET[i]} diff {100*(unit_net[i]-TARGET[i])/TARGET[i]:+.1f}%")
unused_labels = [L[i] for i in range(len(L)) if i not in used_labels]
print("labels not used:", unused_labels)
# coverage: labeled net + walls + facade + cores + doors
door_area = sum(wd*0.2 for _,_,wd,k in D)
covered = sum(unit_net.values()) + sum(na for t,u,na,*_ in report if u is None and t=='corridor') + obstacles.intersection(outline).area + door_area
print("coverage estimate", round(100*covered/outline.area,2), "%")

# emit json
def r2(p): return [round(p[0],2),round(p[1],2)]
out = {"facade":F,
 "walls":[{"path":[r2(xy(s,w)) for s,w in pts],"thickness":t} for pts,t in W],
 "labels":[{"at":r2(xy(s,w)),"type":t,**({"unit":u} if u is not None else {})} for s,w,t,u in L],
 "doors":[{"at":r2(xy(s,w)),"width":wd,"kind":k} for s,w,wd,k in D]}
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print("wrote layout.json")
