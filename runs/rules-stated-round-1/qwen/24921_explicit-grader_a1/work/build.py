import json
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize
from shapely import affinity

outline = [[7.8,0.05],[2.8,0.02],[0.14,0.0],[0.12,3.17],[0.12,3.63],[0.07,11.44],[0.04,15.79],[0.04,15.83],[0.0,22.4],[0.58,22.4],[0.57,22.95],[0.57,23.2],[0.78,23.21],[0.78,22.57],[6.02,22.6],[6.02,21.6],[6.03,21.35],[7.19,21.36],[7.81,21.36],[7.81,22.54],[7.8,23.4],[7.8,23.65],[7.08,23.65],[7.08,23.77],[8.25,23.78],[8.46,23.78],[10.0,23.79],[10.25,23.79],[10.46,23.8],[10.47,22.64],[14.35,22.66],[15.48,22.67],[15.48,23.16],[15.69,23.16],[15.7,22.49],[17.38,22.5],[17.42,16.44],[17.42,16.01],[17.46,9.17],[17.19,9.17],[15.78,9.16],[15.78,9.13],[15.61,9.13],[8.39,9.08],[8.14,9.08],[8.16,5.53],[8.17,3.44],[7.78,3.43]]
cores = [
 Polygon([[7.38,15.91],[8.76,15.91],[8.77,14.82],[7.95,14.81],[6.42,14.8],[6.3,14.8],[6.28,17.94],[7.36,17.95],[7.38,15.98]]),
 Polygon([[8.67,16.03],[7.48,16.03],[7.47,17.88],[8.66,17.89]]),
 Polygon([[8.11,14.53],[8.11,14.16],[8.06,14.16],[8.06,13.75],[7.96,13.75],[7.96,13.5],[6.57,13.49],[6.57,13.74],[6.43,13.74],[6.42,14.52],[6.56,14.52],[6.56,14.57],[7.95,14.58],[7.95,14.52]]),
]
O = Polygon(outline)
FAC = 0.45

walls = [
 ([[4.0,9.6],[8.16,9.6]],0.25),
 ([[4.0,9.6],[4.0,18.3]],0.25),
 ([[0,12.6],[4.0,12.6]],0.25),
 ([[6.18,13.39],[6.18,15.3]],0.2),
 ([[6.18,17.95],[6.18,18.3]],0.2),
 ([[6.18,13.39],[8.16,13.39]],0.2),
 ([[8.16,9.08],[8.16,13.6]],0.25),
 ([[8.16,13.6],[13.9,13.6]],0.2),
 ([[11.0,9.08],[11.0,13.6]],0.2),
 ([[13.9,9.08],[13.9,13.6]],0.2),
 ([[12.3,13.6],[12.3,17.5]],0.2),
 ([[10.0,14.7],[10.0,17.5]],0.2),
 ([[10.0,17.5],[12.3,17.5]],0.2),
 ([[12.3,17.5],[17.42,17.5]],0.2),
 ([[8.16,14.7],[8.87,14.7],[8.87,16.0],[8.77,16.0],[8.77,18.14],[10.0,18.14]],0.2),
 ([[6.18,18.14],[8.77,18.14]],0.2),
 ([[8.16,13.6],[8.16,14.7]],0.2),
 ([[10.0,14.7],[12.3,14.7]],0.2),
 ([[0,18.3],[2.6,18.3]],0.2),
 ([[2.6,18.3],[3.9,18.3]],0.0),
 ([[4.0,18.3],[10.0,18.3]],0.25),
 ([[2.9,18.3],[2.9,21.35]],0.2),
 ([[2.9,19.7],[10.0,19.7]],0.2),
 ([[7.3,19.7],[7.3,21.35]],0.2),
 ([[2.9,21.35],[6.02,21.35]],0.2),
 ([[10.0,17.5],[10.0,21.35]],0.0),
 ([[10.0,21.35],[10.0,23.33]],0.2),
 ([[7.81,21.35],[10.0,21.35]],0.2),
 ([[2.6,12.6],[2.6,18.3]],0.2),
 ([[2.6,14.0],[4.0,14.0]],0.2),
 ([[0,4.3],[7.8,4.3]],0.2),
 ([[4.0,0],[4.0,4.3]],0.2),
 ([[2.1,4.3],[2.1,7.0]],0.0),
 ([[2.1,7.0],[2.1,9.6]],0.2),
 ([[0,7.0],[2.1,7.0]],0.2),
 ([[7.25,0],[7.25,4.3]],0.2),
 ([[7.71,9.08],[7.71,9.6]],0.2),
 ([[0,9.6],[2.1,9.6]],0.2),
]

