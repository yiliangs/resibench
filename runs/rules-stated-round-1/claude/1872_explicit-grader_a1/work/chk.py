import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from tf import tl, D
loc=json.load(open('local.json'))
out=Polygon([tl(p) for p in D['outline']])
inner=out.buffer(-0.3,join_style=2)
cores=unary_union([Polygon([tl(p) for p in c['polygon']]) for c in D['cores']])
walls=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) if t>0 else LineString(p).buffer(0.001,cap_style=2) for p,t in loc['W']])
free=inner.difference(walls).difference(cores)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for p,ty,u in loc['L']:
    hit=[i for i,g in enumerate(polys) if g.contains(Point(p))]
    if not hit: print('NOHIT',p,ty,u); continue
    i=hit[0]; g=polys[i]
    if i in used: print('DUP',p,ty)
    used.add(i)
    mr=g.minimum_rotated_rectangle
    print(u,ty,round(g.area,2), [round(x,2) for x in g.bounds])
    if u is not None and ty!='balcony': tot[u]=tot.get(u,0)+g.area
for i,g in enumerate(polys):
    if i not in used and g.area>0.05: print('unused',round(g.area,2),[round(x,2) for x in g.bounds])
print({k:round(v,1) for k,v in sorted(tot.items())})
