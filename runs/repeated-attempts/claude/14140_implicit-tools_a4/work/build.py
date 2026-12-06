import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from data import D
from rot import to_local, to_global

F=0.32
OUT_L=Polygon([to_local(p) for p in D['outline']])
CEN=OUT_L.buffer(-F/2, join_style=2)
BIG=50
W=-BIG; E=BIG; S=-BIG; N=BIG   # extend to facade
walls=[]  # (path, t)
def wall(path,t=0.12):
    walls.append((path,t))
def ring(x0,y0,x1,y1,t=0.1):
    h=t/2
    walls.append(([(x0-h,y0-h),(x1+h,y0-h),(x1+h,y1+h),(x0-h,y1+h),(x0-h,y0-h)],t))
DM=0.2
# ---- stair 1 / landing 1
wall([(W,11.42),(4.6,11.42)],DM)
wall([(W,13.97),(4.6,13.97)],DM)
wall([(4.6,11.42),(4.6,15.05)],DM)
wall([(4.0,15.05),(E,15.05)],DM)
# ---- unit 0
wall([(0.2,S),(0.2,11.42)])
wall([(0.2,8.24),(0.53,8.24),(0.53,S)])
wall([(0.53,8.3),(3.4,8.3)])
wall([(W,9.9),(0.2,9.9)])
wall([(3.4,S),(3.4,11.42)])
wall([(4.6,11.42),(E,11.42)],0)
# ---- unit 1
ring(-0.89,14.07,0.68,14.2)
wall([(-0.95,13.97),(-0.95,16.75)])
wall([(W,16.75),(1.9,16.75)])
wall([(1.9,13.97),(1.9,16.75)])
wall([(0.8,16.75),(0.8,22.83)])
wall([(W,19.55),(0.8,19.55)])
wall([(0.8,20.6),(2.1,20.6)])
wall([(2.1,17.3),(2.1,22.83)])
wall([(2.1,17.3),(4.0,17.3)])
wall([(4.0,15.05),(4.0,17.3)])
wall([(4.0,17.3),(E,17.3)],0)
# ---- demising 1/2
wall([(W,22.78),(E,22.78)],0.3)
ring(1.87,22.93,4.41,23.1)
# ---- stair 2 / landing 2
wall([(W,33.82),(6.1,33.82)],0.22)
wall([(W,36.38),(6.1,36.38)],DM)
wall([(6.1,29.0),(6.1,36.38)],DM)
wall([(6.1,32.8),(E,32.8)],DM)
wall([(6.1,29.0),(E,29.0)])
ring(0.32,33.51,1.68,33.71)
ring(0.07,36.47,1.8,36.61)
# ---- unit 2
wall([(0.95,30.0),(0.95,33.82)])
wall([(0.95,31.2),(4.85,31.2)])
wall([(3.4,31.2),(3.4,33.82)])
wall([(4.85,31.2),(4.85,33.82)])
wall([(W,30.0),(1.4,30.0)])
wall([(2.6,30.0),(6.1,30.0)])
wall([(W,26.5),(1.4,26.5)])
wall([(1.4,22.83),(1.4,30.0)])
wall([(1.4,25.4),(2.6,25.4)])
wall([(2.6,22.83),(2.6,30.0)])
wall([(2.6,27.0),(5.0,27.0),(5.0,30.0)],0)
# ---- unit 3
wall([(1.2,36.38),(1.2,40.0)])
wall([(W,40.0),(1.2,40.0)])
wall([(1.2,38.9),(3.6,38.9),(3.6,36.38)])
wall([(0.0,40.0),(0.0,41.2)])
wall([(W,41.2),(5.0,41.2)])
wall([(1.2,41.2),(1.2,N)])
wall([(4.6,41.2),(4.6,N)])
wall([(5.0,36.38),(5.0,41.2)])
wall([(5.0,37.0),(E,37.0)],0)

