from lay import *
from shapely.geometry import Point, LineString
import math
free,ws=build(F,W)
polys=list(free.geoms)
lab={}
for lb in L:
    for i,q in enumerate(polys):
        if q.contains(Point(lb["at"])): lab[i]=(lb["type"],lb.get("unit","pub"))
def which(p):
    for i,q in enumerate(polys):
        if q.contains(Point(p)): return lab.get(i,("UNLAB",None))
    return None
for dr in DR:
    p=Point(dr["at"]); best=None
    for wl in W:
        pts=wl["path"]
        for a,b in zip(pts,pts[1:]):
            s=LineString([a,b]); dd=s.distance(p)
            if best is None or dd<best[0]: best=(dd,a,b,wl["thickness"])
    dd,a,b,t=best
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); tx,ty=dx/n,dy/n; nx,ny=-ty,tx
    res=[]
    for off in (-dr["width"]/2+0.03,0,dr["width"]/2-0.03):
        cx,cy=dr["at"][0]+tx*off,dr["at"][1]+ty*off
        e=t/2+0.04
        res.append((which((cx+nx*e,cy+ny*e)),which((cx-nx*e,cy-ny*e))))
    print(dr["kind"],dr["at"],round(dd,3),res[0] if res[0]==res[1]==res[2] else res)
