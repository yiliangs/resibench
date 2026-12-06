import json
exec(open('in.py').read())
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
J=json.load(open('layout.json'))
P=Polygon(O);inner=P.buffer(-J['facade'],join_style=2)
cores=unary_union([Polygon(E),Polygon(S)])
ws=[]
for w in J['walls']:
    t=w['thickness']; ls=LineString(w['path'])
    ws.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
wall=unary_union(ws)
free=inner.difference(wall).difference(cores)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for lb in J['labels']:
    pt=Point(lb['at'])
    hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print("LABEL MISS",lb);continue
    i=hit[0]; 
    if i in used: print("DUP",lb)
    used.add(i); a=polys[i].area
    print(lb['type'],lb.get('unit'),round(a,2), 'touch core' if polys[i].buffer(0.005).intersects(cores) else '')
    tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
print(tot)
un=[p.area for i,p in enumerate(polys) if i not in used]
print("unlabelled",[round(a,3) for a in un if a>0.001])
lab=sum(polys[i].area for i in used)
print("coverage",(lab+wall.intersection(P).area+cores.area+(P.area-inner.area))/P.area)
