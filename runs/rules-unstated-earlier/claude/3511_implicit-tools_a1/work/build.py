import json, sys
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
F=float(__import__("os").environ.get("F","0.4"))
walls=[]; labels=[]; doors=[]
def W(pts,t): walls.append((pts,t))
def L(p,typ,unit=None): labels.append((p,typ,unit))
def D(p,w,kind='room'): doors.append((p,w,kind))
exec(open(sys.argv[1]).read())
# output global
out={"facade":F,"walls":[{"path":[toglobal(p) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[dict(at=toglobal(p),type=typ,**({"unit":u} if u is not None else {})) for p,typ,u in labels],
 "doors":[{"at":toglobal(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('layout.json','w'))
# check (global)
outline=Polygon(O)
inner=outline.buffer(-F,join_style=2)
wb=[]
for w in out['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: wb.append(ls.buffer(0.001,cap_style=2,join_style=2))
cp=[Polygon(v) for v in cores.values()]
free=inner.difference(unary_union(wb+cp))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for l in out['labels']:
    pt=Point(l['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print("LABEL MISS",l); continue
    i=hit[0]
    if i in used: print("DUP label",l)
    used.add(i)
    p=polys[i]; mrr=p.minimum_rotated_rectangle
    xs=[LineString(mrr.exterior.coords[k:k+2]).length for k in range(2)]
    print(f"{l['type']:10s} u={l.get('unit')} A={p.area:6.2f} dims={min(xs):.2f}x{max(xs):.2f}")
    tot[l.get('unit')]=tot.get(l.get('unit'),0)+p.area
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print("UNLABELED",round(p.area,2),[tolocal(c) for c in p.representative_point().coords])
print({k:round(v,2) for k,v in tot.items()})
# doors check: door must touch two spaces
for d in out['doors']:
    c=Point(d['at']).buffer(0.25)
    n=[i for i,p in enumerate(polys) if p.intersects(c) and i in used]
    print("door",tolocal(d['at']),d['kind'],"touches",len(n))
