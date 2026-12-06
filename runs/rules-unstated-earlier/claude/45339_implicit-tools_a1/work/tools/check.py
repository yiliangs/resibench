import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
I=json.load(open('in.json')); L=json.load(open('/home/agent/work/layout.json'))
out=Polygon(I['outline']); F=L['facade']
inner=out.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in I['cores']]
solid=[]; zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
free=inner.difference(unary_union(solid+cores))
# split by zero lines
lines=[free.boundary]+zero
polys=[p for p in polygonize(unary_union(lines)) if free.buffer(1e-6).contains(p.representative_point()) and p.area>1e-4]
areas={}; used=set()
for lb in L['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',lb); continue
    i=hit[0]; 
    if i in used: print('DUP label',lb)
    used.add(i); a=polys[i].area
    print(f"{lb['type']:10s} u={lb.get('unit')} {a:6.2f}")
    if lb['type']!='balcony' and 'unit' in lb: areas[lb['unit']]=areas.get(lb['unit'],0)+a
for i,p in enumerate(polys):
    if i not in used: print('unlabeled',round(p.area,3),p.representative_point())
print(areas)
# doors: check sides
for d in L['doors']:
    pt=Point(d['at'])
    near=[ (lb['type'],lb.get('unit')) for lb in L['labels'] for i,p in enumerate(polys) if p.contains(Point(lb['at'])) and p.distance(pt)<0.2]
    print(d['kind'],d['at'],near)
# core touching
for c in cores:
    for lb in L['labels']:
        for p in polys:
            if p.contains(Point(lb['at'])) and p.distance(c)<0.01: print('touch core',lb)
