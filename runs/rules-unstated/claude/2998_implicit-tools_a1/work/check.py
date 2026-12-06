import json,sys
from inp import *
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('layout.json'))
O=Polygon(OUT); f=d['facade']
band=O.difference(O.buffer(-f,join_style=2))
ws=[]
for w in d['walls']:
    if w['thickness']>0: ws.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: ws.append(LineString(w['path']).buffer(0.001,cap_style=2,join_style=2))
cores=unary_union([Polygon(c['polygon']) for c in CORES])
free=O.difference(unary_union([band]+ws)).difference(cores)
polys=list(getattr(free,'geoms',[free]))
tot={}
used=0
for lb in d['labels']:
    p=Point(lb['at']); hit=[g for g in polys if g.contains(p)]
    if not hit: print("LABEL MISS",lb); continue
    g=hit[0]; used+=g.area
    print(lb['type'],lb.get('unit'),round(g.area,2), 'bbox',[round(v,1) for v in g.bounds])
    if lb['type']!='balcony' and 'unit' in lb: tot[lb['unit']]=tot.get(lb['unit'],0)+g.area
print(tot)
lab=[g for g in polys if any(g.contains(Point(l['at'])) for l in d['labels'])]
un=[g for g in polys if g not in lab]
print("unlabeled",round(sum(g.area for g in un),2),[round(g.area,2) for g in un if g.area>0.05])
print("coverage",1-sum(g.area for g in un)/O.area)
allw=unary_union([band]+ws)
def name(g):
    t=[l for l in d['labels'] if g.contains(Point(l['at']))]
    return f"{t[0]['type']}{t[0].get('unit','P')}" if t else 'NONE'
for dr in d['doors']:
    p=Point(dr['at'])
    near=[name(g) for g in polys if g.distance(p)<0.2]
    print(dr['kind'],dr['width'],'inwall',allw.buffer(1e-3).contains(p),near)
p=Point([x for x in d['doors'] if x['kind']=='entrance'][-1]['at'])
for g in un: print(g.area, g.distance(p), g.bounds)
print('stair dist',Polygon(CORES[6]['polygon']).distance(p))
