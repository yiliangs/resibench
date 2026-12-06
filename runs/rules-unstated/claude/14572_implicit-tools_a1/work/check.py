import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from inp import outline, elev, stair
o=json.load(open("layout.json"))
OP=Polygon(outline)
inner=OP.buffer(-o["facade"],join_style=2)
solid=[OP.difference(inner)]
zero=[]
for w in o["walls"]:
    ls=LineString(w["path"])
    if w["thickness"]>0: solid.append(ls.buffer(w["thickness"]/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.005,cap_style=2))
cores=unary_union([Polygon(elev),Polygon(stair)])
free=OP.difference(unary_union(solid+zero)).difference(cores)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
polys=[p for p in polys if p.area>0.05]
tot={}; used=set()
for lb in o["labels"]:
    pt=Point(lb["at"]); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print("LABEL MISS",lb); continue
    i=hit[0]
    if i in used: print("DUP",lb)
    used.add(i); a=polys[i].area
    print(lb.get("unit","-"),lb["type"],round(a,2))
    tot[lb.get("unit","C")]=tot.get(lb.get("unit","C"),0)+a
for i,p in enumerate(polys):
    if i not in used: print("UNLABELED",round(p.area,2),p.representative_point())
print({k:round(v,1) for k,v in tot.items()})
for dd in o["doors"]:
    pt=Point(dd["at"]); 
    if not any(s.buffer(0.01).contains(pt) for s in solid[1:]+zero): print("door not in wall",dd)
