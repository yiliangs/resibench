import json,sys
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
from shapely.ops import unary_union, split
d=json.load(open('/home/agent/work/input.json'))
L=json.load(open(sys.argv[1]))
P=Polygon(d['outline'])
inner=P.buffer(-L['facade'],join_style=2)
ws=[];zs=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: ws.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zs.append(ls)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
free=inner.difference(unary_union(ws)).difference(cores)
geoms=list(getattr(free,'geoms',[free]))
for z in zs:
    ng=[]
    for g in geoms:
        try: r=split(g,z); ng+=list(r.geoms)
        except Exception: ng.append(g)
    geoms=ng
tot={}
used=set()
for l in L['labels']:
    pt=Point(l['at']); hit=[i for i,g in enumerate(geoms) if g.contains(pt)]
    a=geoms[hit[0]].area if hit else None
    if hit: used.add(hit[0])
    print(l.get('unit'),l['type'],round(a,2) if a else 'NONE')
    if hit and l['type']!='balcony': tot[l.get('unit')]=tot.get(l.get('unit'),0)+a
print({k:round(v,1) for k,v in tot.items()})
un=[round(g.area,2) for i,g in enumerate(geoms) if i not in used and g.area>0.05]
print('unlabeled',un,sum(un))
