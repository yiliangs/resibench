exec(open('in.py').read())
import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
J=json.load(open('layout.json'))
P=Polygon(O)
inner=P.buffer(-J['facade'],join_style=2)
cs=[Polygon(v) for v in cores.values()]
ws=[]
for wl in J['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: ws.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: ws.append(ls.buffer(0.001,cap_style=2,join_style=2))
for c in cs:
    for wg in ws:
        ov=wg.intersection(c).area
        if ov>0.005: print('wall overlaps core',ov)
free=inner.difference(unary_union(cs+ws))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
units={}
for g in polys:
    labs=[lb for lb in J['labels'] if g.contains(Point(lb['at']))]
    if g.area<0.3 and not labs: continue
    if len(labs)!=1: print('POLY',round(g.area,2),'labels',[(x['type'],x.get('unit')) for x in labs], g.representative_point()); continue
    lb=labs[0]; u=lb.get('unit')
    tc=[c for c in cs if g.buffer(0.02).intersection(c).area>0.002]
    print(u,lb['type'],round(g.area,2),'TOUCHCORE' if tc and u is not None else '')
    units[u]=units.get(u,0)+g.area
print({k:round(v,1) for k,v in units.items()})
for lb in J['labels']:
    if not any(g.contains(Point(lb['at'])) for g in polys): print('label in wall',lb)
