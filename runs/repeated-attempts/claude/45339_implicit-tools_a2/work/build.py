from geo import *
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
F=0.4
W=[ # local coords: path, t
 ([(9.9,4.93),(20.6,4.93)],.25),
 ([(9.99,4.93),(9.99,7.72)],.1),
 ([(9.8,7.72),(15.1,7.72)],.3),
 ([(15.1,4.93),(15.1,10.6)],.25),
 # unit0
 ([(13.3,4.93),(13.3,1.3),(20.6,1.3)],.12),
 ([(15.0,1.3),(15.0,-1.7)],.12),
 ([(15.0,4.93),(15.0,2.5),(17.3,2.5)],.12),
 ([(17.3,4.93),(17.3,1.3)],.12),
 ([(11.0,4.93),(11.0,2.0),(6.3,2.0)],0),
 ([(6.9,-1.7),(6.9,2.1)],.15),
 # unit1
 ([(13.4,7.72),(13.4,16.5)],.12),
 ([(13.4,10.6),(15.1,10.6)],.12),
 ([(13.4,12.4),(21.7,12.4)],.12),
 ([(17.3,12.4),(17.3,16.5)],.12),
 ([(18.2,4.93),(18.2,12.4)],.12),
 ([(18.2,8.9),(21.7,8.9)],.12),
 ([(16.5,7.6),(18.2,7.6)],.12),
 ([(16.5,7.6),(16.5,11.2),(18.2,11.2)],.12),
 ([(16.5,4.93),(16.5,6.4),(18.2,6.4)],.12),
 ([(8.3,11.5),(9.3,11.5),(9.3,16.5)],.15),
 ([(11.0,7.7),(11.0,10.3),(8.2,10.3)],0),
]
L=[ ((11.5,-0.2),'living',0),((9.5,3.5),'kitchen',0),((5.8,0.2),'balcony',0),((14.1,3.0),'corridor',0),
 ((16.1,3.6),'bathroom',0),((18.8,3.0),'bedroom',0),((17.5,0.0),'bedroom',0),
 ((14.1,6.3),'corridor',None),
 ((11.5,14.0),'living',1),((9.7,9.0),'kitchen',1),((7.9,13.7),'balcony',1),((15.8,9.0),'corridor',1),
 ((14.2,9.2),'bathroom',1),((17.3,9.3),'bathroom',1),((17.3,5.7),'storeroom',1),
 ((19.8,7.0),'bedroom',1),((19.8,10.6),'bedroom',1),((19.4,14.3),'bedroom',1),((15.3,14.3),'bedroom',1)]
D=[((14.15,4.93),1.0,'entrance'),((15.1,6.3),1.0,'entrance'),
 ((13.3,2.2),0.9,'room'),((6.9,0.3),0.9,'room'),((16.15,2.5),0.8,'room'),((17.3,1.9),0.8,'room'),((16.2,1.3),0.8,'room'),
 ((15.1,9.0),0.8,'room'),((16.5,9.3),0.8,'room'),((16.5,5.7),0.7,'room'),((18.2,7.0),0.8,'room'),((18.2,11.8),0.8,'room'),
 ((17.75,12.4),0.8,'room'),((15.9,12.4),0.8,'room'),((13.4,11.5),0.9,'room'),((9.3,13.5),0.9,'room')]
out={"facade":F,"walls":[{"path":[toG(p) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict(at=toG(a),type=ty,**({} if u is None else {"unit":u})) for a,ty,u in L],
 "doors":[{"at":toG(a),"width":w,"kind":k} for a,w,k in D]}
json.dump(out,open('layout.json','w'))
# emulate
P=Polygon(O); I=P.buffer(-F,join_style=2)
solids=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in out['walls'] if w['thickness']>0]
free=I.difference(unary_union(solids)).difference(Polygon(C))
lines=[LineString(w['path']) for w in out['walls'] if w['thickness']==0]
from shapely.ops import split
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
for ln in lines:
  ng=[]
  for g in geoms:
    r=split(g,ln); ng+=list(r.geoms)
  geoms=ng
tot={}
used=set()
for l in out['labels']:
  pt=Point(l['at']); g=[i for i,x in enumerate(geoms) if x.contains(pt)]
  if not g: print('LABEL MISS',l); continue
  used.add(g[0]); a=geoms[g[0]].area
  print(l['type'],l.get('unit'),round(a,1))
  if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+a
print(tot)
for i,x in enumerate(geoms):
  if i not in used: print('unused',round(x.area,2),[toL(p) for p in list(x.exterior.coords)[:4]] if x.geom_type=='Polygon' else x.geom_type)
names={}
for l in out['labels']:
  pt=Point(l['at'])
  for i,x in enumerate(geoms):
    if x.contains(pt): names[i]=f"{l['type']}{l.get('unit','P')}"
for d in out['doors']:
  pt=Point(d['at'])
  inw=any(LineString(w['path']).buffer(w['thickness']/2+0.01).contains(pt) for w in out['walls'] if w['thickness']>0)
  near=[names.get(i,'?') for i,x in enumerate(geoms) if x.distance(pt)<0.2]
  print(d['kind'],inw,near)
