import json,sys
from geo import O,ST,S1,S2
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('layout.json'))
P=Polygon(O); inner=P.buffer(-d['facade'],join_style=2)
cores=[Polygon(c) for c in (ST,S1,S2)]
ws=[]
for w in d['walls']:
    t=max(w['thickness'],0.004)
    ws.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(ws)
free=inner.difference(WU).difference(unary_union(cores))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
rooms={}
tot={}
for i,l in enumerate(d['labels']):
    p=Point(l['at']); hit=[q for q in polys if q.contains(p)]
    if not hit: print('LABEL NOT IN SPACE',l); continue
    q=hit[0]; key=id(q)
    if key in rooms: print('DUP label',l,rooms[key][0])
    rooms[key]=(l,q)
    u=l.get('unit','pub'); tot[u]=tot.get(u,0)+q.area
    print(f"{l['type']:10s} u={u} area={q.area:6.2f} wkt-bounds={tuple(round(v,2) for v in q.bounds)}")
for q in polys:
    if id(q) not in rooms and q.area>0.05: print('UNLABELLED',round(q.area,2),q.representative_point())
print(tot)
# cores touching rooms?
for key,(l,q) in rooms.items():
    for c in cores:
        if q.distance(c)<1e-3 and l.get('unit') is not None: print('ROOM TOUCHES CORE',l)
# doors
for dr in d['doors']:
    p=Point(dr['at'])
    near=[l for key,(l,q) in rooms.items() if q.distance(p)<0.25]
    print(dr['kind'],dr['at'],[ (n['type'],n.get('unit')) for n in near])
