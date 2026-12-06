import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity
F=0.3
outline=Polygon(O)
fc=outline.buffer(-F/2, join_style=2)
inner=outline.buffer(-F, join_style=2)
def W(pts):  # world coords rounded
    return [[round(c,2) for c in inv(p)] for p in pts]
walls=[]; labels=[]; doors=[]
def wall(pts,t,ext=(False,False)):
    pts=[list(p) for p in pts]
    w=[list(inv(p)) for p in pts]
    if ext[0] or ext[1]:
        # extend ends then clip with facade centreline polygon
        def far(a,b):  # extend from b away from a
            dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
            return [b[0]+dx/L*3,b[1]+dy/L*3]
        if ext[0]: w[0]=far(w[1],w[0])
        if ext[1]: w[-1]=far(w[-2],w[-1])
        ls=LineString(w).intersection(fc)
        if ls.geom_type!='LineString': ls=max(ls.geoms,key=lambda g:g.length)
        w=list(ls.coords)
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in w],"thickness":t})
def lab(p,typ,unit=None):
    d={"at":W([p])[0],"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
def door(p,w,kind="room"):
    doors.append({"at":W([p])[0],"width":w,"kind":kind})
E=(True,True); S=(True,False); N=(False,True)
# staircase walls
wall([(11.58,1),(11.58,9)],0.45,E)
wall([(14.55,1),(14.55,9)],0.4,E)
# ---- WEST unit 0
wall([(4.3,1),(4.3,8)],0.12,E)           # bedroom/loggia | rest
wall([(1,5.0),(4.3,5.0)],0.25,S)         # loggia | bedroom
wall([(4.3,5.0),(9.0,5.0)],0.12)         # living | hall
wall([(9.0,5.0),(11.58,5.0)],0.12)       # kitchen | hall
wall([(9.0,1),(9.0,5.0)],0.0,S)          # living | kitchen open
wall([(4.3,6.4),(9.7,6.4)],0.12)       # hall | north band
wall([(6.9,6.4),(6.9,8)],0.12,N)         # bath | store
wall([(6.89,8.3),(6.89,8.8)],0.52,N)     # shaft stub
wall([(9.7,6.4),(9.7,8)],0.12,N)         # store | hall
lab((2.3,2.5),"balcony",0)
lab((2.3,7.0),"bedroom",0)
lab((6.6,2.5),"living",0)
lab((10.2,2.5),"kitchen",0)
lab((7.5,5.7),"corridor",0)
lab((5.6,7.7),"bathroom",0)
lab((8.3,7.7),"storeroom",0)
door((11.58,7.9),1.0,"entrance")
door((4.3,5.7),0.8); door((7.5,5.0),0.9); door((10.2,5.0),0.9)
door((5.6,6.4),0.8); door((8.3,6.4),0.8); door((4.3,2.5),0.9)
# ---- EAST unit 1
wall([(14.55,4.65),(26.2,4.65)],0.12)
wall([(26.2,4.65),(27.6,4.65)],0.0)
wall([(27.6,4.65),(27.6,6.0)],0.0)
wall([(31.0,4.65),(35,4.65)],0.25,N)     # loggia north
wall([(31.0,1),(31.0,4.65)],0.25,S)      # loggia west
wall([(18.6,1),(18.6,4.65)],0.12,S)
wall([(22.4,1),(22.4,4.65)],0.12,S)
wall([(26.2,1),(26.2,4.65)],0.12,S)
wall([(17.0,6.0),(28.96,6.0)],0.12)
wall([(17.0,6.0),(17.0,8)],0.12,N)
wall([(16.9,7.32),(20.1,7.32)],0.3)
wall([(20.1,6.0),(20.1,8)],0.66,N)
wall([(24.4,6.0),(24.4,8)],0.12,N)
wall([(26.4,6.0),(26.4,8)],0.12,N)
wall([(28.96,6.0),(28.96,8)],0.15,N)
wall([(28.96,8.6),(28.96,9)],0.6,N)
wall([(28.96,6.0),(32.5,6.0)],0.0)
wall([(32.5,6.0),(35,6.0)],0.25,N)
wall([(32.5,6.0),(32.5,8)],0.25,N)
lab((16.6,2.6),"bedroom",1); lab((20.5,2.6),"bedroom",1); lab((24.3,2.6),"bedroom",1)
lab((28.6,2.6),"living",1); lab((33.0,2.6),"balcony",1)
lab((15.8,7.0),"corridor",1)
lab((18.4,6.6),"storeroom",1); lab((18.4,8.4),"bathroom",1)
lab((22.2,7.7),"bedroom",1); lab((25.4,7.7),"storeroom",1); lab((27.7,7.7),"bathroom",1)
lab((30.8,7.7),"kitchen",1); lab((33.8,7.5),"balcony",1)
door((14.55,7.9),1.0,"entrance")
door((17.0,8.4),0.8); door((18.4,6.0),0.8)
door((17.6,4.65),0.9); door((21.5,4.65),0.9); door((25.3,4.65),0.9)
door((21.2,6.0),0.9); door((25.4,6.0),0.8); door((27.0,6.0),0.8)
door((31.0,2.6),0.9); door((32.5,7.6),0.9)
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open("layout.json","w"))
