import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.ops import polygonize
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=[[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
a=math.atan2(13.92-16.51,11.03-4.05)
def inv(u,v):
    x,y=u-2.05,v+3.34
    return [round(x*math.cos(a)-y*math.sin(a),2), round(x*math.sin(a)+y*math.cos(a),2)]
F=0.4
walls=[]  # (path in uv, t)
def W(path,t=0.12): walls.append((path,t))
# core ring
W([(6.75,6.38),(9.40,6.38),(9.40,11.11),(6.75,11.11),(6.75,6.38)],0.22)
W([(9.40,2.95),(9.40,6.38)],0.2)
W([(9.40,11.11),(9.40,13.5)],0.2)
W([(6.75,11.11),(6.75,13.4)])
# west unit
W([(4.6,6.38),(6.75,6.38)])
W([(4.6,0.9),(4.6,9.9)])
W([(0.2,9.9),(6.75,9.9)])
W([(0.2,7.66),(4.6,7.66)])
W([(0.2,4.06),(4.6,4.06)])
W([(2.64,2.35),(2.64,4.06)])
# east unit
W([(9.40,8.77),(17.0,8.77)])
W([(9.40,10.14),(18.95,10.14)])
W([(17.0,8.77),(17.0,10.14)])
W([(13.06,10.14),(13.06,15.4)])
W([(15.92,10.14),(15.92,15.4)])
W([(13.55,2.95),(13.55,8.77)])
W([(9.40,6.26),(13.55,6.26)])
W([(12.06,6.26),(12.06,8.77)])
W([(13.55,4.66),(16.45,4.66)])
labels=[
 ((7.0,3.5),'living',1),((3.6,2.0),'kitchen',1),((1.5,3.3),'balcony',1),((2.5,5.8),'bedroom',1),
 ((2.5,8.8),'bathroom',1),((5.6,8.0),'corridor',1),((3.0,11.5),'bedroom',1),((8.0,12.2),'storeroom',1),
 ((11.2,12.6),'bedroom',0),((14.5,12.6),'bedroom',0),((17.3,12.6),'bedroom',0),((13.0,9.45),'corridor',0),
 ((11.5,4.8),'kitchen',0),((10.8,7.5),'bathroom',0),((12.8,7.5),'bathroom',0),((16.0,6.7),'living',0),((15.3,3.6),'balcony',0)]
doors=[((6.75,7.3),1.0,'entrance'),((5.6,6.38),0.9,'room'),((4.6,2.6),0.9,'room'),((4.6,7.0),0.9,'room'),
 ((4.6,8.9),0.9,"room"),((5.65,9.9),0.9,'room'),((6.75,12.2),0.9,"room"),((1.5,4.06),0.9,'room'),((2.64,3.3),0.9,"room"),
 ((9.40,9.45),1.0,'entrance'),((10.8,8.77),0.9,"room"),((12.8,8.77),0.9,"room"),((11.3,10.14),0.9,'room'),((14.5,10.14),0.9,'room'),
 ((16.45,10.14),0.9,'room'),((17.0,9.45),0.9,'room'),((13.55,5.45),0.9,'room'),((13.55,3.95),0.9,"room"),((15.0,4.66),0.9,'room')]
out={"facade":F,
 "walls":[{"path":[inv(*p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=inv(*p),type=ty,**({"unit":un} if un is not None else {})) for p,ty,un in labels],
 "doors":[{"at":inv(*p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
# local area estimate
ol=Polygon(O); inner=ol.buffer(-F,join_style=2)
wallg=unary_union([LineString([inv(*q) for q in path]).buffer(t/2,cap_style=2,join_style=2) for path,t in walls]+[Polygon(C)])
free=inner.difference(wallg)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
for p,ty,un in labels:
    pt=Point(inv(*p))
    for g in polys:
        if g.contains(pt):
            print(ty,un,round(g.area,2)); tot[un]=tot.get(un,0)+(g.area if ty!='balcony' else 0)
print(tot, 'unlabeled',[round(g.area,2) for g in polys if not any(g.contains(Point(inv(*p))) for p,_,_ in labels)])