labels = [
 ((5.0,7.0),'living',0),
 ((1.2,5.8),'kitchen',0),
 ((1.2,8.3),'bathroom',0),
 ((2.0,2.5),'bedroom',0),
 ((5.6,2.5),'bedroom',0),
 ((1.3,15.0),'bedroom',1),
 ((3.25,12.9),'bathroom',1),
 ((3.25,16.5),'corridor',1),
 ((1.3,19.8),'bedroom',1),
 ((6.5,19.0),'corridor',1),
 ((5.0,20.5),'storeroom',1),
 ((8.6,20.5),'kitchen',1),
 ((9.1,22.3),'storeroom',1),
 ((13.5,20.0),'living',1),
 ((9.3,16.2),'corridor',1),
 ((11.2,16.0),'bathroom',1),
 ((9.5,11.5),'bedroom',1),
 ((12.5,11.5),'bedroom',1),
 ((15.5,15.0),'balcony',1),
 ((5.0,12.0),'corridor',None),
]

doors = [
 ((5.4,9.6),1.0,'entrance'),
 ((5.6,18.3),1.0,'entrance'),
 ((3.2,4.3),0.8,'room'),
 ((5.5,4.3),0.8,'room'),
 ((2.1,8.2),0.8,'room'),
 ((2.6,15.0),0.8,'room'),
 ((3.25,14.0),0.8,'room'),
 ((2.9,19.0),0.8,'room'),
 ((4.5,19.7),0.8,'room'),
 ((8.5,19.7),0.8,'room'),
 ((9.0,21.35),0.8,'room'),
 ((9.1,13.6),0.8,'room'),
 ((11.65,13.6),0.8,'room'),
 ((10.0,16.5),0.8,'room'),
 ((13.9,11.0),0.8,'room'),
 ((15.0,17.5),0.9,'room'),
]

# ---- build faces ----
facade_band = O.difference(O.buffer(-FAC))
solids = [facade_band] + cores
for path,t in walls:
    if t>0:
        solids.append(LineString(path).buffer(t/2, cap_style=2))
solid = unary_union(solids)
free = O.difference(solid)
faces = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]

# zero-thickness walls split faces
for path,t in walls:
    if t==0:
        ls = LineString(path)
        new=[]
        for f in faces:
            if f.intersects(ls):
                parts = f.difference(ls.buffer(0.001))
                new += [g for g in (parts.geoms if parts.geom_type=='MultiPolygon' else [parts]) if g.area>0.05]
            else:
                new.append(f)
        faces = new

print("plate", O.area, "facade band", facade_band.area)
assigned=[]
for f in faces:
    lab=None
    for (p,ty,u) in labels:
        if f.contains(Point(p)):
            lab=(ty,u); break
    assigned.append((f,lab))
    c=f.representative_point()
    print(f"face area={f.area:7.2f} at ({c.x:5.2f},{c.y:5.2f}) label={lab}")

net={0:0.0,1:0.0}
counts={0:{},1:{}}
for f,lab in assigned:
    if lab and lab[0]!='balcony':
        ty,u=lab
        if u is not None:
            net[u]+=f.area
            counts[u][ty]=counts[u].get(ty,0)+1
print("net areas:",net)
print("counts:",counts)
corr=sum(f.area for f,l in assigned if l and l[0]=='corridor' and l[1] is None)
print("public corridor area",corr,"share",corr/O.area)
covered = unary_union([f for f,_ in assigned]+solids).intersection(O).area
print("coverage", covered/O.area)
unlabeled=sum(f.area for f,l in assigned if l is None)
print("unlabeled face area",unlabeled)

out={"facade":FAC,
 "walls":[{"path":[[round(x,2),round(y,2)] for x,y in p],"thickness":t} for p,t in walls],
 "labels":[{"at":[round(p[0],2),round(p[1],2)],"type":ty,**({"unit":u} if u is not None else {})} for p,ty,u in labels],
 "doors":[{"at":[round(p[0],2),round(p[1],2)],"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'),indent=1)
print("wrote layout.json")