labels=[
 # unit 0
 ((-1.5,7.5),'bedroom',0),((-1.5,10.6),'storeroom',0),((1.8,7.0),'bathroom',0),
 ((1.8,9.8),'corridor',0),((5.5,8.5),'living',0),((6.3,13.2),'kitchen',0),
 ((3.3,12.7),'corridor',None),
 # unit 1
 ((-2.1,15.4),'bathroom',1),((0.5,15.4),'bathroom',1),((2.9,15.5),'corridor',1),
 ((-1.2,18.1),'bedroom',1),((-1.2,21.1),'bedroom',1),((1.45,21.6),'storeroom',1),
 ((6.0,16.2),'kitchen',1),((5.0,20.0),'living',1),
 # unit 2
 ((-0.5,24.7),'bedroom',2),((-0.5,28.2),'bedroom',2),((-0.7,31.9),'bedroom',2),
 ((2.0,24.1),'storeroom',2),((2.0,28.0),'corridor',2),((2.2,32.4),'bathroom',2),
 ((4.15,32.4),'bathroom',2),((7.6,30.9),'bedroom',2),((3.8,28.5),'kitchen',2),
 ((6.0,25.5),'living',2),
 # landing 2
 ((4.5,35.2),'corridor',None),
 # unit 3
 ((7.6,35.4),'kitchen',3),((-0.6,38.2),'bedroom',3),((2.4,37.6),'bathroom',3),
 ((4.3,38.5),'corridor',3),((-1.2,40.6),'storeroom',3),((-0.6,43.4),'bedroom',3),
 ((2.9,43.4),'bedroom',3),((7.0,41.5),'living',3),
]
doors=[
 # unit 0
 ((2.75,11.42),0.95,'entrance'),((0.2,9.2),0.8,'room'),((0.2,10.6),0.8,'room'),
 ((1.8,8.3),0.8,'room'),((3.4,9.8),0.9,'room'),
 # unit 1
 ((3.0,13.97),0.95,'entrance'),((1.9,15.6),0.8,'room'),((-2.2,16.75),0.7,'room'),
 ((0.8,18.2),0.8,'room'),((0.8,20.08),0.8,'room'),((1.45,20.6),0.7,'room'),
 ((3.0,17.3),0.9,'room'),((4.0,16.2),0.8,'room'),
 # unit 2
 ((5.45,33.82),0.95,'entrance'),((0.95,30.6),0.8,'room'),((2.2,31.2),0.8,'room'),
 ((4.15,31.2),0.7,'room'),((6.1,31.6),0.8,'room'),((1.4,28.4),0.8,'room'),
 ((1.4,26.0),0.8,'room'),((2.0,25.4),0.7,'room'),((5.5,30.0),0.9,'room'),
 # unit 3
 ((4.3,36.38),0.95,'entrance'),((0.6,40.0),0.8,'room'),((3.6,37.7),0.8,'room'),
 ((0.0,40.6),0.7,'room'),((0.6,41.2),0.8,'room'),((3.0,41.2),0.8,'room'),
 ((5.0,38.5),0.9,'room'),
]

def clip_path(path):
    ls=LineString(path)
    if path[0]==path[-1]: return path
    if any(abs(c)>=BIG for p in path for c in p):
        g=ls.intersection(CEN)
        if g.geom_type!='LineString':
            g=max(g.geoms,key=lambda q:q.length)
        return [tuple(c) for c in g.coords]
    return path

out_walls=[]
for path,t in walls:
    p=clip_path(path)
    gp=[[round(v,2) for v in to_global(q)] for q in p]
    out_walls.append({"path":gp,"thickness":t})
out={"facade":F,"walls":out_walls,
     "labels":[dict(at=[round(v,2) for v in to_global(a)],type=ty,**({"unit":u} if u is not None else {})) for a,ty,u in labels],
     "doors":[{"at":[round(v,2) for v in to_global(a)],"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
