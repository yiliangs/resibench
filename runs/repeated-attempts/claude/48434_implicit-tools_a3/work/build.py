import json,math,sys,zlib,struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely import affinity
from shapely.ops import unary_union, polygonize
import shapely
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ANG=math.degrees(math.atan2(-5.95,6.29))
def toL(g): return affinity.rotate(g,-ANG,origin=(0,0))
O=toL(Polygon(d['outline']))
coresL=[(c['type'],toL(Polygon(c['polygon']))) for c in d['cores']]
F=0.4; T=0.25; t=0.12
SW=float(sys.argv[1]) if len(sys.argv)>1 else -9.6
SE=float(sys.argv[2]) if len(sys.argv)>2 else 10.6
X2=0.545
W=[]  # (path, thickness)
def w(path,th): W.append((path,th))
L=[]  # (pt,type,unit)
def lab(p,ty,u=None): L.append((p,ty,u))
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
# ---------- west core / landing
w([[-10.965,31.6],[-10.965,22.5]],T)
w([[-8.075,31.5],[-8.075,27.8],[-6.6,27.8],[-6.6,22.5],[-10.965,22.5]],T)
lab([-7.6,25.0],'corridor')
door([-10.965,23.45],1.0,'entrance')
door([-6.6,26.3],1.0,'entrance')
# ---------- unit 0
w([[-10.965,22.5],[-10.965,19.6]],T)
w([[-14.4,22.5],[-14.4,19.3]],0)
w([[-14.4,22.5],[-12.6,22.5]],0)
w([[-12.6,22.5],[-10.965,22.5]],t)         # kitchen/hall
w([[-12.6,22.5],[-12.6,27.4]],t)           # hall west
w([[-19.95,24.9],[-12.6,24.9]],t)          # living north
w([[-16.9,24.9],[-16.9,28.9]],t)           # B1 east
w([[-16.9,27.4],[-12.6,27.4]],t)           # bath north / spine south
w([[-14.7,24.9],[-14.7,27.4]],t)           # bath/shower
w([[-20.9,28.9],[-10.965,28.9]],t)         # north bedrooms south
w([[-15.3,28.9],[-15.3,32.6]],t)           # B2/B3
lab([-16.5,22.0],'living',0); lab([-12.4,21.3],'kitchen',0)
lab([-11.8,25.5],'corridor',0); lab([-18.6,26.8],'bedroom',0)
lab([-17.5,30.6],'bedroom',0); lab([-13.2,30.6],'bedroom',0)
lab([-15.8,26.1],'bathroom',0); lab([-13.65,26.1],'bathroom',0)
door([-12.6,23.7],0.9); door([-16.9,28.15],0.8); door([-16.2,28.9],0.8); door([-12.0,28.9],0.8)
door([-15.8,27.4],0.8); door([-13.65,27.4],0.8)
# ---------- unit 2
w([[X2,19.6],[X2,31.6]],T)                  # demising 2/3
w([[-6.6,22.5],[-6.6,19.6]],0)             # kitchen/living open
w([[-6.6,24.6],[X2,24.6]],t)               # living north
w([[-6.6,27.8],[X2,27.8]],t)               # bedrooms south
w([[-4.3,27.8],[-4.3,31.6]],t)             # B1/B2
w([[-3.0,24.6],[-3.0,27.8]],t)             # hall east
w([[-3.0,25.9],[X2,25.9]],t)               # bath/store
lab([-3.5,22.5],'living',2); lab([-8.8,21.3],'kitchen',2)
lab([-4.8,26.2],'corridor',2); lab([-6.2,29.6],'bedroom',2); lab([-1.8,29.6],'bedroom',2)
lab([-1.2,26.9],'bathroom',2); lab([-1.2,25.25],'storeroom',2)
door([-5.0,24.6],0.9); door([-5.5,27.8],0.8); door([-3.65,27.8],0.8)
door([-3.0,26.85],0.8); door([-3.0,25.25],0.8)
# ---------- east core / landing
w([[8.955,30.0],[8.955,26.8],[7.45,26.8],[7.45,21.0],[11.835,21.0],[11.835,30.4]],T)
lab([8.4,24.5],'corridor')
door([7.45,24.9],1.0,'entrance')
door([11.835,21.68],0.95,'entrance')
# ---------- unit 3
w([[7.45,21.0],[7.45,18.4]],0)               # kitchen/living open
w([[11.835,21.0],[11.835,18.4]],T)                 # demising 3/1 south strip
w([[X2,23.8],[7.45,23.8]],t)                # living north
w([[X2,26.0],[7.45,26.0]],t)                # bedrooms south
w([[2.8,23.8],[2.8,26.0]],t)               # bath/hall
w([[3.9,26.0],[3.9,30.1]],t)               # B1/B2
lab([4.0,21.5],'living',3); lab([9.6,19.9],'kitchen',3)
lab([5.0,24.9],'corridor',3); lab([1.7,24.9],'bathroom',3)
lab([2.3,28.0],'bedroom',3); lab([6.0,28.7],'bedroom',3)
door([5.4,23.8],0.9); door([3.35,26.0],0.8); door([5.6,26.0],0.8); door([2.8,24.9],0.8)
# ---------- unit 1
shg=[g for ty,g in coresL if ty=='shaft' and g.centroid.x>15][0].buffer(0.05,join_style=2)
w([list(c) for c in shg.exterior.coords],0.12)  # shaft ring
w([[14.8,21.0],[14.8,17.9]],0)
w([[13.6,21.0],[14.8,21.0]],0)
w([[11.835,21.0],[13.6,21.0]],t)           # hall/kitchen
w([[13.6,21.0],[13.6,25.6]],t)             # hall east
w([[13.6,23.8],[20.7,23.8]],t)             # living north
w([[13.6,25.6],[17.4,25.6]],t)             # bath north / spine south
w([[17.4,23.8],[17.4,27.3]],t)             # B1 west
w([[15.7,23.8],[15.7,25.6]],t)             # bath/shower
w([[11.835,27.3],[21.7,27.3]],t)           # north bedrooms south
w([[16.0,27.3],[16.0,31.1]],t)             # B2/B3
lab([16.5,21.5],'living',1); lab([13.2,19.9],'kitchen',1)
lab([12.6,24.5],'corridor',1); lab([19.3,25.5],'bedroom',1)
lab([13.9,29.0],'bedroom',1); lab([18.2,29.0],'bedroom',1)
lab([14.6,24.7],'bathroom',1); lab([16.55,24.7],'bathroom',1)
door([13.6,22.6],0.9); door([17.4,26.8],0.8); door([12.9,27.3],0.8); door([16.7,27.3],0.8)
door([14.6,25.6],0.8); door([16.55,25.6],0.8)
