import json, math
from geo import d, ux, vx, O
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
F=0.2
def tog(p):
    u,v=p; return [round(O[0]+u*ux[0]+v*vx[0],2), round(O[1]+u*ux[1]+v*vx[1],2)]
W=[]  # (path_local, t)
def w(path,t): W.append((path,t))
# ---- cores/lobby/demising
w([(5.2,7.47),(6.46,7.47)],0.40)           # pocket filler under stair west
w([(6.40,7.39),(10.91,7.39),(10.91,5.3),(14.96,5.3)],0.24)  # stair south + lobby wall
w([(14.96,4.0),(14.96,10.445)],0.24)        # lobby/unit1 + shaft east
w([(5.2,10.445),(14.96,10.445)],0.24)        # north of cores
w([(5.5,7.4),(5.5,10.43)],0.14)            # sliver stair west
w([(13.034,8.396),(13.034,10.445)],0.18)        # gap stair/lift
w([(14.407,8.794),(14.407,10.445)],0.18)       # gap lift/shaft
# ---- unit 0
w([(4.1,-0.6),(4.1,7.6)],0.15)
w([(-0.2,3.7),(4.1,3.7)],0.12)
w([(4.1,2.6),(5.3,2.6),(5.3,4.0),(14.96,4.0)],0.12)
w([(4.1,5.2),(10.91,5.2)],0.12)
w([(7.4,5.2),(7.4,7.39)],0.12)
w([(9.3,5.2),(9.3,7.39)],0.12)
w([(9.0,-0.6),(9.0,4.0)],0.0)
# ---- unit 1
w([(15.0,7.4),(17.6,7.4)],0.12)
w([(9.0,11.86),(17.7,11.86)],0.12)
w([(9.0,10.43),(9.0,15.5)],0.12)
w([(5.2,15.5),(17.7,15.5)],0.12)
w([(11.6,11.86),(11.6,15.5)],0.12)
w([(12.9,11.86),(12.9,15.5)],0.12)
w([(9.0,14.33),(11.6,14.33)],0.12)
w([(12.9,15.5),(12.9,18.7)],0.0)
L=[((2,5.5),'bedroom',0),((2,1.5),'bedroom',0),((6.5,1.5),'kitchen',0),((12,1.5),'living',0),
   ((8,4.6),'corridor',0),((5.8,6.3),'bathroom',0),((8.35,6.3),'bathroom',0),((10.05,6.3),'storeroom',0),
   ((12.5,6.5),'corridor',None),
   ((16.2,6.4),'bathroom',1),((16.2,9),'corridor',1),((7.2,13),'bedroom',1),((10.3,13),'bathroom',1),
   ((10.3,14.9),'storeroom',1),((12.25,13.5),'corridor',1),((15,13.5),'bedroom',1),((8,17.5),'living',1),((15,17.5),'kitchen',1)]
D=[((12.5,5.3),1.0,'entrance'),((14.95,8.1),1.0,'entrance'),
   ((12.0,4.0),0.9,'room'),((7.0,4.0),0.9,'room'),((4.1,4.5),0.8,'room'),((4.1,3.15),0.8,'room'),
   ((5.8,5.2),0.8,'room'),((8.35,5.2),0.7,'room'),((10.05,5.2),0.7,'room'),
   ((16.2,7.4),0.8,'room'),((9.0,11.2),0.8,'room'),((10.3,11.86),0.8,'room'),((15.0,11.86),0.8,'room'),
   ((11.6,14.9),0.7,'room'),((12.25,15.5),0.9,'room')]
from geo import d as _d
_P=Polygon(_d['outline']); _mid=_P.buffer(-F/2,join_style=2).exterior; _inner=_P.buffer(-F,join_style=2)
def snap(path):
    g=[tog(p) for p in path]
    for i,j in ((0,1),(-1,-2)):
        e=Point(g[i])
        if not _inner.contains(e):
            seg=LineString([g[j],g[i]]); x=seg.intersection(_mid)
            pts=[x] if x.geom_type=='Point' else list(getattr(x,'geoms',[]))
            if pts:
                q=min(pts,key=lambda q:q.distance(e)); g[i]=[round(q.x,2),round(q.y,2)]
    return g
out={"facade":F,"walls":[{"path":snap(path),"thickness":t} for path,t in W],
 "labels":[dict({"at":tog(a),"type":ty},**({"unit":u} if u is not None else {})) for a,ty,u in L],
 "doors":[{"at":tog(a),"width":wd,"kind":k} for a,wd,k in D]}
json.dump(out,open('layout.json','w'))
