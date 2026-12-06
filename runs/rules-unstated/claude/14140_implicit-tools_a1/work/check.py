import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('layout.json'))
outline=Polygon(d['outline'])
F=o['facade']
band=outline.difference(outline.buffer(-F,join_style=2))
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
wb=[]
for w in o['walls']:
    t=w['thickness']
    ls=LineString(w['path'])
    wb.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
walls=unary_union(wb)
solid=unary_union([band,walls,cores])
free=outline.difference(solid)
faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
used=set(); tot={}
for l in o['labels']:
    p=Point(l['at'])
    hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP face',l)
    used.add(i)
    a=faces[i].area
    u=l.get('unit')
    print(u,l['type'],round(a,1))
    if l['type']!='balcony': tot[u]=tot.get(u,0)+a
for i,f in enumerate(faces):
    if i not in used and f.area>0.05: print('UNLABELED',round(f.area,2),f.representative_point())
print({k:round(v,1) for k,v in tot.items()})
for p in d['programme']: print(p)
cov=unary_union([solid]+[faces[i] for i in used]).area/outline.area
print('coverage',cov)
# wall overlap with cores
print('walls∩cores',round(walls.intersection(cores).area,3),'band∩cores',round(band.intersection(cores).area,3))
