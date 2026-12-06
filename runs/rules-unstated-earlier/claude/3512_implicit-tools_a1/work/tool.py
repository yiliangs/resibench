import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import inp, tol, tog
OUT=Polygon([tol(p) for p in inp["outline"]])
CORES=[Polygon([tol(p) for p in c["polygon"]]) for c in inp["cores"]]
def build(F, walls):
    band=OUT.difference(OUT.buffer(-F, join_style=2))
    ws=[]
    for w in walls:
        path=w["path"]; t=w["thickness"]
        ls=LineString(path)
        if t>0: ws.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else: ws.append(ls.buffer(0.005, cap_style=2, join_style=2))
    solid=unary_union([band]+ws+CORES)
    free=OUT.difference(solid)
    return free, ws
def report(F, walls, labels, doors):
    free,ws=build(F,walls)
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res={}
    used=set()
    for lb in labels:
        p=Point(lb["at"])
        hit=[i for i,q in enumerate(polys) if q.contains(p)]
        if not hit: print("LABEL MISS",lb); continue
        i=hit[0]
        if i in used: print("DOUBLE",lb)
        used.add(i)
        a=polys[i].area
        k=lb.get("unit","pub")
        res.setdefault(k,[]).append((lb["type"],round(a,2), round(polys[i].bounds[2]-polys[i].bounds[0],2), round(polys[i].bounds[3]-polys[i].bounds[1],2)))
    for i,q in enumerate(polys):
        if i not in used and q.area>0.05: print("UNLABELED",round(q.area,2),q.representative_point())
    for k,v in res.items():
        print(k, round(sum(a for _,a,_,_ in v if _!='balcony'),2), v)
    return polys
