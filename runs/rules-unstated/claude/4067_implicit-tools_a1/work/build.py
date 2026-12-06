import json, math, sys
from geo import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
Y=float(sys.argv[1]) if len(sys.argv)>1 else 18.94
DW,SWT,PW=0.3,0.24,0.12
SP=0.18
walls=[];labels=[];doors=[]
def W(pts,t): walls.append((pts,t))
def Lb(a,b,typ,u=None): labels.append(((a,b),typ,u))
def D(a,b,w,k='room'): doors.append(((a,b),w,k))
# ---------- SOUTH ----------
W([(4.35,0.15),(4.35,7.9)],DW)              # SW/SE
W([(4.35,7.9),(6.425,7.9)],DW)            # C2 south
W([(6.425,7.9),(6.425,8.79),(11.78,8.79)],SWT) # stair S2 south
W([(4.6,7.9),(4.6,13.3)],DW)                # C2 west
W([(1.48,13.3),(6.425,13.3)],DW)              # C2 north / SW-MS
W([(6.425,13.3),(6.425,11.375),(11.8,11.375)],SWT) # C2 east / stair north
# SW internal
W([(0.24,5.66),(4.35,5.66)],PW)
W([(2.46,5.66),(2.46,7.7)],PW)
W([(0.24,7.7),(2.46,7.7)],PW)
W([(1.48,9.26),(4.6,9.26)],PW)
W([(0.15,4.4),(4.35,4.4)],0)
# SE internal
W([(4.35,3.66),(7.46,3.66)],PW)
W([(7.46,0.15),(7.46,8.79)],PW)
W([(5.76,4.94),(5.76,7.9)],PW)
W([(5.76,4.94),(7.46,4.94)],PW)
W([(7.46,5.3),(11.78,5.3)],0)
W([(11.78,2.5),(9.6,2.5),(9.6,0.15)],0.2)
# shaft ring
sh=[toL(p) for p in SH]
# ---------- MIDDLE ----------
W([(0.28,Y),(11.81,Y)],DW)
W([(6.425,13.3),(6.425,Y)],PW)
W([(7.94,11.375),(7.94,Y)],SP)
W([(7.94,14.96),(11.8,14.96)],PW)
W([(6.425,16.16),(7.94,16.16)],PW)
W([(0.28,15.6),(6.425,15.6)],0)
# M_N
W([(4.6,24.25),(6.5,24.25)],DW)               # C1 south
W([(4.6,24.25),(4.6,29.665)],DW)              # C1 west
W([(1.49,25.6),(4.6,25.6)],DW)                # MN/NW
W([(6.5,24.25),(6.5,26.18),(11.86,26.18)],SWT)
W([(11.84,28.755),(6.5,28.755),(6.5,29.665)],SWT)
W([(6.5,Y),(6.5,24.25)],PW)
W([(7.94,Y),(7.94,26.18)],SP)
W([(7.94,22.34),(11.85,22.34)],PW)
W([(6.5,20.24),(7.94,20.24)],PW)
W([(4.6,21.68),(6.5,21.68)],PW)
W([(4.6,21.68),(4.6,24.25)],PW)
W([(1.49,21.68),(4.6,21.68)],0)
# ---------- NORTH ----------
W([(4.1,29.665),(6.5,29.665)],DW)             # C1 north
W([(4.1,29.665),(4.1,36.28)],DW)              # NW/NE
W([(1.49,27.66),(4.6,27.66)],PW)
W([(0.35,29.665),(4.1,29.665)],PW)
W([(0.35,31.5),(4.1,31.5)],0)
W([(4.1,32.66),(11.84,32.66)],PW)
W([(8.56,28.755),(8.56,32.66)],PW)
W([(6.5,29.665),(6.5,31.34)],PW)
W([(6.5,31.34),(8.56,31.34)],PW)
W([(5.06,29.665),(5.06,31.34)],PW)
W([(4.1,31.34),(5.06,31.34)],PW)
W([(6.0,32.66),(6.0,36.28)],0)
# ---------- labels ----------
U={'SW':4,'SE':2,'MS':3,'MN':0,'NE':1,'NW':5}
Lb(2.2,2.3,'living',U['SW']);Lb(2.2,5.0,'kitchen',U['SW']);Lb(1.4,6.7,'bathroom',U['SW'])
Lb(3.4,7.0,'corridor',U['SW']);Lb(3.0,11.2,'bedroom',U['SW'])
Lb(5.9,1.8,'bedroom',U['SE']);Lb(5.1,6.0,'corridor',U['SE']);Lb(6.6,6.3,'bathroom',U['SE'])
Lb(8.6,3.2,'living',U['SE']);Lb(10.6,1.4,'balcony',U['SE']);D(10.6,2.5,0.9);Lb(9.5,7.0,'kitchen',U['SE'])
Lb(5.5,10.5,'corridor')
Lb(3.4,17.2,'living',U['MS']);Lb(3.8,14.4,'kitchen',U['MS']);Lb(7.2,13.8,'corridor',U['MS'])
Lb(7.2,17.4,'bathroom',U['MS']);Lb(9.8,13.2,'bedroom',U['MS']);Lb(9.8,(14.96+Y)/2,'bedroom',U['MS'])
Lb(3.0,(Y+21.6)/2,'living',U['MN']);Lb(3.0,23.5,'kitchen',U['MN']);Lb(5.5,23.0,'bathroom',U['MN'])
Lb(7.2,23.0,'corridor',U['MN']);Lb(7.2,(Y+20.24)/2,'storeroom',U['MN']);Lb(9.8,24.3,'bedroom',U['MN']);Lb(9.8,(Y+22.34)/2,'bedroom',U['MN'])
Lb(5.5,27.5,'corridor')
Lb(3.0,26.6,'bathroom',U['NW']);Lb(3.0,28.6,'corridor',U['NW']);Lb(2.0,30.6,'kitchen',U['NW']);Lb(2.0,33.8,'living',U['NW'])
Lb(4.5,30.5,'storeroom',U['NE']);Lb(5.8,30.6,'corridor',U['NE']);Lb(7.5,30.0,'bathroom',U['NE']);Lb(10.1,30.7,'bedroom',U['NE'])
Lb(5.0,34.4,'kitchen',U['NE']);Lb(8.8,34.4,'living',U['NE'])
# ---------- doors ----------
D(4.6,8.6,0.9,'entrance');D(3.4,5.66,0.8);D(2.46,6.7,0.7);D(3.2,9.26,0.8)
D(5.2,7.9,0.9,'entrance');D(5.1,3.66,0.8);D(7.46,4.3,0.8);D(5.76,6.4,0.7)
D(6.425,12.4,0.9,'entrance');D(6.425,14.3,0.8);D(7.94,13.5,0.8);D(7.94,15.6,0.8);D(7.2,16.16,0.7)
D(6.5,25.2,0.9,'entrance');D(6.5,20.9,0.8);D(6.5,23.0,0.7);D(7.94,24.0,0.8);D(7.94,21.7,0.8);D(7.2,20.24,0.7)
D(4.6,28.7,0.9,'entrance');D(3.0,27.66,0.7);D(2.5,29.665,0.8)
D(5.75,29.665,0.9,'entrance');D(5.06,30.6,0.7);D(7.4,31.34,0.7);D(8.56,32.0,0.8);D(7.2,32.66,0.8)
# ---------- output ----------
def g(p): x,y=toG(p); return [round(x,2),round(y,2)]
out={"facade":0.3,"walls":[],"labels":[],"doors":[]}
for pts,t in walls: out["walls"].append({"path":[g(p) for p in pts],"thickness":t})
# shaft ring in global coords
shp=Polygon(SH).buffer(0.06,join_style=2)
ring=[[round(x,2),round(y,2)] for x,y in list(shp.exterior.coords)]
out["walls"].append({"path":ring,"thickness":0.08})
for p,t,u in labels:
    d={"at":g(p),"type":t}
    if u is not None: d["unit"]=u
    out["labels"].append(d)
for p,w,k in doors: out["doors"].append({"at":g(p),"width":w,"kind":k})
json.dump(out,open('layout.json','w'))
