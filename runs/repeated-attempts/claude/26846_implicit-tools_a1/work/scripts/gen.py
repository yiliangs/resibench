import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
O=[[1.73, 13.11], [2.0, 13.32], [2.63, 13.8], [0.13, 17.07], [0.0, 17.24], [2.11, 18.86], [2.28, 18.63], [2.58, 18.86], [4.94, 20.67], [4.93, 20.68], [5.04, 20.77], [5.05, 20.75], [8.6, 23.47], [8.6, 23.48], [8.9, 23.71], [12.08, 19.56], [12.09, 19.57], [12.17, 19.47], [12.3, 19.57], [14.21, 17.07], [14.57, 17.34], [14.74, 17.48], [14.73, 17.5], [15.03, 17.73], [15.05, 17.71], [15.29, 17.41], [15.28, 17.4], [17.09, 15.04], [16.79, 14.81], [16.4, 14.51], [16.26, 14.41], [18.17, 11.91], [18.03, 11.8], [18.12, 11.7], [22.2, 6.36], [22.14, 6.32], [22.15, 6.31], [21.38, 5.73], [13.94, 0.03], [13.94, 0.04], [13.89, 0.0], [10.52, 4.39], [9.19, 3.37], [6.33, 7.11], [6.51, 7.24], [4.77, 9.52], [4.61, 9.4], [4.59, 9.38]]
CORE=[[14.98, 17.17], [16.55, 15.11], [15.14, 14.04], [14.16, 13.28], [12.58, 15.33], [13.65, 16.15]]
a=math.atan2(6.36,8.31); c,s=math.cos(a),math.sin(a)
def W(U,V):
    u=U+9.34; v=V-8.45
    return [round(u*c-v*s,2), round(u*s+v*c,2)]
F=0.3
D=0.25; I=0.12
E=13.6  # east beyond facade
walls=[  # (path local, thickness)
 # demising
 ([(0,13.105),(E,13.105)],D),
 ([(6.6,10.265),(E,10.265)],D),
 ([(6.6,10.265),(6.6,13.105)],D),
 # south unit
 ([(5.1,0),(5.1,13.105)],I),
 ([(1.5,4.0),(5.1,4.0)],I),
 ([(0,7.0),(5.1,7.0)],I),
 ([(0,9.75),(5.1,9.75)],0.15),
 ([(3.9,9.75),(3.9,13.105)],I),
 ([(5.1,3.0),(6.6,3.0)],I),
 ([(6.6,3.0),(6.6,10.265)],I),
 ([(6.6,5.8),(8.9,5.8)],I),
 ([(8.9,5.8),(E,5.8)],0),
 ([(8.9,5.8),(8.9,10.265)],I),
 ([(6.6,7.6),(8.9,7.6)],I),
 # north unit
 ([(6.2,13.105),(6.2,17.81),(4.8,17.81)],I),
 ([(6.2,17.6),(8.0,17.6)],I),
 ([(8.0,13.105),(8.0,22.0)],I),
 ([(0.5,17.81),(4.8,17.81)],0),
 ([(4.8,17.81),(4.8,22.0)],I),
 ([(8.0,16.6),(E,16.6)],I),
 ([(8.0,19.0),(E,19.0)],0.15),
]
labels=[
 ((3.3,2.0),'bedroom',0),((3.3,5.5),'bedroom',0),((2.5,8.6),'bedroom',0),
 ((1.8,11.7),'balcony',0),((4.5,11.7),"storeroom",0),((5.85,8.0),'corridor',0),
 ((9.0,2.5),'living',0),((10.5,8.0),'kitchen',0),((7.75,6.7),'bathroom',0),((7.75,8.9),'bathroom',0),
 ((8.3,11.7),'corridor',None),
 ((3.0,15.4),'living',1),((3.0,19.7),'kitchen',1),((6.4,19.7),'bedroom',1),((7.1,15.4),'corridor',1),
 ((10.0,14.8),'bedroom',1),((10.0,17.8),'bathroom',1),((10.0,20.3),'balcony',1),
]
doors=[
 ((6.6,11.7),1.0,'entrance'),((7.33,13.105),0.9,'entrance'),
 ((5.1,3.5),0.8,'room'),((5.1,5.5),0.8,'room'),((5.1,8.6),0.8,'room'),((5.1,11.7),0.8,'room'),
 ((2.0,9.75),0.9,'room'),((5.85,3.0),0.9,'room'),((6.6,6.7),0.7,'room'),((6.6,8.9),0.8,'room'),
 ((6.2,15.4),0.9,'room'),((7.1,17.6),0.8,'room'),((8.0,14.8),0.8,'room'),((8.0,17.1),0.8,'room'),((8.0,20.3),0.9,'room'),
]
out={"facade":F,
 "walls":[{"path":[W(*p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=W(*p),type=t,**({} if u is None else {"unit":u})) for p,t,u in labels],
 "doors":[{"at":W(*p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
# check
op=Polygon(O); inner=op.buffer(-F,join_style=2)
ws=[LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2) for w in out['walls']]
free=inner.difference(unary_union(ws)).difference(Polygon(CORE))
polys=list(free.geoms)
tot={}
used=set()
for l in out['labels']:
    p=Point(l['at']); hit=[i for i,q in enumerate(polys) if q.contains(p)]
    ar=polys[hit[0]].area if hit else None
    if hit: used.add(hit[0])
    print(l.get('unit'),l['type'],round(ar,2) if ar else 'MISS')
    if ar and l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+ar
print(tot)
for i,q in enumerate(polys):
    if i not in used: print('unused',round(q.area,3),q.representative_point())
