import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geo import *
F=0.45
W=[]  # local walls: (path, t)
def w(t,*pts): W.append(([list(p) for p in pts],t))
L=[]; Dr=[]
def lab(u,v,typ,unit=None): L.append(((u,v),typ,unit))
def door(u,v,wd,kind='room'): Dr.append(((u,v),wd,kind))
# ---- unit 0 (south)
w(.46,(-0.45,9.69),(7.27,9.69))
w(.30,(7.1,9.61),(12.1,9.61))
w(.15,(7.5,0.15),(7.5,9.69))
w(.12,(-0.35,4.4),(7.5,4.4))
w(.12,(3.6,0.15),(3.6,4.4))
w(.12,(2.6,4.4),(2.6,9.69))
w(.12,(2.6,5.6),(5.6,5.6))
w(.12,(5.6,5.6),(5.6,9.69))
w(.12,(2.6,7.4),(5.6,7.4))
w(.12,(3.9,5.6),(3.9,7.4))
w(0,(7.5,5.6),(12.1,5.6))
lab(1.9,2.2,'bedroom',0); lab(5.5,2.2,'bedroom',0); lab(1.1,7.0,'bedroom',0)
lab(6.5,7.5,'corridor',0); lab(3.2,6.5,'storeroom',0); lab(4.75,6.5,'bathroom',0); lab(4.1,8.4,'bathroom',0)
lab(9.7,2.8,'living',0); lab(9.7,7.5,'kitchen',0)
door(6.75,9.69,.9,'entrance'); door(3.1,4.4,.8); door(6.6,4.4,.8); door(2.6,5.0,.8)
door(5.6,8.4,.8); door(4.75,5.6,.7); door(3.25,5.6,.7); door(7.5,5.0,.9)
# ---- corridor + unit 1 (west)
w(.25,(5.7,9.69),(5.7,19.2))
w(.25,(5.7,19.2),(7.335,19.2))
w(.25,(7.6,26.8),(7.6,19.2),(7.335,19.2),(7.335,15.615),(8.605,15.615),(8.59,12.27),(12.1,12.27))
w(.12,(5.7,19.2),(5.7,22.715))
w(.12,(4.2,12.8),(4.2,22.715))
w(.12,(-0.45,12.8),(5.7,12.8))
w(.12,(-0.45,15.8),(4.2,15.8))
w(.12,(-0.45,18.8),(4.2,18.8))
w(.12,(2.6,18.8),(2.6,20.6),(4.2,20.6))
w(0,(0.1,22.715),(4.2,22.715))
w(.35,(4.2,22.715),(7.6,22.715))
lab(6.5,14,'corridor')
lab(2,11.3,'bedroom',1); lab(2,14.3,'bedroom',1); lab(2,17.3,'bedroom',1)
lab(4.9,17,'corridor',1); lab(3.4,19.7,'bathroom',1); lab(1.2,21,'kitchen',1)
lab(6.45,21,'bathroom',1); lab(3.5,24.8,'living',1)
door(5.7,14.0,1.0,'entrance'); door(4.9,12.8,.8); door(4.2,15.0,.8); door(4.2,18.0,.8)
door(4.2,19.7,.7); door(4.2,21.6,.9); door(5.7,21.0,.8); door(4.9,22.715,.9)
# ---- unit 2 (east)
w(.12,(8.605,15.615),(8.605,16.9),(12.1,16.9))
w(.12,(10.0,16.9),(10.0,19.6),(12.1,19.6))
w(.12,(7.335,18.6),(10.0,18.6))
w(0,(7.6,21.0),(10.0,21.0),(10.0,19.6))
lab(10.2,14.5,'bedroom',2); lab(8.6,17.7,'corridor',2); lab(10.9,18.2,'bathroom',2)
lab(8.7,19.8,'kitchen',2); lab(9.7,23.8,'living',2)
door(7.335,17.4,1.0,'entrance'); door(9.3,16.9,.8); door(10.0,17.8,.8); door(8.7,18.6,.9)

# ---------- evaluate in global coords
out=Polygon(D['outline'])
inner=out.buffer(-F,join_style=2)
wallg=[]
for p,t in W:
    g=[toG(q) for q in p]
    ls=LineString(g)
    wallg.append(ls.buffer(t/2,cap_style=2,join_style=2) if t>0 else ls)
cores=[]
for co in D['cores']:
    pg=co['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
solid=unary_union([g for g in wallg if g.area>0]+[Polygon(c.exterior) for c in cores])
free=inner.difference(solid)
lines=[g for g in wallg if g.area==0]
# split free by zero walls
from shapely.ops import split
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for ln in lines:
    np=[]
    for pp in parts:
        r=split(pp,ln.buffer(0.0005)) if False else split(pp,ln)
        np+= [g for g in r.geoms]
    parts=np
tot={}
used=set()
for (u,v),typ,unit in L:
    P=Point(toG((u,v)))
    hit=[i for i,pp in enumerate(parts) if pp.contains(P)]
    if not hit: print('LABEL NOT IN SPACE',u,v,typ); continue
    i=hit[0]
    if i in used: print('DUP space',u,v)
    used.add(i)
    a=parts[i].area
    tot[unit]=tot.get(unit,0)+a
    print(f'{typ:10s} u{unit} {a:6.2f}  at {u},{v}')
for i,pp in enumerate(parts):
    if i not in used and pp.area>0.0: print('UNLABELLED',round(pp.area,2), [toL(c) for c in pp.representative_point().coords])
print({k:round(v,1) for k,v in tot.items()})
for c in cores:
    for i,pp in enumerate(parts):
        if pp.intersection(c.exterior).length>0.05: print('touch core', i, i in used, round(pp.intersection(c.exterior).length,2))
for (u,v),wd,k in Dr:
    P=Point(toG((u,v)))
    if not any(g.buffer(0.01).contains(P) for g in wallg if g.area>0): print('door not in wall',u,v)
res={"facade":F,"walls":[{"path":[list(toG(q)) for q in p],"thickness":t} for p,t in W],
 "labels":[dict({"at":list(toG(a)),"type":ty},**({"unit":un} if un is not None else {})) for a,ty,un in L],
 "doors":[{"at":list(toG(a)),"width":wd,"kind":k} for a,wd,k in Dr]}
open('layout.json','w').write(json.dumps(res))
