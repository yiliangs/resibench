import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.load(open('in.json'));L=json.load(open('layout.json'))
out=Polygon(d['outline']);inner=out.buffer(-L['facade'],join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
bands=[];zeros=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zeros.append(ls)
free=inner.difference(unary_union(bands)).difference(cores)
lines=unary_union([free.boundary]+zeros)
faces=[f for f in polygonize(lines) if free.contains(f.representative_point())]
tot={}
for f in faces:
    labs=[l for l in L['labels'] if f.contains(Point(l['at']))]
    t=[(l['type'],l.get('unit')) for l in labs]
    print(round(f.area,2),t)
    for l in labs:
        if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+f.area
print({k:round(v,1) for k,v in tot.items()})
# doors
for dd in L['doors']:
    p=Point(dd['at']);ok=any(LineString(w['path']).distance(p)<0.02 for w in L['walls'] if w['thickness']>0)
    if not ok: print('door off wall',dd)
# shaft contact
for c in d['cores']:
    cp=Polygon(c['polygon'])
    for f in faces:
        if f.distance(cp)<0.01: print('core touch',c['type'],round(f.area,2))
