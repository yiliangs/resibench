import json
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('layout.json'))
outl=Polygon(O); F=d['facade']
inner=outl.buffer(-F,join_style=2)
cores=[Polygon(st[:]),Polygon(s1),Polygon(s2),Polygon(s3)]
ws=[]
for wl in d['walls']:
    t=wl['thickness'] or 0.002
    ws.append(LineString(wl['path']).buffer(t/2,cap_style=2,join_style=2))
free=inner.difference(unary_union(ws)).difference(unary_union(cores))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for lb in d['labels']:
    p=Point(lb['at']); hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i); a=polys[i].area
    tot[lb.get('unit')]=tot.get(lb.get('unit'),0)+a
    # core touch
    tc=any(polys[i].distance(c)<0.01 for c in cores)
    print(lb['type'],lb.get('unit'),round(a,1), 'TOUCHCORE' if tc else '')
for i,g in enumerate(polys):
    if i not in used and g.area>0.05: print('UNUSED',round(g.area,2),toL(g.representative_point().coords[0]))
print({k:round(v,1) for k,v in tot.items()})
for dr in d['doors']:
    p=Point(dr['at']); n=sum(1 for g in ws if g.buffer(0.01).contains(p))
    if n==0: print('door not in wall',dr)
