import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import *
OUT=Polygon(outline)
C=14.545
def m(p): return (round(2*C-p[0],3), p[1])
FACE=0.3
# local outline
Lout=Polygon([tolocal(p) for p in outline])
def to_facade(p, d):
    # extend from interior point p in direction d to outline, back off 0.15
    far=(p[0]+d[0]*30, p[1]+d[1]*30)
    inter=LineString([p,far]).intersection(Lout.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(inter.geoms)
    best=min(pts,key=lambda q:Point(p).distance(q))
    dist=Point(p).distance(best)-0.15
    return (round(p[0]+d[0]*dist,3), round(p[1]+d[1]*dist,3))
W=lambda x: to_facade((x[0],x[1]),(-1,0))
E=lambda x: to_facade((x[0],x[1]),(1,0))
S=lambda x: to_facade((x[0],x[1]),(0,-1))
N=lambda x: to_facade((x[0],x[1]),(0,1))

walls=[]  # (path, t)
half=[]   # west-half walls to mirror
labels=[]; doors=[]
# long walls (whole floor)
walls.append(([W((0,9.535)),E((30,9.535))],0.27))
walls.append(([(3.58,5.825),(2*C-3.58,5.825)],0.21))
# west half
half += [
 ([(3.58,5.825),(3.58,9.535)],0.2),
 ([S((4.0,3)),(4.0,5.83)],0.25),
 ([S((C,3)),(C,5.83)],0.25),
 ([(C,9.53),N((C,11))],0.25),
 # unit 0 (west)
 ([S((0.8,3)),(0.8,9.53)],0.1),
 ([(0.8,3.9),(4.0,3.9)],0.1),
 ([(0.8,7.4),(3.58,7.4)],0.1),
 ([W((0,6.3)),(0.8,6.3)],0.1),
 ([W((0,4.4)),(0.8,4.4)],0.0),
 # unit 2 (south)
 ([S((10.6,3)),(10.6,5.83)],0.1),
 ([(10.6,3.9),(C,3.9)],0.1),
 ([(12.3,3.9),(12.3,5.83)],0.1),
 ([(4.0,3.3),(7.6,3.3),(7.6,5.83)],0.0),
 # unit 1 (north)
 ([(3.0,9.53),N((3.0,11))],0.1),
 ([(3.0,10.85),(C,10.85)],0.1),
 ([(7.2,10.85),N((7.2,11))],0.1),
 ([(11.2,10.85),N((11.2,11))],0.1),
 ([(13.0,10.85),N((13.0,11))],0.1),
 ([(0.2,9.53),N((0.2,11))],0.0),
]
hl=[ # (pt,type,unit_west,unit_east)
 ((-1.5,2.0),'living',0,5),((-1.5,5.3),'kitchen',0,5),((-1.5,8.0),'bedroom',0,5),
 ((2.4,2.0),'bedroom',0,5),((2.2,8.4),'bathroom',0,5),((2.2,6.5),'corridor',0,5),
 ((7.0,1.8),'living',2,4),((5.0,4.9),'kitchen',2,4),((12.5,2.0),'bedroom',2,4),
 ((11.4,4.8),'corridor',2,4),((13.4,4.8),'bathroom',2,4),
 ((-1.5,11.6),'living',1,3),((1.6,11.6),'kitchen',1,3),((8.0,10.2),'corridor',1,3),
 ((5.1,12.3),'bedroom',1,3),((9.2,12.3),'bedroom',1,3),((12.1,12.3),'bathroom',1,3),((13.75,12.3),'storeroom',1,3),
 ((6.5,6.6),'corridor',None,None),
]
hd=[ ((3.58,6.6),1.0,'entrance'),((2.2,7.4),0.8,'room'),((0.8,6.85),0.8,'room'),((0.8,5.3),0.8,'room'),((2.4,3.9),0.8,'room'),
 ((11.45,5.825),1.0,'entrance'),((10.6,4.8),0.8,'room'),((11.45,3.9),0.8,'room'),((12.3,4.8),0.7,'room'),
 ((12.0,9.535),1.0,'entrance'),((3.0,10.23),0.9,'room'),((5.1,10.85),0.8,'room'),((9.2,10.85),0.8,'room'),((12.1,10.85),0.7,'room'),((13.75,10.85),0.7,'room')]
seen=set()
for path,t in half:
    walls.append((path,t))
    mp=[m(p) for p in path]
    key=tuple(mp)
    if any(abs(p[0]-C)>1e-6 for p in path):
        walls.append((mp,t))
for pt,ty,uw,ue in hl:
    labels.append((pt,ty,uw)); labels.append((m(pt),ty,ue))
labels.append(((C,7.6),'corridor',None))
for pt,w,k in hd:
    doors.append((pt,w,k)); doors.append((m(pt),w,k))
# fix east walls that end at facade: recompute endpoints via to_facade for mirrored facade-touching walls
def fixpath(path):
    out=[]
    for p in path:
        q=Point(p)
        if Lout.exterior.distance(q)<0.35 or not Lout.contains(q):
            pass
        out.append(p)
    return out
# shaft ring in global coords
shaft=Polygon(cores[2]['polygon'])
ring=shaft.buffer(0.065,join_style=2)
ringpath=[list(map(lambda v:round(v,2),c)) for c in list(ring.exterior.coords)]
# global
G={"facade":FACE,"walls":[],"labels":[],"doors":[]}
for path,t in walls:
    G["walls"].append({"path":[list(toglobal(p)) for p in path],"thickness":t})
G["walls"].append({"path":ringpath,"thickness":0.14})
for pt,ty,u in labels:
    d={"at":list(toglobal(pt)),"type":ty}
    if u is not None: d["unit"]=u
    G["labels"].append(d)
for pt,w,k in doors:
    G["doors"].append({"at":list(toglobal(pt)),"width":w,"kind":k})
json.dump(G,open('layout.json','w'))
print(len(G["walls"]),len(G["labels"]),len(G["doors"]))
