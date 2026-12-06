import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import outline,cores
L=json.load(open('layout.json'))
O=Polygon(outline); F=L['facade']
inner=O.buffer(-F,join_style=2)
band=O.difference(inner)
ws=[]
for wl in L['walls']:
    t=wl['thickness']; ls=LineString(wl['path'])
    ws.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
C=unary_union([Polygon(c) for c in cores.values()])
free=inner.difference(unary_union(ws)).difference(C)
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
for i,p in enumerate(parts):
    labs=[l for l in L['labels'] if p.contains(Point(l['at']))]
    if p.area<0.05 and not labs: continue
    s=[(l['type'],l.get('unit')) for l in labs]
    print(i,round(p.area,2),s)
    for l in labs: tot[l.get('unit')]=tot.get(l.get('unit'),0)+p.area/len(labs) if l.get('unit') is not None or True else 0
for l in L['labels']:
    if not any(p.contains(Point(l['at'])) for p in parts): print('LABEL OUTSIDE',l)
print({k:round(v,1) for k,v in tot.items()})
# doors
for d in L['doors']:
    pt=Point(d['at'])
    near=[i for i,p in enumerate(parts) if p.distance(pt)<0.4 and p.area>0.05]
    print('door',d['at'],d['kind'],near)
import math
from geo import rot
for i,p in enumerate(parts):
    if not any(p.contains(Point(l['at'])) for l in L['labels']) and p.area>0.005:
        print('unlabeled',i,round(p.area,3),rot(p.centroid.coords[0]), [rot(c) for c in list(p.exterior.coords)[:6]])
