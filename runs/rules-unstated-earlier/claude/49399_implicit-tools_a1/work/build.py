import json, sys
from geo import d, loc, glob
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
F=0.45
X=16.0; XN=12.9
T=0.25; t=0.12; tb=0.15
W=[]; L=[]; D=[]
def w(pts,th): W.append((pts,th))
def lab(p,ty,u=None): L.append((p,ty,u))
def door(p,wd,k='room'): D.append((p,wd,k))
# ---- cores / landings
w([(4.0,6.35),(4.0,11.5)],T); w([(4.0,6.35),(10.25,6.35)],T); w([(10.25,6.35),(10.25,11.5)],T)
w([(20.01,6.35),(20.01,11.5)],T); w([(20.01,6.35),(26.2,6.35)],T); w([(26.2,6.35),(26.2,11.5)],T)
w([(1.19,11.5),(29.04,11.5)],T)
lab((6.5,7.6),'corridor'); lab((23.0,7.6),'corridor')
# ---- unit 3 (NW)
w([(XN,11.5),(XN,16.57)],T)
w([(4.3,11.5),(4.3,16.57)],t)
w([(1.19,13.4),(4.3,13.4)],tb)
w([(4.3,14.6),(6.4,14.6)],t)
w([(6.4,11.5),(6.4,14.6)],t)
w([(6.4,13.8),(9.0,13.8),(9.0,11.5)],0)
lab((2.8,12.4),'bathroom',3); lab((2.5,15.5),'bedroom',3); lab((5.35,13.0),'corridor',3)
lab((7.7,12.6),'kitchen',3); lab((10.5,14.5),'living',3)
door((5.3,11.5),1.0,'entrance'); door((4.3,12.45),0.8); door((4.3,14.0),0.85); door((5.35,14.6),0.9)
# ---- unit 2 (NE)
w([(16.6,11.5),(16.6,16.46)],t)
w([(16.6,12.85),(25.6,12.85)],t)
w([(20.0,12.85),(20.0,16.46)],t)
w([(22.2,12.85),(22.2,16.46)],tb)
w([(25.6,11.5),(25.6,12.85)],t)
w([(25.6,12.85),(25.6,16.46)],0)
lab((14.7,13.5),'bedroom',2); lab((21,12.2),'corridor',2); lab((18.3,14.5),'bedroom',2)
lab((21.1,14.5),'bathroom',2); lab((23.9,14.5),'kitchen',2); lab((27.5,14.0),'living',2)
door((24.85,11.5),1.0,'entrance'); door((16.6,12.2),0.85); door((18.3,12.85),0.85); door((21.1,12.85),0.8); door((25.6,12.2),0.9)
# ---- unit 0 (SW)
w([(X,0.13),(X,11.5)],T)
w([(1.2,4.8),(11.7,4.8)],t)          # hall south wall
w([(1.2,6.35),(4.0,6.35)],t)         # hall / B2
w([(4.6,1.4),(4.6,4.8)],t)           # B1/B3
w([(8.0,0.13),(8.0,4.8)],t)          # B3/living
w([(11.7,4.8),(11.7,7.6)],t)         # link / kitchen
w([(11.7,4.8),(X,4.8)],0)            # kitchen open to living
w([(11.7,7.6),(X,7.6)],t)            # kitchen / upper hall
w([(10.25,8.9),(X,8.9)],tb)          # upper hall / baths
w([(12.8,8.9),(12.8,11.5)],tb); w([(14.7,8.9),(14.7,11.5)],t)
lab((2.5,3.2),'bedroom',0); lab((2.8,9.5),'bedroom',0); lab((6.3,2.6),'bedroom',0)
lab((3.0,5.6),'corridor',0); lab((11.5,2.6),'living',0); lab((14,6.2),'kitchen',0)
lab((11.5,10.2),'bathroom',0); lab((13.75,10.2),'bathroom',0); lab((15.35,10.2),'storeroom',0)
door((7.4,6.35),1.0,'entrance'); door((3.0,4.8),0.85); door((3.0,6.35),0.85); door((6.3,4.8),0.85); door((9.1,4.8),0.9)
door((11.5,8.9),0.8); door((13.75,8.9),0.8); door((15.35,8.9),0.75); door((11.7,6.6),0.85)
# ---- unit 1 (SE)
w([(18.6,4.8),(29.08,4.8)],t)        # hall south wall
w([(26.2,6.35),(29.08,6.35)],t)      # hall / B2'
w([(25.6,1.4),(25.6,4.8)],t)         # B3'/B1'
w([(22.2,0.13),(22.2,4.8)],t)        # living / B3'
w([(X,4.8),(18.6,4.8)],0)            # kitchen open to living
w([(18.6,4.8),(18.6,7.6)],t)
w([(X,7.6),(18.6,7.6)],t)
w([(X,8.9),(20.01,8.9)],tb)
w([(18.5,8.9),(18.5,11.5)],t)
lab((27.7,3.2),'bedroom',1); lab((27.5,9.5),'bedroom',1); lab((23.9,2.6),'bedroom',1)
lab((24.0,5.6),'corridor',1); lab((19.3,2.6),'living',1); lab((17.5,6.2),'kitchen',1)
lab((17.5,10.2),'bathroom',1); lab((19.25,10.2),'storeroom',1)
door((23.0,6.35),1.0,'entrance'); door((27.7,4.8),0.85); door((27.5,6.35),0.85); door((23.9,4.8),0.85); door((20.5,4.8),0.9)
door((17.25,8.9),0.8); door((19.25,8.9),0.75); door((18.6,6.6),0.85)

