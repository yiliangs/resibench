import json, math
from shapely.geometry import Polygon, LineString, LinearRing, Point
from rot import R, INV, D
F=0.3
W=[]  # (path in uv, t)
def w(path,t): W.append((path,t))
L=[]  # (uv, type, unit)
def lab(p,t,u=None): L.append((p,t,u))
DR=[] # (uv, width, kind)
def door(p,wd=0.9,k='room'): DR.append((p,wd,k))

# ---------------- SOUTH ----------------
# S1 (unit 1) v<7.68 ; extension west of elevator to v 9.0
w([[8.3,7.69],[16.0,7.69]],0.22)          # S1 top along staircase
w([[2.4,9.0],[8.38,9.0]],0.2)             # S1/S2 west
w([[8.3,7.6],[8.3,9.1]],0.16)             # S1 ext east
w([[8.3,7.885],[9.19,7.885]],0.25)        # pocket fill
w([[9.15,8.03],[10.92,8.03]],0.54)          # pocket fill
w([[10.755,8.03],[10.755,10.02]],0.33)     # between lift & stair
w([[6.9,0.15],[6.9,9.0]],0.15)            # LDK east
w([[2.4,5.2],[6.9,5.2]],0)                # living/kitchen
w([[2.4,2.75],[2.4,6.47]],0.3)            # balcony line
w([[6.9,4.4],[16.0,4.4]],0.12)            # bedrooms top
w([[9.95,0.15],[9.95,4.4]],0.12)
w([[12.95,0.15],[12.95,4.4]],0.12)
w([[6.9,5.6],[8.5,5.6]],0.12)             # store bottom
w([[8.5,5.6],[8.5,7.68]],0.12)            # store east
w([[12.2,5.6],[14.0,5.6]],0.12)           # bath1 bottom
w([[12.2,5.6],[12.2,7.68]],0.12)
w([[14.0,4.4],[14.0,7.68]],0.12)
lab((5,2.5),'living',1); lab((5,7),'kitchen',1); lab((1.2,4.6),'balcony',1)
lab((8.4,2.3),'bedroom',1); lab((11.4,2.3),'bedroom',1); lab((14.5,2.3),'bedroom',1)
lab((10.5,6.5),'corridor',1); lab((7.6,6.6),'storeroom',1)
lab((13.4,6.0),'bathroom',1); lab((14.9,5.0),'bathroom',1)
door((11.5,7.68),1.0,'entrance')
door((6.9,5.0),0.9); door((8.4,4.4),0.8); door((11.5,4.4),0.8); door((13.45,4.4),0.8)
door((13.1,5.6),0.8); door((14.0,5.0),0.8); door((7.7,5.6),0.8); door((2.4,4.0),0.9)
# S landing (public)
w([[8.56,8.98],[8.56,11.9]],0.4)        # landing west
w([[8.36,11.8],[12.45,11.8]],0.2)       # landing north
w([[12.45,10.48],[12.45,13.6]],0.2)       # landing east / kitchen west
w([[12.45,10.61],[16.0,10.61]],0.22)       # kitchen / stair
lab((9.7,11.0),'corridor')
# S2 (unit 0)
w([[7.0,9.0],[7.0,13.3]],0.12)
w([[2.4,12.2],[7.0,12.2]],0.12)
w([[2.4,11.71],[2.4,15.44]],0.3)          # balcony line
w([[7.0,13.3],[12.45,13.3]],0.12)
w([[12.45,13.6],[16.0,13.6]],0.12)        # kitchen top
w([[8.7,13.3],[8.7,16.68]],0.12)          # bath west
w([[10.95,13.3],[10.95,16.68]],0.15)
w([[10.81,15.3],[10.81,16.6]],0.16)
w([[8.665,8.1],[8.665,9.03]],0.19)
w([[8.57,8.2],[9.19,8.2]],0.2)      # bath east
w([[2.45,16.68],[17.24,16.68]],0.25)      # S2/N1 demising
lab((4.8,10.6),'bedroom',0); lab((5,14.5),'living',0); lab((1.2,13.5),'balcony',0)
lab((7.7,10.5),'corridor',0); lab((9.7,14.0),'bathroom',0); lab((13.5,15.0),'bedroom',0)
lab((14.2,12.0),'kitchen',0)
door((8.56,10.9),1.0,'entrance')
door((7.0,10.0),0.8); door((7.0,12.75),0.9); door((9.7,13.3),0.8); door((11.7,13.3),0.8)
door((12.45,12.65),0.9); door((2.4,13.8),0.9)
# ---------------- NORTH ----------------
# N1 (unit 3)
w([[2.45,18.32],[2.45,22.06]],0.3)        # balcony line
w([[2.45,20.9],[7.1,20.9]],0.12)
w([[7.1,21.3],[11.2,21.3]],0.12)
w([[8.875,19.9],[8.875,20.07]],0.25)      # gap between shafts
w([[11.2,16.68],[11.2,21.3]],0.12)
w([[9.0,18.9],[11.2,18.9]],0.12)
w([[11.2,19.5],[16.0,19.5]],0.12)
w([[12.2,19.5],[12.2,23.02]],0.12)
w([[10.785,23.03],[16.0,23.03]],0.22)      # stair south
w([[10.785,22.92],[10.785,25.27]],0.31)   # between lift & stair
w([[8.745,23.59],[10.785,23.59]],0.24)     # lift bottom
w([[8.745,23.47],[8.745,27.25]],0.27)     # landing west
w([[7.1,20.9],[7.1,23.9]],0.12)
w([[2.48,23.9],[8.745,23.9]],0.2)       # N1/N2
lab((5,19),'living',3); lab((1.2,20.2),'balcony',3); lab((4.8,22.4),'bedroom',3)
lab((9.7,22.4),'corridor',3); lab((10.1,17.8),'storeroom',3); lab((10.1,20.1),'bathroom',3)
lab((13.5,18.1),'kitchen',3); lab((14,21.2),'bedroom',3)
door((11.6,23.02),1.0,'entrance')
door((8.0,21.3),0.9); door((7.1,23.6),0.8); door((11.2,20.4),0.8); door((11.7,19.5),0.9)
door((11.2,17.8),0.8); door((12.2,22.2),0.8); door((2.45,19.6),0.9)
# N landing (public)
w([[8.745,27.15],[12.3,27.15]],0.2)
w([[12.3,25.8],[12.3,28.1]],0.12)
w([[12.3,25.92],[16.0,25.92]],0.22)
lab((9.7,26.3),'corridor')
# N2 (unit 2)
w([[7.6,23.9],[7.6,27.15]],0.15)
w([[6.9,27.15],[6.9,33.49]],0.15)
w([[6.9,27.15],[8.745,27.15]],0.2)
w([[2.48,28.44],[6.9,28.44]],0)
w([[2.48,27.27],[2.48,30.98]],0.3)
w([[6.9,29.24],[16.0,29.24]],0.12)
w([[9.95,29.24],[9.95,33.49]],0.12)
w([[12.95,29.24],[12.95,33.49]],0.12)
w([[12.3,28.04],[14.0,28.04]],0.12)
w([[14.0,25.93],[14.0,29.24]],0.12)
lab((5,31),'living',2); lab((5,26.5),'kitchen',2); lab((1.2,29.1),'balcony',2)
lab((8.1,25.5),'storeroom',2); lab((10.5,28.4),'corridor',2)
lab((8.4,31.3),'bedroom',2); lab((11.4,31.3),'bedroom',2); lab((14.5,31.3),'bedroom',2)
lab((13.2,27.6),'bathroom',2); lab((14.9,27.6),'bathroom',2)
door((10.3,27.15),1.0,'entrance')
door((6.9,28.64),0.9); door((8.4,29.24),0.8); door((11.5,29.24),0.8); door((13.45,29.24),0.8)
door((13.1,28.04),0.8); door((14.0,28.64),0.8); door((8.1,27.15),0.8); door((2.48,29.6),0.9)

# ---- shaft rings (original coords) ----
RT=0.1
ring_idx=[]
cores=D['cores']
def cpoly(k):
    P=k['polygon']; return Polygon(P if isinstance(P,list) else P['exterior'])
out_walls=[]
for path,t in W:
    out_walls.append({"path":[[round(x,2) for x in INV(p)] for p in path],"thickness":t})
for k in cores:
    if k['type']!='shaft': continue
    P=cpoly(k)
    c=P.centroid; cu=R((c.x,c.y))
    # skip pocket shafts (S shaft A,B)
    if 8.3<cu[0]<9.2 and 7.9<cu[1]<9.1: continue
    off=P.buffer(0.04,join_style=2)
    co=list(off.exterior.coords)
    out_walls.append({"path":[[round(x,2),round(y,2)] for x,y in co],"thickness":0.12})
out={"facade":F,"walls":out_walls,
 "labels":[dict({"at":[round(x,2) for x in INV(p)],"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":[round(x,2) for x in INV(p)],"width":wd,"kind":k} for p,wd,k in DR]}
json.dump(out,open('layout.json','w'))
