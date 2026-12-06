import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.load(open('tools/input.json')); L=json.load(open('layout.json'))
O=Polygon(d['outline']); inner=O.buffer(-L['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
bands=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0])
free=inner.difference(bands).difference(unary_union(cores))
gs=[free] if free.geom_type=='Polygon' else list(free.geoms)
lines=unary_union([LineString(w['path']) for w in L['walls'] if w['thickness']==0]+[g.exterior for g in gs]+[i for g in gs for i in g.interiors])
faces=[f for f in polygonize(lines) if free.contains(f.representative_point())]
tot={};seen={}
for lb in L['labels']:
    P=Point(lb['at']); h=[i for i,f in enumerate(faces) if f.contains(P)]
    if not h: print('MISS',lb);continue
    if h[0] in seen: print('DUP',lb,seen[h[0]])
    seen[h[0]]=lb; f=faces[h[0]]
    near=[c for c in cores if f.distance(c)<0.02]
    if near: print('TOUCHES CORE',lb)
    if 'unit' in lb: tot[lb['unit']]=tot.get(lb['unit'],0)+f.area
print({k:round(v,2) for k,v in tot.items()})
print('unused',[round(f.area,2) for i,f in enumerate(faces) if i not in seen and f.area>0.01])
