import json
exec(open('geo.py').read().split("A=math")[0])
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
lay=json.load(open('layout.json'))
P=Polygon(O); f=lay['facade']
inner=P.buffer(-f,join_style=2)
solid=[ (P.difference(inner)) ]
lines=[]
for wl in lay['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: solid.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    lines.append(ls)
for c in cores.values(): solid.append(Polygon(c))
S=unary_union(solid)
free=P.difference(S)
# split by zero lines
zl=[LineString(w['path']) for w in lay['walls'] if w['thickness']==0]
from shapely.ops import split
geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    ng=[]
    for g in geoms:
        ng+=list(split(g,z).geoms)
    geoms=ng
tot={}
used=set()
for lb in lay['labels']:
    pt=Point(lb['at']); hit=[i for i,g in enumerate(geoms) if g.contains(pt)]
    if not hit: print('LABEL MISS',lb);continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i)
    a=geoms[i].area; u=lb.get('unit','pub'); tot[u]=tot.get(u,0)+a
    print(lb['type'],u,round(a,2))
print({k:round(v,1) for k,v in tot.items()})
for i,g in enumerate(geoms):
    if i not in used and g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
for dd in lay['doors']:
    p=Point(dd['at']); 
    if not S.buffer(0.01).contains(p): print('door not in wall',dd)
