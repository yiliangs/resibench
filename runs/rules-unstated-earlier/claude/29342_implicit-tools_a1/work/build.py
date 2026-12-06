import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity
exec(open('geo.py').read().split("ang=")[0])
ang=math.degrees(math.atan2(20.93-10.35,6.97-0.05))
ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
def G(p):
    u,v=p[0]+8.69,p[1]-13.06
    return [round(u*ca-v*sa,2), round(u*sa+v*ca,2)]
F=0.25
W=[];L=[];D=[]
def w(t,*pts): W.append((list(pts),t))
def lab(p,typ,unit=None): L.append((p,typ,unit))
def door(p,wd=0.8,kind='room'): D.append((p,wd,kind))
exec(open(sys.argv[1]).read())
out={"facade":F,"walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=G(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# simulate
P=Polygon(O); C=Polygon(ext,[hole])
inner=P.buffer(-F,join_style=2)
solids=[C]
for pts,t in out and [(w_["path"],w_["thickness"]) for w_ in out["walls"]]:
    ls=LineString(pts)
    solids.append(ls.buffer(max(t,0.004)/2,cap_style=2,join_style=2))
free=inner.difference(unary_union(solids))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
used=set(); tot={}
for l in out["labels"]:
    pt=Point(l["at"]); hit=[i for i,g in enumerate(parts) if g.contains(pt)]
    if not hit: print("LABEL MISS",l); continue
    i=hit[0]
    if i in used: print("DUP space",l)
    used.add(i); a=parts[i].area
    print(f'{l["type"]:10s} {l.get("unit","-")} {a:6.2f}')
    if l["type"]!='balcony': tot[l.get("unit","pub")]=tot.get(l.get("unit","pub"),0)+a
print(tot)
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print("unlabelled",round(g.area,2),[round(c,2) for c in g.representative_point().coords[0]])
for d in out["doors"]:
    pt=Point(d["at"]); 
    if not any(pt.distance(s)<1e-6 for s in solids[1:]): print("door not in wall",d)
