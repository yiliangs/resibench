import json,sys
from build import *
from shapely.geometry import LineString, Point
from shapely.ops import unary_union, polygonize
cores=unary_union([Polygon([tol(p) for p in c['polygon']]) for c in d['cores']])
wb=[]
for pts,t in walls:
    if t>0: wb.append(LineString(pts).buffer(t/2,cap_style=3,join_style=2))
    else: wb.append(LineString(pts).buffer(0.005,cap_style=2))
WB=unary_union(wb)
free=I.difference(WB).difference(cores)
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
units={}
rooms=[]
used=set()
for (p,t,u) in labels:
    P=Point(p); hit=[i for i,c in enumerate(comps) if c.contains(P)]
    if not hit: print('LABEL NOT IN SPACE',p,t,u); continue
    i=hit[0]
    if i in used: print('DUP label',p,t)
    used.add(i)
    a=comps[i].area
    # zero walls: area measured on the original without them; approx ok
    rooms.append((t,u,round(a,1),p))
    units[u]=units.get(u,0)+(a if t!='balcony' else 0)
for r in rooms: print(r)
for i,c in enumerate(comps):
    if i not in used and c.area>0.05: print('unlabelled',round(c.area,2),c.representative_point())
print({k:round(v,1) for k,v in units.items()})
# doors
lab_of={}
for (p,t,u) in labels:
    for i,c in enumerate(comps):
        if c.contains(Point(p)): lab_of[i]=(t,u)
for (p,w,k) in doors:
    P=Point(p)
    ws=[(pts,t) for pts,t in walls if LineString(pts).distance(P)<1e-6]
    if not ws: print('DOOR NOT ON WALL',p); continue
    pts,t=ws[0]; (a,b)=pts[0],pts[-1]
    import math
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    sides=[]
    for s in (1,-1):
        q=Point(p[0]+s*nx*(t/2+0.15),p[1]+s*ny*(t/2+0.15))
        h=[lab_of.get(i,('??',)) for i,c in enumerate(comps) if c.contains(q)]
        sides.append(h)
    # check opening clear along wall
    seg=LineString([(p[0]-dx/n*w/2,p[1]-dy/n*w/2),(p[0]+dx/n*w/2,p[1]+dy/n*w/2)])
    for s in (1,-1):
        o=[(x+s*nx*(t/2+0.05),y+s*ny*(t/2+0.05)) for x,y in seg.coords]
        if not free.buffer(1e-6).contains(LineString(o)): print('  door opening blocked side',s,p)
    print(k,p,w,sides)
