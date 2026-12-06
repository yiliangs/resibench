import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geo import *
lay=json.load(open('layout.json'))
O=Polygon(D['outline']); F=lay['facade']
inner=O.buffer(-F,join_style=2)
ws=[]
for wl in lay['walls']:
    t=wl['thickness']
    ls=LineString(wl['path'])
    ws.append(ls.buffer(t/2,cap_style=2,join_style=2) if t>0 else ls.buffer(0.001,cap_style=2))
cores=[Polygon(c['polygon']) for c in D['cores']]
free=inner.difference(unary_union(ws+cores))
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for lbl in lay['labels']:
    p=Point(lbl['at']); hit=[i for i,g in enumerate(parts) if g.contains(p)]
    if not hit: print('LABEL MISS',lbl); continue
    g=parts[hit[0]]; used.add(hit[0])
    mr=g.minimum_rotated_rectangle; xs=mr.exterior.coords
    import math
    d=[math.dist(xs[i],xs[i+1]) for i in range(2)]
    print(lbl.get('unit'),lbl['type'],round(g.area,2),'rect',round(min(d),2),round(max(d),2))
    if lbl['type']!='balcony': tot[lbl.get('unit')]=tot.get(lbl.get('unit'),0)+g.area
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print('UNUSED',round(g.area,2),[L(c) for c in list(g.exterior.coords)[:4]])
print({k:round(v,1) for k,v in tot.items()})
