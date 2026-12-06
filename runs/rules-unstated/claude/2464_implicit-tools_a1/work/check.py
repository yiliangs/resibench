import json
from inp import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('layout.json'))
O=Polygon(outline)
band=O.difference(O.buffer(-d['facade'],join_style=2))
ws=[]
for w in d['walls']:
    if w['thickness']>0: ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: ws.append(LineString(w['path']).buffer(0.005,cap_style=2,join_style=2))
C=unary_union([Polygon(c['polygon']) for c in cores])
free=O.difference(band).difference(unary_union(ws)).difference(C)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
used=set()
for l in d['labels']:
    p=Point(l['at'])
    hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    g=polys[i]
    print(l.get('unit'),l['type'],round(g.area,2))
    if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+g.area
print(tot)
un=[g.area for i,g in enumerate(polys) if i not in used]
print('unlabelled',round(sum(un),2),sorted([round(a,2) for a in un])[-5:])
print('coverage', 1-sum(un)/O.area)
# doors: check each door point within a wall
for dd in d['doors']:
    p=Point(dd['at'])
    if not any(w.buffer(0.01).contains(p) for w in ws): print('door off wall',dd)
