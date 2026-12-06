import json
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open("layout.json"))
outline=Polygon(O); inner=outline.buffer(-d["facade"],join_style=2)
wb=[LineString(w["path"]).buffer(max(w["thickness"]/2,0.002),cap_style=2,join_style=2) for w in d["walls"]]
cs=[Polygon(c["polygon"]) for c in cores]
free=inner.difference(unary_union(wb+cs))
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for l in d["labels"]:
    p=Point(l["at"]); hit=[i for i,c in enumerate(comps) if c.contains(p)]
    if not hit: print("LABEL IN WALL",l); continue
    i=hit[0]; c=comps[i]
    if i in used: print("DUP",l)
    used.add(i)
    touch=[cr for cr in cs if c.distance(cr)<1e-3]
    print(l["type"],l.get("unit"),round(c.area,1), "TOUCHCORE" if touch else "")
    if l["type"]!="balcony" and "unit" in l: tot[l["unit"]]=tot.get(l["unit"],0)+c.area
for i,c in enumerate(comps):
    if i not in used and c.area>0.3: print("unlabeled",round(c.area,2),[round(v,1) for v in fwd(c.centroid.coords[0])])
print({k:round(v,1) for k,v in tot.items()})
for dd in d["doors"]:
    p=Point(dd["at"]); 
    if not any(w.buffer(0.01).contains(p) for w in wb): print("door not in wall",dd)
