import json,sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from geo import outline, cores
lay=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
O=Polygon(outline)
inner=O.buffer(-lay['facade'],join_style=2)
solids=[]
zero=[]
for w in lay['walls']:
    ls=LineString(w['path'])
    if w['thickness']==0: zero.append(ls)
    else: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
C=[Polygon(c['polygon']) for c in cores]
free=inner.difference(unary_union(solids+C))
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
# split by zero lines
for z in zero:
    ng=[]
    for g in geoms:
        if g.intersects(z):
            r=split(g,z); ng+=list(r.geoms)
        else: ng.append(g)
    geoms=ng
geoms=[g for g in geoms if g.area>1e-4]
used=set(); areas={}; 
for l in lay['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(geoms) if g.contains(p)]
    if len(hit)!=1: print('LABEL PROBLEM',l,hit); continue
    i=hit[0]
    if i in used: print('DUP label',l)
    used.add(i); g=geoms[i]
    u=l.get('unit','pub'); areas.setdefault(u,[]).append((l['type'],round(g.area,2)))
    # touches core?
    if u!='pub':
        for c in C:
            if g.distance(c)<1e-3: print('UNIT TOUCHES CORE',l)
for i,g in enumerate(geoms):
    if i not in used: print('unlabelled',round(g.area,3),g.representative_point())
prog={0:63,1:70,2:53,3:70,4:53,5:63}
for u in sorted(areas,key=str):
    s=sum(a for _,a in areas[u])
    print(u,round(s,1),prog.get(u),areas[u])
# doors: check in some wall
for d in lay['doors']:
    p=Point(d['at'])
    ok=any(s.buffer(0.01).contains(p) for s in solids)
    if not ok: print('door not in wall',d)
import math
lab_of={}
for l in lay['labels']:
    p=Point(l['at'])
    for i,g in enumerate(geoms):
        if g.contains(p): lab_of[i]=f"{l['type']}{l.get('unit','P')}"
for d in lay['doors']:
    p=Point(d['at'])
    for w in lay['walls']:
        if w['thickness']==0: continue
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            s=LineString([a,b])
            if s.distance(p)<0.02:
                dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); dx/=L; dy/=L
                nx,ny=-dy,dx; off=w['thickness']/2+0.05
                res=[]
                for sg in (1,-1):
                    for k in (-0.5,0,0.5):
                        q=Point(p.x+sg*off*nx+k*d['width']*dx,p.y+sg*off*ny+k*d['width']*dy)
                        hit=[lab_of.get(i,'?') for i,g in enumerate(geoms) if g.contains(q)]
                        res.append(hit[0] if hit else 'X')
                print(d['kind'],d['at'],res); break
        else: continue
        break
