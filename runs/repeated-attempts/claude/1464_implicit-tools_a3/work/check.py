import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
L=json.load(open(sys.argv[1])); d=json.load(open('input.json'))
O=Polygon(d['outline'])
fac=L['facade']
inner=O.buffer(-fac, join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
solid=[]; zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls.buffer(0.001,cap_style=2))
free=inner.difference(unary_union(solid+cores+zero))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
res={}; used=set()
for lab in L['labels']:
    p=Point(lab['at']); hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print("LABEL MISS",lab); continue
    i=hit[0]
    if i in used: print("DUP label",lab)
    used.add(i)
    res.setdefault(lab.get('unit','pub'),[]).append((lab['type'],round(polys[i].area,2)))
for u in sorted(res,key=str):
    net=sum(a for t,a in res[u] if t!='balcony')
    print(u, round(net,1), res[u])
for i,g in enumerate(polys):
    if i not in used and g.area>0.05: print("unlabeled",round(g.area,2),g.representative_point())
# doors: check in some wall
for dd in L['doors']:
    p=Point(dd['at'])
    if not any(s.contains(p) for s in solid): print("door not in wall",dd)
