import sys,json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
exec(open('build.py').read())
out={"facade":F,"walls":[{"path":[toG(p) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict({"at":toG(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":toG(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# evaluate in global
outline=Polygon(O)
inner=outline.buffer(-F,join_style=2)
cores=[Polygon(st,[[(10.91, 9.52), (10.6, 10.85), (10.61, 10.86), (10.59, 10.95), (9.21, 10.63), (9.23, 10.54), (9.22, 10.54), (9.53, 9.2)]]),Polygon([[10.74, 9.62], [9.6, 9.36], [9.32, 10.56], [10.46, 10.82]])]
wl=[]
for wd in out['walls']:
    t=wd['thickness'] or 0.002
    wl.append(LineString(wd['path']).buffer(t/2,cap_style=2,join_style=2))
walls=unary_union(wl)
free=inner.difference(unary_union(cores)).difference(walls)
faces=list(free.geoms) if hasattr(free,'geoms') else [free]
area={}
used=set()
for l in out['labels']:
    p=Point(l['at']); hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if not hit: print('LABEL NOT IN FACE',l); continue
    i=hit[0]
    if i in used: print('DUP face',l)
    used.add(i)
    a=faces[i].area; print(l['type'],l.get('unit'),round(a,2))
    if l['type']!='balcony': area[l.get('unit')]=area.get(l.get('unit'),0)+a
for i,f in enumerate(faces):
    if i not in used and f.area>0.05: print('unlabeled face',round(f.area,2),f.representative_point())
print({k:round(v,1) for k,v in area.items()})
cov=outline.area-sum(faces[i].area for i in range(len(faces)) if i not in used)
print('coverage',cov/outline.area)
for d in out['doors']:
    p=Point(d['at']); print('door ok' if walls.buffer(0.01).contains(p) else 'DOOR OFF',d['at'])
