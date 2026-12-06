import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
exec(open('geo.py').read().split("a=math")[0])
L=json.load(open('layout.json'))
P=Polygon(O); f=L['facade']
inner=P.buffer(-f,join_style=2)
solids=[Polygon(v) for v in cores.values()]
wb=[]; lines=[]
for wl in L['walls']:
    ls=LineString(wl['path']); lines.append(ls)
    if wl['thickness']>0: wb.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
free=inner.difference(unary_union(wb+solids))
# split by zero walls
zero=[LineString(wl['path']) for wl in L['walls'] if wl['thickness']==0]
from shapely.ops import split
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zero:
    np=[]
    for p in parts:
        r=split(p,z); np+=list(r.geoms)
    parts=np
tot={}
for p in parts: 
    labs=[l for l in L['labels'] if p.contains(Point(l['at']))]
    nm=','.join(f"{l['type']}{l.get('unit','')}" for l in labs) or 'NONE'
    if p.area>0.05 or labs: print(f"{nm:15s} {p.area:7.2f}")
    for l in labs: tot[l.get('unit','pub')]=tot.get(l.get('unit','pub'),0)+p.area
print(tot)
# doors: which spaces adjacent
for d in L['doors']:
    pt=Point(d['at']); near=[ ]
    for i,p in enumerate(parts):
        if p.distance(pt)<0.2:
            labs=[l for l in L['labels'] if p.contains(Point(l['at']))]
            near.append(','.join(f"{l['type']}{l.get('unit','')}" for l in labs) or 'NONE')
    print(d['kind'],d['width'],near)

