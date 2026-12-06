import json,math,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.load(open('tools/input.json'))
a=math.atan2(5.93,9.38); c,s=math.cos(a),math.sin(a)
def toG(p): return [round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2)]
def toL(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
F=float(sys.argv[1]) if len(sys.argv)>1 else 0.4
DW=0.25; PW=0.12; SW=0.15
W=[]  # local walls
def w(pts,t=PW): W.append((pts,t))
# --- public / demising
w([(15.6,3.705),(22.74,3.705)],DW)
w([(12.45,2.9),(15.6,2.9)],DW)
w([(15.6,6.705),(22.74,6.705)],DW)
w([(15.6,2.9),(15.6,6.705)],DW)
# --- unit 0 (south)
w([(17.2,3.705),(17.2,-4.3)],0.2)            # hall east
w([(17.2,0.6),(22.74,0.6)])              # bedroom2 south
w([(15.53,2.9),(15.53,-4.3)],0.2)             # hall west below recess
w([(13.2,-4.3),(19.0,-4.3)],0.2)             # bedroom1 north
w([(19.0,-4.3),(19.0,-8.4)])             # bedroom1 east
w([(17.2,-2.5),(24.5,-2.5)],0)           # kitchen/living open
# --- unit 1 (north)
w([(17.2,6.705),(17.2,16.2)],0.15)            # hall east
w([(15.6,6.705),(15.6,18.8)],0.15)            # hall west
w([(12.3,8.4),(15.6,8.4)])               # bed3 / bath
w([(11.9,11.75),(15.6,11.75)])           # bath / bed2
w([(11.7,15.2),(15.6,15.2)])             # bed2 / shower
w([(15.6,16.2),(22.9,16.2)][:1]+[(17.2,16.2)])  # hall top
w([(17.2,8.27),(22.9,8.27)],0.3)         # storeroom / kitchen covering shaft D
w([(17.2,10.4),(22.9,10.4)],0)           # kitchen / living open
w([(17.2,14.5),(22.9,14.5)])             # living / bedroom
w([(17.2,14.5),(17.2,18.8)])             # bedroom west (vs storeroom)
# shaft rings
for co in d['cores']:
    if co['type']!='shaft': continue
    P=Polygon([toL(p) for p in co['polygon']])
    if P.bounds[3]-P.bounds[1]<0.2: continue  # D inside wall
    R=P.buffer(SW/2,join_style=2)
    W.append((list(R.exterior.coords),SW))
labels=[
 ((16.7,5.2),'corridor',None),
 ((14.0,1.8),'bathroom',0),((16.4,0.0),'corridor',0),((19.8,2.0),'bedroom',0),
 ((14.5,-3.0),'bathroom',0),((20.5,-1.0),'kitchen',0),((21.5,-5.0),'living',0),((16.5,-6.5),'bedroom',0),
 ((14.0,6.0),'bedroom',1),((14.5,10.0),'bathroom',1),((14.0,13.5),'bedroom',1),((14.5,16.5),'bathroom',1),
 ((16.4,11.0),'corridor',1),((16.4,17.5),'storeroom',1),((19.0,7.5),'storeroom',1),((19.5,9.4),'kitchen',1),
 ((19.5,12.5),'living',1),((19.5,16.5),'bedroom',1),
]
doors=[
 ((16.4,3.705),1.0,'entrance'),((16.4,6.705),1.0,'entrance'),
 ((15.53,1.8),0.8,'room'),((17.2,2.0),0.8,'room'),((17.2,-1.0),0.9,'room'),((17.2,-3.4),0.9,'room'),
 ((16.4,-4.3),0.8,'room'),((15.53,-3.0),0.8,'room'),
 ((15.6,7.6),0.8,'room'),((15.6,10.0),0.8,'room'),((15.6,13.5),0.8,'room'),((15.6,15.7),0.8,'room'),
 ((16.4,16.2),0.8,'room'),((17.2,7.5),0.8,'room'),((17.2,9.4),0.9,'room'),((17.2,12.0),0.9,'room'),((17.2,15.4),0.8,'room'),
]
# ---- evaluate in local frame
O=Polygon([toL(p) for p in d['outline']])
inner=O.buffer(-F,join_style=2)
cores=unary_union([Polygon([toL(p) for p in co['polygon']]) for co in d['cores']])
bands=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0])
free=inner.difference(bands).difference(cores)
lines=unary_union([LineString(p) for p,t in W if t==0]+[g.exterior for g in ([free] if free.geom_type=='Polygon' else free.geoms)]+[i for g in ([free] if free.geom_type=='Polygon' else free.geoms) for i in g.interiors])
faces=[f for f in polygonize(lines) if free.contains(f.representative_point())]
tot={}
used=set()
for (pt,ty,u) in labels:
    P=Point(pt); hit=[i for i,f in enumerate(faces) if f.contains(P)]
    if not hit: print('LABEL MISS',pt,ty,u); continue
    i=hit[0]; used.add(i); f=faces[i]
    b=f.bounds
    print(f'{ty:10s} u{u} area {f.area:6.2f}  bbox {b[2]-b[0]:.2f}x{b[3]-b[1]:.2f}')
    if u is not None and ty!='balcony': tot[u]=tot.get(u,0)+f.area
for i,f in enumerate(faces):
    if i not in used and f.area>0.05: print('UNUSED',round(f.area,2),f.representative_point())
print(tot, 'targets 102 116')
out={"facade":F,
 "walls":[{"path":[toG(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict({"at":toG(pt),"type":ty},**({"unit":u} if u is not None else {})) for pt,ty,u in labels],
 "doors":[{"at":toG(pt),"width":wd,"kind":k} for pt,wd,k in doors]}
json.dump(out,open('layout.json','w'))
# door check
lab_of={}
for (pt,ty,u) in labels:
    for i,f in enumerate(faces):
        if f.contains(Point(pt)): lab_of[i]=f'{ty}/{u}'
def face_at(p):
    for i,f in enumerate(faces):
        if f.contains(Point(p)): return lab_of.get(i,'UNLAB')
    return 'NONE'
import numpy as np
for (pt,wd,k) in doors:
    best=None
    for pts,t in W:
        L=LineString(pts)
        dd=L.distance(Point(pt))
        if dd<1e-6 and t>0: best=(L,t);break
    if not best: print('door not on wall',pt);continue
    L,t=best; s0=L.project(Point(pt))
    p1=np.array(L.interpolate(s0-0.01).coords[0]); p2=np.array(L.interpolate(s0+0.01).coords[0])
    tv=(p2-p1)/np.linalg.norm(p2-p1); nv=np.array([-tv[1],tv[0]])
    res=[]
    for sg in (1,-1):
        sides=set(face_at(np.array(pt)+sg*nv*(t/2+0.05)+e*tv*wd/2) for e in (-1,0,1))
        res.append(sides)
    print(k,pt,res)
