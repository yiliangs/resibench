import sys
from build import *
from shapely.geometry import MultiPolygon
inner=outline.buffer(-FAC,join_style=2)
cores=[Polygon([fw(p) for p in C]) for C in (C1,C2)]
solid=[]
for path,t in walls:
    ls=LineString(path)
    solid.append(ls.buffer(max(t/2,0.002),cap_style=2,join_style=2))
free=inner.difference(unary_union(solid+cores))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
res={}; used=set()
for at,typ,unit in labels:
    hit=[i for i,p in enumerate(polys) if p.contains(Point(at))]
    if not hit: print('LABEL MISS',at,typ,unit); continue
    i=hit[0]
    if i in used: print('DUP label',at,typ)
    used.add(i)
    res.setdefault(unit,[]).append((typ,round(polys[i].area,1)))
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('unlabelled',round(p.area,2),[round(c,2) for c in p.centroid.coords[0]])
tot=0
for k,v in res.items():
    a=sum(x[1] for x in v); tot+=a
    print(k,round(a,1),v)
print('total',tot)
# doors
def which(pt):
    for i,p in enumerate(polys):
        if p.contains(Point(pt)):
            for at,typ,unit in labels:
                if p.contains(Point(at)): return (typ,unit)
            return ('UNL',)
    return None
for at,w,kind in doors:
    # find wall containing
    ws=[(path,t) for path,t in walls if LineString(path).distance(Point(at))<1e-6 and t>0]
    if not ws: print('door not on wall',at); continue
    path,t=ws[0]; ls=LineString(path)
    d=ls.project(Point(at)); p1=ls.interpolate(d-0.01); p2=ls.interpolate(d+0.01)
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n
    off=t/2+0.05
    a=which((at[0]+nx*off,at[1]+ny*off)); b=which((at[0]-nx*off,at[1]-ny*off))
    # check width fits along wall clear of other walls: sample ends
    ok=True
    for s in (-w/2,w/2):
        q=ls.interpolate(d+s)
        for sg in (1,-1):
            if which((q.x+sg*nx*off,q.y+sg*ny*off)) != (a if sg==1 else b): ok=False
    print(kind,at,a,b,'' if ok else 'WIDTH-CLASH')
