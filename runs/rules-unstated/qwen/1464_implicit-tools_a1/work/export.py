import json, math
import build as b
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union

FAC=b.FAC
walls=[]
for path,th in b.WALLS:
    gp=[b.tg(*p) for p in path]
    walls.append({"path":[[round(x,2),round(y,2)] for x,y in gp],"thickness":round(th,2)})
labels=[]
for (pt,ty,unit) in b.labels:
    g=b.tg(*pt)
    labels.append({"at":[round(g[0],2),round(g[1],2)],"type":ty,"unit":unit})
doors=[]
for (pt,w,k) in b.DOORS:
    g=b.tg(*pt)
    doors.append({"at":[round(g[0],2),round(g[1],2)],"width":round(w,2),"kind":k})
out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}

# ---- validation in local frame ----
errs=[]
facband=b.POLY.difference(b.INNER)
for (pt,ty,unit) in b.labels:
    P=Point(pt)
    if b.WB.contains(P) or facband.contains(P) or b.COREU.contains(P):
        errs.append(("label in wall/facade/core",ty,unit,pt))
    # inside a matching room rect
    ok=any(s0<=pt[0]<=s1 and t0<=pt[1]<=t1 and u==unit and t==ty for u,rs in b.ROOMS.items() for s0,t0,s1,t1,t in rs)
    if not ok: errs.append(("label not in its rect",ty,unit,pt))
# doors on walls
lines=[(LineString(path),th) for path,th in b.WALLS]
for (pt,w,k) in b.DOORS:
    P=Point(pt)
    d=min(ls.distance(P) for ls,th in lines)
    if d>0.02: errs.append(("door off wall",pt,k,d))
# door connectivity: perpendicular sides
def side_room(p):
    for u,rs in b.ROOMS.items():
        for s0,t0,s1,t1,ty in rs:
            if s0<p[0]<s1 and t0<p[1]<t1:
                return (u,ty)
    if b.COREU.contains(Point(p)): return ('core','core')
    return None
for (pt,w,k) in b.DOORS:
    # find nearest wall segment orientation
    best=None;bd=1e9
    for path,th in b.WALLS:
        for i in range(len(path)-1):
            ls=LineString([path[i],path[i+1]])
            dd=ls.distance(Point(pt))
            if dd<bd: bd=dd;best=(path[i],path[i+1],th)
    a,bb,th=best
    dx,dy=bb[0]-a[0],bb[1]-a[1]; Ln=math.hypot(dx,dy)
    if Ln<1e-9: continue
    nx,ny=-dy/Ln,dx/Ln
    off=th/2+0.06
    s1=side_room((pt[0]+nx*off,pt[1]+ny*off))
    s2=side_room((pt[0]-nx*off,pt[1]-ny*off))
    if s1 is None or s2 is None or s1==s2:
        errs.append(("door sides",pt,k,s1,s2))
    if k=='entrance':
        if not ((s1 and s1[0]=='core') or (s2 and s2[0]=='core')):
            errs.append(("entrance not to core",pt,s1,s2))
print("ERRORS:",len(errs))
for e in errs: print("  ",e)
print("walls",len(walls),"labels",len(labels),"doors",len(doors))
print("max th",max(w['thickness'] for w in walls))
json.dump(out,open('/home/agent/work/layout.json','w'))
print("wrote layout.json")
