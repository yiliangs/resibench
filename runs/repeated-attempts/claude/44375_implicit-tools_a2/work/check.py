import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from data import OUT, stair, elev
L=json.load(open(sys.argv[1]))
F=L['facade']
band=OUT.difference(OUT.buffer(-F,join_style=2))
solids=[band,stair,elev]
for w in L['walls']:
    if w['thickness']>0:
        solids.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
zero=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
S=unary_union(solids)
free=OUT.difference(S)
# split by zero walls
if zero:
    zl=unary_union([z.buffer(0.001,cap_style=2) for z in zero])
    free=free.difference(zl)
polys=list(getattr(free,'geoms',[free]))
rooms={}
unitarea={}
for lab in L['labels']:
    p=Point(lab['at'])
    hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('LABEL IN WALL',lab); continue
    i=hit[0]
    if i in rooms: print('DUP LABEL',lab,rooms[i]); continue
    rooms[i]=lab
    a=polys[i].area
    u=lab.get('unit')
    unitarea[u]=unitarea.get(u,0)+(a if lab['type']!='balcony' else 0)
    print(f"{str(u):5} {lab['type']:10} {a:6.2f}  {lab['at']}")
for i,g in enumerate(polys):
    if i not in rooms and g.area>0.05: print('UNLABELED',round(g.area,2),[round(c,2) for c in g.representative_point().coords[0]])
print({k:round(v,1) for k,v in unitarea.items()})
# doors: check the door point lies in some wall band, and list rooms on both sides
for d in L['doors']:
    p=Point(d['at'])
    near=[(i,rooms.get(i,{}).get('type'),rooms.get(i,{}).get('unit')) for i,g in enumerate(polys) if g.distance(p)<0.35]
    print('door',d['kind'],d['at'],near)
