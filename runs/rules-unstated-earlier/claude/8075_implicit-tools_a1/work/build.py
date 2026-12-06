import json
from tf import toG, toL
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
inp={"outline": [[3.86, 0.09], [3.47, 0.0], [0.0, 15.16], [0.38, 15.25], [0.41, 15.12], [4.81, 16.13], [5.22, 15.87], [5.27, 15.67], [7.83, 16.26], [9.38, 16.62], [12.0, 17.21], [12.0, 17.22], [11.96, 17.41], [12.22, 17.81], [16.61, 18.82], [16.58, 18.98], [16.99, 19.07], [20.46, 3.92], [20.05, 3.82], [20.02, 3.93], [15.99, 3.01], [15.77, 3.14], [15.72, 3.17], [14.82, 2.96], [8.89, 1.61], [8.1, 1.42], [8.02, 1.31], [7.92, 1.15], [3.83, 0.21]]}
st=Polygon([[11.43, 12.27], [12.26, 8.67], [9.63, 8.06], [9.63, 8.08], [8.69, 7.86], [7.87, 11.45]],[[[10.91, 9.52], [10.6, 10.85], [10.61, 10.86], [10.59, 10.95], [9.21, 10.63], [9.23, 10.54], [9.22, 10.54], [9.53, 9.2]]])
el=Polygon([[10.74, 9.62], [9.6, 9.36], [9.32, 10.56], [10.46, 10.82]])
F=0.3
X0=5.2; B=3.95
W=[ # local paths, thickness
 ([(X0,0.45),(X0,14.9)],0.2),
 ([(X0,B),(17.3,B)],0.2),
 ([(10.61,B),(10.61,10.27),(10.25,10.27),(10.25,14.72)],0.2),
 # core walls west/north/south facing corridor? no: corridor touches core. core-unit only via above
 # unit0
 ([(0.15,3.6),(X0,3.6)],0.12),
 ([(2.6,3.6),(2.6,7.6)],0.1),
 ([(0.15,6.4),(2.6,6.4)],0.1),
 ([(0.15,7.6),(X0,7.6)],0.12),
 ([(0.15,10.2),(X0,10.2)],0.0),
 # unit1
 ([(7.5,0.5),(7.5,2.45)],0.1),
 ([(X0,2.45),(7.5,2.45)],0.1),
 ([(7.5,2.45),(7.5,B)],0.0),
 ([(10.3,0.5),(10.3,B)],0.0),
 # unit2
 ([(12.7,B),(12.7,10.31)],0.12),
 ([(10.61,8.0),(12.7,8.0)],0.1),
 ([(10.61,10.31),(12.7,10.31)],0.12),
 ([(12.7,7.2),(17.3,7.2)],0.12),
 ([(12.7,10.31),(17.3,10.31)],0.0),
]
L=[((2.7,1.9),'bedroom',0),((1.4,5.0),'bathroom',0),((1.4,7.0),'storeroom',0),((3.9,5.6),'corridor',0),
   ((2.7,8.9),'kitchen',0),((2.7,12.6),'living',0),
   ((6.4,1.6),'bathroom',1),((6.4,3.2),'corridor',1),((8.9,2.3),'kitchen',1),((13.7,2.3),'living',1),
   ((11.7,6.0),'corridor',2),((11.7,9.1),'bathroom',2),((14.9,5.6),'bedroom',2),((14.9,8.7),'kitchen',2),((13.5,12.7),'living',2),
   ((6.1,9.0),'corridor',None)]
D=[((X0,7.0),1.0,'entrance'),((6.4,B),1.0,'entrance'),((10.61,5.3),1.0,'entrance'),
   ((3.9,3.6),0.8,'room'),((2.6,5.0),0.8,'room'),((2.6,7.0),0.7,'room'),((3.9,7.6),0.9,'room'),
   ((6.4,2.45),0.8,'room'),
   ((12.7,5.6),0.8,'room'),((11.7,8.0),0.8,'room'),((12.7,7.65),0.9,'room')]
out={"facade":F,"walls":[{"path":[list(toG(p)) for p in path],"thickness":t} for path,t in W],
 "labels":[dict({"at":list(toG(p)),"type":ty},**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":list(toG(p)),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('layout.json','w'))
# check
O=Polygon(inp['outline'])
inner=O.buffer(-F,join_style=2)
ws=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in out['walls']]
free=inner.difference(unary_union(ws)).difference(Polygon(st.exterior))
parts=list(free.geoms)
tot={}
for l in out['labels']:
    pt=Point(l['at']); hit=[p for p in parts if p.contains(pt)]
    a=hit[0].area if hit else None
    print(l['type'],l.get('unit'),round(a,2) if a else 'NONE')
    tot[l.get('unit')]=tot.get(l.get('unit'),0)+(a or 0)
print(tot)
lab=[Point(l['at']) for l in out['labels']]
for p in parts:
    if not any(p.contains(q) for q in lab): print('unlabeled',round(p.area,2),p.representative_point())
