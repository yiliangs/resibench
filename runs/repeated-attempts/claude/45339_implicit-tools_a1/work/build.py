from geo import *
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, polygonize
F=0.4
W=[]  # (pathlocal, t)
def w(p,t): W.append((p,t))
# demising / core walls
w([(8.15,4.845),(20.9,4.845)],0.25)
w([(9.8,7.595),(18.0,7.595)],0.25)
w([(9.925,4.845),(9.925,7.595)],0.25)
w([(18.0,4.845),(18.0,7.595)],0.25)
# unit 0
w([(11.0,1.9),(20.9,1.9)],0.12)
w([(11.0,-1.7),(11.0,1.9)],0.12)
w([(12.0,1.9),(12.0,4.845)],0.12)
w([(15.0,-1.7),(15.0,1.9)],0.12)
w([(16.0,1.9),(16.0,4.845)],0.12)
w([(18.0,1.9),(18.0,4.845)],0.12)
w([(8.5,2.9),(8.5,1.9),(11.0,1.9)],0)
# unit 1
w([(18.0,7.595),(18.0,9.8)],0.12)
w([(18.0,6.6),(22.1,6.6)],0.12)
w([(12.2,11.2),(22.1,11.2)],0.12)
w([(12.2,7.595),(12.2,16.5)],0.12)
w([(8.0,11.2),(12.2,11.2)],0)
w([(15.3,11.2),(15.3,16.5)],0.12)
w([(18.4,11.2),(18.4,16.5)],0.12)
w([(12.2,9.8),(15.0,9.8)],0.12)
w([(16.6,9.8),(22.1,9.8)],0.12)
w([(15.0,7.595),(15.0,9.8)],0.12)
w([(16.6,7.595),(16.6,9.8)],0.12)
w([(19.5,9.8),(19.5,11.2)],0.12)
L=[((7,0.5),'living',0),((10,3.5),'kitchen',0),((13,0),'bedroom',0),((17.5,0),'bedroom',0),
   ((14,3.3),'corridor',0),((17,3.3),'bathroom',0),((19.2,3.3),'balcony',0),
   ((10,13.5),'living',1),((10.5,9.5),'kitchen',1),((13.7,13.5),'bedroom',1),((16.8,13.5),'bedroom',1),
   ((20,13.5),'bedroom',1),((19.8,8.2),'bedroom',1),((19.8,5.8),'balcony',1),((13.6,8.7),'bathroom',1),
   ((17.3,8.7),'bathroom',1),((14,10.5),'corridor',1),((20.5,10.5),'storeroom',1),((15.7,6.2),'corridor',None)]
D=[((14.5,4.845),1.0,'entrance'),((12.0,3.3),0.9,'room'),((13.0,1.9),0.8,'room'),((15.47,1.9),0.8,'room'),
   ((16.0,3.3),0.8,'room'),((19.2,1.9),0.9,'room'),
   ((15.8,7.595),1.0,'entrance'),((12.2,10.5),0.9,'room'),((13.0,11.2),0.8,'room'),((16.0,11.2),0.8,'room'),
   ((18.9,11.2),0.8,'room'),((18.6,9.8),0.8,'room'),((13.6,9.8),0.8,'room'),((17.3,9.8),0.7,'room'),
   ((19.5,10.5),0.7,'room'),((20.5,6.6),0.9,'room')]
out={"facade":F,
 "walls":[{"path":[list(toW(p)) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict(at=list(toW(a)),type=ty,**({} if u is None else {"unit":u})) for a,ty,u in L],
 "doors":[{"at":list(toW(a)),"width":wd,"kind":k} for a,wd,k in D]}
json.dump(out,open('layout.json','w'))
# check
outl=Polygon(d['outline']); inner=outl.buffer(-F,join_style=2)
core=Polygon(d['cores'][0]['polygon'])
wl=[LineString(x['path']).buffer(x['thickness']/2,cap_style=2,join_style=2) for x in out['walls'] if x['thickness']>0]
lines=[LineString(x['path']) for x in out['walls']]
free=inner.difference(unary_union(wl+[core]))
# split with zero lines
import shapely
pieces=list(polygonize(unary_union([free.boundary]+[l for l,x in zip(lines,out['walls']) if x['thickness']==0])))
pieces=[p for p in pieces if free.contains(p.representative_point())]
tot={}
used=set()
for lab in out['labels']:
    pt=Point(lab['at']); hit=[i for i,p in enumerate(pieces) if p.contains(pt)]
    a=pieces[hit[0]].area if hit else None
    if hit: used.add(hit[0])
    print(lab['type'],lab.get('unit'),round(a,2) if a else 'NONE')
    if a and lab['type']!='balcony': tot[lab.get('unit')]=tot.get(lab.get('unit'),0)+a
print(tot)
for i,p in enumerate(pieces):
    if i not in used and p.area>0.05: print('unlabelled',round(p.area,2),[toL(c) for c in list(p.exterior.coords)[:4]])