# ---------- evaluation
P=Polygon([loc(p) for p in d['outline']])
inner=P.buffer(-F,join_style=2)
cores=[Polygon([loc(p) for p in c['polygon']]) for c in d['cores']]
wallgeom=unary_union([LineString(p).buffer(th/2,cap_style=2,join_style=2) for p,th in W if th>0])
zero=[LineString(p) for p,th in W if th==0]
free=inner.difference(wallgeom).difference(unary_union(cores))
# split by zero walls
if zero:
    from shapely.ops import split
    parts=[]
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for z in zero:
        new=[]
        for g in geoms:
            new+= list(split(g,z.buffer(1e-4) if False else z).geoms)
        geoms=new
else:
    geoms=list(free.geoms)
geoms=[g for g in geoms if g.area>0.01]
tot={}
used=set()
for p,ty,u in L:
    pt=Point(p); hit=[i for i,g in enumerate(geoms) if g.contains(pt)]
    if not hit: print('LABEL MISS',p,ty,u); continue
    i=hit[0]
    if i in used: print('DOUBLE',p,ty,u)
    used.add(i); a=geoms[i].area
    print(f'{str(u):4} {ty:10} {a:6.2f}  at {p}')
    tot[u]=tot.get(u,0)+a
for i,g in enumerate(geoms):
    if i not in used: print('UNLABELED',round(g.area,2),g.representative_point())
tg={x['unit_index']:x['net_area'] for x in d['programme']}
for u in sorted(tot,key=str):
    print('unit',u,round(tot[u],1),'target',tg.get(u))
# door check
for p,wd,k in D:
    pt=Point(p)
    near=[(LineString(pp).distance(pt),th) for pp,th in W]
    m=min(near)
    if m[0]>0.02: print('DOOR off wall',p)
json.dump({'W':W,'L':L,'D':D,'F':F},open('local.json','w'))
out={"facade":F,
 "walls":[{"path":[glob(q) for q in p],"thickness":th} for p,th in W],
 "labels":[dict({"at":glob(p),"type":ty},**({"unit":u} if u is not None else {})) for p,ty,u in L],
 "doors":[{"at":glob(p),"width":wd,"kind":k} for p,wd,k in D]}
open('layout.json','w').write(json.dumps(out))
